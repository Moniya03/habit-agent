from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from motor.motor_asyncio import AsyncIOMotorClient


from app.utils.logger import setup_logger
from app.config import settings
from app.database import init_db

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
        logger.info("✅ Application initialized successfully with Mongodb Client")

        yield

        logger.info("Shutting down application...")
        client.close()
        logger.info("🛑 Application shutdown gracefully")

    except Exception as e:
        logger.error(f"Error during application lifecycle: {e}", exc_info=True)
        raise

app = FastAPI(title="Habit Agent", lifespan=lifespan)

# Include routers
# app.include_router(settings_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    logger.debug("Health check requested")
    return {"status": "ok"}
