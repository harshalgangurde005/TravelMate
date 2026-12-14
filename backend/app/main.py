

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.database import engine

from app.routes import (
    auth,
    users,
    destinations,
    places,
    trips,
    itinerary
)


# Create FastAPI application
app = FastAPI(
    title="TravelMate AI",
    description="AI Travel Planning and Booking Assistant",
    version="1.0.0"
)


# ==================================================
# REGISTER API ROUTERS
# ==================================================

app.include_router(auth.router)

app.include_router(users.router)

app.include_router(destinations.router)

app.include_router(places.router)

app.include_router(trips.router)

app.include_router(itinerary.router)


# ==================================================
# CORS CONFIGURATION
# ==================================================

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


# ==================================================
# HOME API
# ==================================================

@app.get("/")
def home():

    return {
        "project": "TravelMate AI",
        "message": "Welcome to TravelMate AI",
        "status": "Running"
    }


# ==================================================
# BACKEND HEALTH API
# ==================================================

@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "message": "Backend server is working"
    }


# ==================================================
# DATABASE HEALTH API
# ==================================================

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
