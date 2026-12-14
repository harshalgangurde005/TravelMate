from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.database import engine
from app.redis_client import check_redis_connection

from app.routes import (
    auth,
    users,
    destinations,
    places,
    trips,
    itinerary
)

app = FastAPI(
    title="TravelMate AI",
    description="AI Travel Planning and Booking Assistant",
    version="1.0.0"
)

# Register API Routers
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(destinations.router)
app.include_router(places.router)
app.include_router(trips.router)
app.include_router(itinerary.router)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",
        "http://127.0.0.1:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Home API
@app.get("/")
def home():

    return {
        "project": "TravelMate AI",
        "message": "Welcome to TravelMate AI",
        "status": "Running"
    }

# Backend Health API
@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "message": "Backend server is working"
    }

# PostgreSQL Health API
@app.get("/health/database")
def database_health():

    try:
        with engine.connect() as connection:

            result = connection.execute(
                text("SELECT current_database()")
            ).scalar()

        return {
            "status": "healthy",
            "database": result,
            "message": "PostgreSQL connection successful"
        }

    except SQLAlchemyError:

        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )

# Redis Health API
@app.get("/health/redis")
def redis_health():

    if check_redis_connection():

        return {
            "status": "healthy",
            "service": "Redis Cloud",
            "message": "Redis connection successful"
        }

    raise HTTPException(
        status_code=503,
        detail="Redis connection failed"
    )