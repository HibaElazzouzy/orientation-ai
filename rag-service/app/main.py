from fastapi import FastAPI

from app.routes.rag_routes import router as rag_router


# Initialize the FastAPI application
app = FastAPI(
    title="Orientation RAG Service",
    description="RAG-based assistant for post-bac orientation in Morocco",
    version="1.0.0"
)


# Root endpoint
@app.get("/")
def root():
    return {
        "success": True,
        "message": "Orientation RAG Service is running"
    }


# Health check endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "rag-service"
    }


# Register RAG routes
app.include_router(rag_router)