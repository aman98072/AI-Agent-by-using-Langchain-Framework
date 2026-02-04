from fastapi import APIRouter
from src.models.schema import ChatRequest, suuportTeamValidate
from src.services.chatService import callAgent

router = APIRouter()

@router.post('/chat')
def chat(body: ChatRequest):
    return callAgent(body)