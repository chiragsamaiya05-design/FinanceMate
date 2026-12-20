from fastapi import FastAPI

from api.routes.chat import router as chat_router
from api.routes.usage import router as usage_router
from api.routes.expenses import router as expenses_router

app =FastAPI(
    title="FinanceMate API",
    description= "Agentic AI-powered Personal Finance Assistant",
    version="1.0.0"
)

app.include_router(chat_router)
app.include_router(usage_router)
app.include_router(expenses_router)

@app.get('/')
def root():
    return{
        "status":"success",
        "message":"FinanceMate API is running"
    }

@app.get("/health")
def health_check():
    return{
        "status":"success",
        "message":"FinanceMate API is healthy"
    }