"""
Updated Orchestrator Architecture:
- RAG: Pass reformulated query to RAG class (handles Weaviate)
- SQL: Pass natural language query to SQL agent (handles Text-to-SQL)
"""

from typing import Dict, Any, List, Optional
from jinja2 import Environment, FileSystemLoader
from google import genai
from pathlib import Path
from google.genai import types
import json
from src.datamodels.datamodels import (
    OrchestratorAction, 
    ActionType,
    FinalResponse,
    SynthesisResponse
)
import logging

# Create a logger for this module
logger = logging.getLogger(__name__)

class ResearchAssistantOrchestrator:
    """
    Main orchestrator that decides which tools to use based on user queries.
    Delegates actual execution to RAG and SQL classes.
    """
    
    def __init__(
        self,
        gemini_api_key: str,
        rag_search_handler,  # Your RAGSearchHandler instance
        sql_search_handler,  # Your SQLSearchHandler instance
        action_prompt_template_file: str = "agentic_template.jinja",
        synthesis_prompt_template_file: str = "synthesis_template.jinja",
        model: str = "gemini-3-flash-preview",
        max_iterations: int = 5
    ):
        """
        Initialize the orchestrator.
        
        Args:
            gemini_api_key: OpenAI API key for LLM calls
            rag_search_handler: Instance of RAGSearchHandler class
            sql_search_handler: Instance of SQLSearchHandler class
            model: Model to use for orchestration decisions
            max_iterations: Maximum tool calls before forcing finish
        """

        # Initialize Gemini client for orchestration
        self.client = genai.Client(
            vertexai=True,
            api_key=gemini_api_key
        )
        logger.info("[Orchestrator] Gemini client initialized")
        self.model = model

        script_dir = Path(__file__).parent
        prompt_path = script_dir.parent / "prompts"
        
        env = Environment(loader = FileSystemLoader(prompt_path))
        action_template = env.get_template(action_prompt_template_file)
        self.prompt_template = action_template.render()
        self.synthesize_response_template = env.get_template(synthesis_prompt_template_file)

        logger.info(f"[Orchestrator] Prompt templates loaded from {action_prompt_template_file} and {synthesis_prompt_template_file}")
        
        self.max_iterations = max_iterations
        self.conversation_history: List[Dict[str, str]] = []
        
        # Tool handlers
        self.rag_handler = rag_search_handler
        self.sql_handler = sql_search_handler
    
    def decide_action(self, user_query: str, context: Optional[str] = None) -> OrchestratorAction:
        """
        Use LLM to decide what action to take for the given query.
        
        Args:
            user_query: The user's question/request
            context: Optional context from previous tool calls
            
        Returns:
            OrchestratorAction with the decision
        """
        logger.info(f"[Orchestrator] Deciding action for query: '{user_query}' with context: '{context}'")
        if context:
            context_prompt = f"Previous context:\n{context}\n\n"
        
        config = types.GenerateContentConfig(
            system_instruction=self.prompt_template + context_prompt if context else self.prompt_template,
            response_mime_type="application/json",
            response_schema=OrchestratorAction
        )

        try:
            # Call LLM
            response = self.client.models.generate_content(
                    model=self.model,
                    contents=[user_query],
                    config=config
                )
            action = OrchestratorAction.model_validate_json(response.text)
            logger.info(f"[Orchestrator] Decided action: {action.action}, Reasoning: {action.reasoning}")

        except Exception as e:
            logger.error(f"[Orchestrator] Error during LLM action call: {e}")
            raise RuntimeError(f"Error during LLM action call: {str(e)}")
    
        # Store in history
        self.conversation_history.append({"role": "user", "content": user_query})
        self.conversation_history.append({
            "role": "assistant", 
            "content": f"Action: {action.action}, Reasoning: {action.reasoning}"
        })
        
        return action
    
    def execute_action(self, action: OrchestratorAction) -> Dict[str, Any]:
        """
        Execute the decided action by calling appropriate handlers.
        
        The orchestrator:
        - Passes reformulated RAG query to RAG handler
        - Passes natural language query to SQL agent
        
        Args:
            action: The orchestrator's decision
            
        Returns:
            Result dictionary with data and metadata
        """
        result = {
            "action": action.action,
            "data": None,
            "document_sources": [],
            "database_sources": []
        }
        
        if action.action == ActionType.GENERAL_RESPONSE:
            result["data"] = action.response
            logger.info(f"[Orchestrator] General response action executed.")
            return result
        
        elif action.action == ActionType.SEARCH_RAG:
            # Pass reformulated query to RAG handler
            logger(f"[RAG] Searching with query: {action.rag_query}")
            rag_results = self.rag_handler.search(action.rag_query)
            
            result["data"] = rag_results["results"]
            result["document_sources"] = rag_results["sources"]
            logger.info(f"[Orchestrator] RAG search action executed.")
            return result
        
        elif action.action == ActionType.SEARCH_DB:
            # Pass natural language query to SQL agent
            logger.info(f"[SQL] Searching with query: {action.sql_query}")
            sql_results = self.sql_handler.search(action.sql_query)
            
            result["data"] = sql_results["results"]
            result["database_sources"] = sql_results["sources"]
            logger.info(f"[Orchestrator] SQL search action executed.")
            return result
        
        elif action.action == ActionType.SEARCH_BOTH:
            # Pass both queries to respective handlers
            logger.info(f"[RAG] Searching with query: {action.rag_query}")
            rag_results = self.rag_handler.search(action.rag_query)
            
            logger.info(f"[SQL] Searching with query: {action.sql_query}")
            sql_results = self.sql_handler.search(action.sql_query)
            
            result["data"] = {
                "documents": rag_results["results"],
                "database": sql_results["results"]
            }
            result["document_sources"] = rag_results["sources"]
            result["database_sources"] = sql_results["sources"]
            logger.info(f"[Orchestrator] Search both action executed.")
            return result
        
        elif action.action == ActionType.FINISH:
            result["data"] = action.response
            logger.info(f"[Orchestrator] Finish action executed.")
            return result
        
        return result
    
    def synthesize_response(
        self, 
        user_query: str, 
        tool_results: Dict[str, Any],
        action_type: ActionType
    ) -> FinalResponse:
        """
        Use LLM to synthesize final answer from tool results.
        Returns structured response with answer and metadata.
        
        Args:
            user_query: Original user question
            tool_results: Results from tool execution (includes data and sources)
            action_type: Type of action that was performed
            
        Returns:
            FinalResponse with answer and all citations
        """
        logger.info(f"[Orchestrator] Synthesizing response for user query: '{user_query}' with action type: '{action_type}'")
        # If general response, return directly
        if action_type == ActionType.GENERAL_RESPONSE:
            return FinalResponse(
                answer=tool_results["data"],
                document_sources=[],
                database_sources=[]
            )
        print(f"\n\n\n\n{tool_results['data']}\n\n\n\n")
        config = types.GenerateContentConfig(
            system_instruction=self.synthesize_response_template.render(context=json.dumps(tool_results['data'], indent=2)),
            response_mime_type="application/json",
            response_schema=SynthesisResponse
        )
        
        try:          
            response = self.client.models.generate_content(
                model=self.model,
                contents=[f"User Question: {user_query}"],
                config=config
            )
            synthesis_response = SynthesisResponse.model_validate_json(response.text)
            logger.info(f"[Orchestrator] Synthesis complete. Answer: {synthesis_response.answer}")
        except Exception as e:
            logger.error(f"[Orchestrator] Error during synthesis: {e}")
            raise RuntimeError(f"Error during synthesis: {str(e)}")
        print(f"\n\n\n\n{synthesis_response.id_list}\n\n\n\n")
        document_sources = [source for source in tool_results.get("document_sources", []) if source.id in synthesis_response.id_list]
        database_sources = [source for source in tool_results.get("database_sources", []) if source.id in synthesis_response.id_list]
        
        # Build final response with metadata
        return FinalResponse(
            answer=synthesis_response.answer,
            document_sources=document_sources,
            database_sources=database_sources
        )
    
    def process_query(self, user_query: str) -> FinalResponse:
        """
        Main method to process a user query end-to-end.
        
        Args:
            user_query: The user's question
            
        Returns:
            FinalResponse with answer and all metadata/citations
        """
        logger.info(f"[Orchestrator] Processing user query: '{user_query}'")
        iteration = 0
        context = None
        
        while iteration < self.max_iterations:
            iteration += 1
            
            # Step 1: Decide action
            action = self.decide_action(user_query, context)
            
            logger.info(f"\n[Iteration {iteration}]")
            logger.info(f"Action: {action.action}")
            logger.info(f"Reasoning: {action.reasoning}")

            
            # Step 2: Handle finish action
            if action.action == ActionType.FINISH:
                return FinalResponse(
                    answer=action.response,
                    document_sources=[],
                    database_sources=[]
                )
            
            # Step 3: Handle general response
            if action.action == ActionType.GENERAL_RESPONSE:
                return FinalResponse(
                    answer=action.response,
                    document_sources=[],
                    database_sources=[]
                )
            
            # Step 4: Execute action (delegates to RAG/SQL handlers)
            tool_results = self.execute_action(action)
            
            # Step 5: Synthesize response with metadata
            final_response = self.synthesize_response(user_query, tool_results, action.action)
            
            # Step 6: Return complete response
            return final_response
        
        # Max iterations reached
        return FinalResponse(
            answer="I apologize, but I'm having trouble fully answering your question. Could you please rephrase it or make it more specific?",
            document_sources=[],
            database_sources=[],
        )
    
    def reset_conversation(self):
        """Clear conversation history."""
        self.conversation_history = []


if __name__ == "__main__":
    import os
    from src.managers.rag_manager import RAGSearchHandler
    from src.managers.sql_manager import SQLSearchHandler
    from dotenv import load_dotenv
    load_dotenv()
    # Initialize handlers
    sql_handler = SQLSearchHandler(
        gemini_api_key=os.getenv("GOOGLE_CLOUD_API_KEY")
    )
    
    rag_handler = RAGSearchHandler(
        openai_api_key=os.getenv("OPENAI_API_KEY"))
    
    # Initialize orchestrator with handlers
    orchestrator = ResearchAssistantOrchestrator(
        gemini_api_key=os.getenv("GOOGLE_CLOUD_API_KEY"),
        rag_search_handler=rag_handler,
        sql_search_handler=sql_handler
    )
    
    # Example query
    query = "What is Tesla's target price and how does it relate to market trends?"
    
    print("="*80)
    print(f"USER: {query}")
    print("="*80)
    
    # Get response with metadata
    response = orchestrator.process_query(query)

    rag_handler.close()
    sql_handler.close()
    
    # Display answer
    print(f"\nANSWER:\n{response.answer}")
    
    print(f"\n{'='*80}")
    print("SOURCES:")
    print("Database Sources:")
    for source in response.database_sources:
        print(f"  - {source.table}: {source.query}")
    print("Document Sources:")
    for source in response.document_sources:
        print(f"  - {source.filename}: {source.title or 'No Title'} (Pages: {source.pages})")