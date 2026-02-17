"""
RAG Search Handler
Manages Weaviate connection and search operations.
Receives reformulated queries from orchestrator.
"""

import weaviate
from pathlib import Path
from weaviate.classes.query import MetadataQuery
from typing import Dict, Any, List
from src.datamodels.datamodels import DocumentSource
import logging

# Create a logger for this module
logger = logging.getLogger(__name__)

class RAGSearchHandler:
    """
    Handles all RAG search operations using Weaviate.
    Initialized once and reused by orchestrator.
    """
    
    def __init__(
        self,
        openai_api_key: str,
        weaviate_folder: str = "weaviate_data",
        collection_name: str = "investment_collection",
        default_limit: int = 5
    ):
        """
        Initialize Weaviate connection.
        
        Args:
            weaviate_folder: Path to data
            collection_name: Name of the collection to search
            openai_api_key: OpenAI API key for embeddings (if using text2vec-openai)
            default_limit: Default number of results to return
        """
        self.collection_name = collection_name
        self.default_limit = default_limit

        script_dir = Path(__file__).parent
        rag_path = script_dir.parent / "databases" / weaviate_folder

        # Connect to embedded Weaviate instance
        self.client = weaviate.connect_to_embedded(
            headers = {"X-OpenAI-Api-Key": openai_api_key},
            persistence_data_path = rag_path,
            environment_variables={
                "LOG_LEVEL": "error"
            }
        )
        
        # Get collection
        self.collection = self.client.collections.get(collection_name)
        
        logger.info(f"[RAG Handler] Connected to Weaviate at {weaviate_folder}")
        logger.info(f"[RAG Handler] Using collection: {collection_name}")
    
    def search(
        self, 
        query: str, 
        limit: int = None
    ) -> Dict[str, Any]:
        """
        Search documents using hybrid search.
        
        This method receives the REFORMULATED query from the orchestrator.
        
        Args:
            query: Reformulated search query from orchestrator
            limit: Number of results to return (uses default if None)
            
        Returns:
            Dict with:
            - "results": List of content dicts for LLM synthesis
            - "sources": List of DocumentSource objects for citations
        """
        limit = limit or self.default_limit
        
        logger.info(f"[RAG Handler] Searching for: '{query}'")
        
        try:
            # Perform hybrid search
            response = self.collection.query.near_text(
                query=query,
                limit=limit,
                return_metadata=MetadataQuery(distance=True),
                return_properties=["text", "title", "filename", "page_numbers"],
            )
        except Exception as e:
            logger.error(f"[RAG Handler] Error during search: {e}")
            raise RuntimeError(f"Error during RAG search: {str(e)}")   

        # Process results
        results = []
        sources = []
        
        for idx, obj in enumerate(response.objects):
            # Content for LLM to synthesize
            results.append({
                "text": obj.properties.get("text", ""),
                "id": f"doc_{idx}"
            })
            
            # Metadata for citations
            sources.append(
                DocumentSource(
                    id=f"doc_{idx}",
                    filename=obj.properties.get("filename"),
                    title=obj.properties.get("title"),
                    pages=obj.properties.get("page_numbers"),
                    chunk=obj.properties.get("text")
                )
            )
        
        logger.info(f"[RAG Handler] Search completed with {len(response.objects)} results")

        return {
            "results": results,
            "sources": sources
        }
    
    
    def close(self):
        """Close Weaviate connection."""
        self.client.close()
        logger.info("[RAG Handler] Connection closed")


if __name__ == "__main__":
    # Initialize handler
    import os
    from dotenv import load_dotenv
    load_dotenv()
    handler = RAGSearchHandler(os.getenv("OPENAI_API_KEY"))
    
    # Example: Orchestrator sends reformulated query
    reformulated_query = "macroeconomic trends affecting growth stocks like Tesla"
    
    results = handler.search(reformulated_query)
    
    print("\n" + "="*80)
    print("RESULTS:")
    for i, result in enumerate(results["results"], 1):
        print(f"\n--- Result {i} ---")
        print(f"ID: {result['id']}")
        print(f"Content: {result['text'][:200]}...")
    
    print("\n" + "="*80)
    print("SOURCES (for citations):")
    for i, source in enumerate(results["sources"], 1):
        print(f"\n[{i}] {source.filename}")
        print(f"    ID: {source.id}")
        if source.title:
            print(f"    Title: {source.title}")
        if source.pages:
            print(f"    Pages: {source.pages}")
    
    # Close connection
    handler.close()
    
