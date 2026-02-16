from fastapi import APIRouter, Request

router = APIRouter()

@router.post("/agent")
async def agent_endpoint(query: str, request: Request):
    agent = request.app.state.agent
    return 1