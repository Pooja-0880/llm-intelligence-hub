from fastapi import FastAPI

app = FastAPI(
    title = "LLM Intelligence Hub",
    description = "LLM Benchmarking, Gateway and Quality Monitoring Platform",
    version="0.1.0"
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