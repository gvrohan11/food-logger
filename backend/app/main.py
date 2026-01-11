from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router
from app.database.connection import ping_db
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(
    title="Nutrition Logger API",
    version="1.0.0",
    description="Backend API for nutrition logging with AI agent"
)

# CORS - Allow your Vercel frontend
app.add_middleware(
    CORSMiddleware,
    # allow_origins=[
    #     "http://localhost:3000",  # Local development
    #     "https://your-app.vercel.app",  # Production (update later)
    #     "https://*.vercel.app",  # All Vercel preview deployments
    # ],
    allow_origins=["*"], # Allow all origins for hackathon
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup():
    await ping_db()

# Include API routes
app.include_router(router, prefix="/api")

@app.get("/")
def root():
    return {"message": "Nutrition Logger API", "status": "running"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}