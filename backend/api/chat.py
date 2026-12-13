from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.providers.ollama import OllamaProvider


router = APIRouter()

llm_provider = OllamaProvider()

# defining the request/input expected using the pydantic
class ChatRequest(BaseModel):
    prompt:str = Field(
        ...,
        min_length = 1, 
        max_length=4000,
        description = "Question or instruction for the LLM"
    )
    
# defining what exactly the API should return
class ChatResponse(BaseModel):
    model: str
    response: str
    latency_ms: float
    prompt_tokens: int
    completion_tokens: int
    
@router.post("/chat", response_model = ChatResponse)
async def chat(request:ChatRequest):

    try: 
        result = await llm_provider.generate(request.prompt)
        return ChatResponse(**result)
    except RuntimeError as exc:
        raise HTTPException(status_code = 503, detail=str(exc)) from exc
    

