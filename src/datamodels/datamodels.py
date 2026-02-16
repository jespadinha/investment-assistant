from pydantic import BaseModel, Field
from enum import Enum
from typing import Optional

class ActionType(str, Enum):
    """Available actions the orchestrator can take"""
    GENERAL_RESPONSE = "general_response"  # Off-topic or general chat
    SEARCH_RAG = "search_rag"              # Search unstructured documents (PDFs)
    SEARCH_DB = "search_db"                # Query structured data (CSV/SQL)
    SEARCH_BOTH = "search_both"            # Search both RAG and DB
    FINISH = "finish"                      # Final answer, no more tools needed

class DocumentSource(BaseModel):
    """Citation information from RAG documents"""
    id: Optional[str] = Field(None, description="ID of the document chunk, if applicable")
    filename: str = Field(..., description="Filename of the source document")
    title: Optional[str] = Field(None, description="Section or heading within document")
    pages: Optional[list[int]] = Field(None, description="Page numbers in the document")
    chunk: str = Field(..., description="Text chunk that was used in the answer")


class DatabaseSource(BaseModel):
    """Citation information from SQL database"""
    id: Optional[str] = Field(None, description="ID of the database record, if applicable")
    table: str = Field(..., description="Database table name")
    query: str = Field(..., description="SQL query that was executed")

class QueryResponse(BaseModel):
    query: str = Field(description="The generated SQL query based on the user's natural language question.")

class SynthesisResponse(BaseModel):
    answer: str = Field(description="The synthesized answer to the user's question based on the retrieved information.")
    id_list: list[str] = Field(description="List of IDs corresponding to the sources used in the answer, for citation purposes.")


class FinalResponse(BaseModel):
    """
    Complete response with answer and all metadata/citations.
    This is what gets returned to the user.
    """
    answer: str = Field(
        ...,
        description="Natural language answer to the user's question"
    )
    
    document_sources: list[DocumentSource] = Field(
        default_factory=list,
        description="List of document chunks used in the answer"
    )
    
    database_sources: list[DatabaseSource] = Field(
        default_factory=list,
        description="List of database queries and tables used"
    )
    
class OrchestratorAction(BaseModel):
    """
    Output model for the orchestrator LLM.
    Determines what action to take based on the user query.
    """
    
    action: ActionType = Field(
        ...,
        description="The action to take: general_response, search_rag, search_db, search_both, or finish"
    )
    
    reasoning: str = Field(
        ...,
        description="Brief explanation of why this action was chosen (1-2 sentences)"
    )
    
    rag_query: Optional[str] = Field(
        None,
        description="Reformulated query for RAG search if action involves RAG. Should focus on qualitative/strategic insights."
    )
    
    sql_query: Optional[str] = Field(
        None,
        description="Natural language query for SQL conversion if action involves DB. Should focus on specific stock data."
    )
    
    response: Optional[str] = Field(
        None,
        description="Direct response to user if action is 'general_response' or 'finish'"
    )