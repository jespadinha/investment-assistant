import logging
from fastapi import APIRouter, Request, HTTPException

# Create a logger for this module
logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/sql_query")
async def sql_query_endpoint(query: str, request: Request):
    if not query.strip():
        logger.warning("Received empty SQL query")
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    try:
        sql_handler = request.app.state.sql_handler
        logger.info(f"Processing SQL query: {query}")
        return sql_handler.search(query)
    except Exception as e:
        logger.error(f"Error processing SQL query: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing SQL query: {str(e)}")            

@router.post("/rag_query")
async def rag_query_endpoint(query: str, request: Request):
    if not query.strip():
        logger.warning("Received empty RAG query")
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    try:
        rag_handler = request.app.state.rag_handler
        logger.info(f"Processing RAG query: {query}")
        return rag_handler.search(query)
    except Exception as e:
        logger.error(f"Error processing RAG query: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing RAG query: {str(e)}")


@router.post("/orchestrate")
async def agent_endpoint(query: str, request: Request):
    if not query.strip():
        logger.warning("Received empty orchestrator query")
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    try:
        agent = request.app.state.orchestrator
        logger.info(f"Processing orchestrator query: {query}")
        return agent.process_query(query)
    except Exception as e:
        logger.error(f"Error processing orchestrator query: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing orchestrator query: {str(e)}")


@router.get("/health")
async def health_check():
    return {"status": "ok"}
