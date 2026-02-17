from fastapi import FastAPI
from contextlib import asynccontextmanager
from src.managers.llm_agent import ResearchAssistantOrchestrator
from src.managers.sql_manager import SQLSearchHandler
from src.managers.rag_manager import RAGSearchHandler
from src.endpoints import agent
import logging
import sys
import os
from dotenv import load_dotenv

# load environment variables from .env file
load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s - %(name)s - %(message)s',
                    handlers=[logging.StreamHandler(sys.stdout)])

# Create a logger for this module
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize resources here (e.g., database connections, clients, etc.)
    logger.info("Starting up...")
    sql_handler = SQLSearchHandler(gemini_api_key=os.getenv("GOOGLE_CLOUD_API_KEY"))  # Initialize your SQL handler here
    rag_handler = RAGSearchHandler(openai_api_key=os.getenv("OPENAI_API_KEY"))  # Initialize your vector database handler here
    orchestrator = ResearchAssistantOrchestrator(gemini_api_key=os.getenv("GOOGLE_CLOUD_API_KEY"), rag_search_handler = rag_handler, sql_search_handler = sql_handler)  # Initialize your orchestrator here
    
    app.state.sql_handler = sql_handler
    app.state.rag_handler = rag_handler
    app.state.orchestrator = orchestrator
    
    yield

    # Clean up resources here (e.g., close database connections, etc.)
    logger.info("Shutting down...")
    app.state.sql_handler.close()
    app.state.rag_handler.close()

app = FastAPI(lifespan=lifespan)

app.include_router(agent.router, prefix="/agent", tags=["agent"])