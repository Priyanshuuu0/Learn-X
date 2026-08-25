"""
LEARN-X Backend — FastAPI Application Entry Point.

AI-Based Root-Cause Learning Diagnosis System.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import get_settings
from app.database import create_tables
from app.routers import auth, student, assessment, diagnosis, knowledge_graph, recommendations, retest, teacher

settings = get_settings()

app = FastAPI(
    title="LEARN-X API",
    description="AI-Based Root-Cause Learning Diagnosis System",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, "http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(student.router)
app.include_router(assessment.router)
app.include_router(diagnosis.router)
app.include_router(knowledge_graph.router)
app.include_router(recommendations.router)
app.include_router(retest.router)
app.include_router(teacher.router)


@app.on_event("startup")
def on_startup():
    """Create database tables on startup."""
    create_tables()


@app.get("/")
def root():
    return {
        "name": "LEARN-X API",
        "version": "1.0.0",
        "description": "AI-Based Root-Cause Learning Diagnosis System",
        "docs": "/docs",
    }


@app.get("/health")
def health():
    return {"status": "healthy"}
