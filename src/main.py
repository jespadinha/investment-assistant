from fastapi import FastAPI
from contextlib import asynccontextmanager
#from endpoints import
# 
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize resources here (e.g., database connections, clients, etc.)
    print("Starting up...")
    #app.state.lala= lala()
    yield
    # Clean up resources here (e.g., close database connections, etc.)
    print("Shutting down...") 

app = FastAPI(lifespan=lifespan)

app.include_router()