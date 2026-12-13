
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


# Initialize FastAPI application
app = FastAPI(
    title="TravelMate AI",
    description="AI Travel Planning and Booking Assistant",
    version="1.0.0"
)


# Configure CORS for local frontend development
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


# Health check API
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "Backend server is working"
    }
