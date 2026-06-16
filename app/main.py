import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.config import settings
from app.kafka.producer import producer_client
from app.routers import health
import uvicorn

logging.basicConfig(
    level=settings.log_level,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("App starting up...")
    try:
        await producer_client.start()
    except Exception as e:
        # App still starts even if Kafka is unreachable —
        # health endpoint will report unhealthy instead of crashing
        logger.error("Kafka connection failed on startup: %s", e)
    yield
    logger.info("App shutting down...")
    await producer_client.stop()


app = FastAPI(title="Kafka Gateway API", version="1.0.0", lifespan=lifespan)

app.include_router(health.router)


@app.get("/")
async def root():
    logger.info("Root endpoint hit")
    return {
        "service": "Kafka Gateway",
        "version": "1.0.0",
        "endpoints": {"health": "/health"},
    }


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)