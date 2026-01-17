import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine, Base
from app.routers import addresses

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('address_book.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# Create database tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Address Book API",
    description="A RESTful API for managing addresses with coordinates",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(addresses.router, prefix="/api/v1", tags=["addresses"])

@app.get("/")
async def root():
    return {
        "message": "Welcome to Address Book API",
        "docs": "/docs",
        "version": "1.0.0"
    }

@app.on_event("startup")
async def startup_event():
    logger.info("Application started")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Application shutting down")
