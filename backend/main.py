from fastapi import FastAPI
from dotenv import load_dotenv

# load env config 
load_dotenv()

from backend.api.chat import router as chat_router


app = FastAPI(
    title = "LLM Intelligence Hub",
    description = "LLM Benchmarking, Gateway and Quality Monitoring Platform",
    version="0.2.0"
)

# GET request to the root URL, app executes the function below
@app.get("/")
def home():
    return {
        "message": "This is your LLM Intelligence Hub",
        "status": "running"
    }
    
@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
    
@app.get("/termAndCondition")
def health_check():
    return {
        "status": "As per the standard policies!"
    }
    
# Register the chat API
app.include_router(
    chat_router, 
    prefix = '/api/v1',
    tags = ['LLM Chat']
)

    
    
    