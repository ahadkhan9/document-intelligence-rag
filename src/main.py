"""
Document Intelligence & RAG System - Main Application Entry Point

This module initializes the FastAPI application for the enterprise RAG system,
configuring routes, middleware, and lifecycle events.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Document Intelligence & RAG System",
    description="Enterprise Retrieval-Augmented Generation system for intelligent document querying",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    """Root endpoint - API health check"""
    return {
        "message": "Document Intelligence & RAG System API",
        "status": "online",
        "version": "1.0.0",
        "endpoints": {
            "ingest": "/api/v1/ingest",
            "query": "/api/v1/query",
            "search": "/api/v1/search",
            "docs": "/docs"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "components": {
            "api": "operational",
            # TODO: Add checks for Azure AI Search, Azure OpenAI
        }
    }

# TODO: Import and include API routes
# from src.api.routes import ingest, query
# app.include_router(ingest.router, prefix="/api/v1", tags=["ingestion"])
# app.include_router(query.router, prefix="/api/v1", tags=["query"])

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    logger.info("Initializing RAG system...")
    # TODO: Initialize Azure AI Search client
    # TODO: Initialize Azure OpenAI client
    # TODO: Load embedding model
    # TODO: Initialize document processors
    logger.info("RAG system initialized successfully")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down RAG system...")
    # TODO: Close Azure clients
    # TODO: Cleanup resources
    logger.info("Shutdown complete")
