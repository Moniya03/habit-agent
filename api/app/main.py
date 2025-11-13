from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from motor.motor_asyncio import AsyncIOMotorClient

from app.utils.logger import setup_logger
from app.config import settings
from app.database import init_db
from app.exceptions import register_exception_handlers

# Import controllers/routers
from app.controllers import user_controller
from app.controllers import habit_controller
from app.controllers import progress_controller
from app.controllers import analytics_controller
from app.controllers import auth_controller
from app.controllers import chat_controller
from app.controllers import rl_controller

# Import RL agent for initialization
from app.services.rl_agent import get_rl_agent
from app.models import RLStats

logger = setup_logger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manages application lifecycle - startup and shutdown"""
    logger.info("Starting application initialization...")

    try:
        client = AsyncIOMotorClient(settings.MONGO_URI)
        logger.info("MongoDB client created")

        await init_db(client)
        logger.info("Database initialized")

        # Initialize RL agent with existing stats from database
        logger.info("Initializing RL agent...")
        agent = get_rl_agent()

        # Load all RLStats to bootstrap the agent
        # Note: This is a simplified bootstrap - loads aggregated stats
        all_stats = await RLStats.find_all().to_list()
        logger.info(f"Found {len(all_stats)} RLStats records to bootstrap agent")

        # The agent will learn more specific context-action pairs during runtime

        logger.info("✅ Application initialized successfully with Mongodb Client and RL Agent")

        yield

        logger.info("Shutting down application...")
        client.close()
        logger.info("🛑 Application shutdown gracefully")

    except Exception as e:
        logger.error(f"Error during application lifecycle: {e}", exc_info=True)
        raise

app = FastAPI(
    title="Habit Agent API",
    description="AI-powered habit tracking and reinforcement learning system",
    version="1.0.0",
    lifespan=lifespan
)

# Register exception handlers
register_exception_handlers(app)

# Include routers with prefixes
app.include_router(auth_controller.router, prefix="/api/v1")
app.include_router(user_controller.router, prefix="/api/v1")
app.include_router(habit_controller.router, prefix="/api/v1")
app.include_router(progress_controller.router, prefix="/api/v1")
app.include_router(analytics_controller.router, prefix="/api/v1")
app.include_router(chat_controller.router, prefix="/api/v1")
app.include_router(rl_controller.router, prefix="/api/v1")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", tags=["Health"])
async def root():
    """Root endpoint - API health check."""
    return {
        "success": True,
        "message": "Habit Agent API is running",
        "version": "1.0.0"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint."""
    logger.info("Health check requested")
    return {
        "success": True,
        "message": "API is healthy",
        "status": "ok"
    }
