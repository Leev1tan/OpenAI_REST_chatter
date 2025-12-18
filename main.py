"""
OpenAI Chat REST API

A REST API that allows users to chat with OpenAI models 
while tracking conversation history, token usage, and costs.
"""
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

from core.logging import get_logger, setup_logging
from database import init_db
from routers import chat_router
from config import get_settings, MODEL_PRICING

# Initialize logging
setup_logging()
logger = get_logger("main")

# Initialize FastAPI app
app = FastAPI(
    title="OpenAI Chat API",
    description="REST API for chatting with OpenAI models with conversation history and cost tracking",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(chat_router)

# Mount static files for frontend
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.on_event("startup")
def startup():
    """Initialize database and log startup info."""
    logger.info("Starting OpenAI Chat API...")
    init_db()
    
    settings = get_settings()
    logger.info(f"Default model: {settings.default_model}")
    logger.info(f"Demo mode: {settings.demo_mode}")
    logger.info(f"Database: {settings.database_url}")
    logger.info("Application startup complete")


@app.get("/", include_in_schema=False)
async def serve_frontend():
    """Serve the chat UI."""
    logger.debug("Serving frontend")
    return FileResponse("static/index.html")


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.get("/models")
def list_models():
    """List available models with their pricing."""
    settings = get_settings()
    logger.debug("Listing available models")
    return {
        "default_model": settings.default_model,
        "demo_mode": settings.demo_mode,
        "available_models": [
            {
                "name": model,
                "input_price_per_million": pricing["input"],
                "output_price_per_million": pricing["output"]
            }
            for model, pricing in MODEL_PRICING.items()
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
