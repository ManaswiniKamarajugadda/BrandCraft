"""
BrandCraft – Generative AI Powered Branding Automation System
Main FastAPI application entry point
"""

import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

# Import route modules
from routes.brand_name import router as brand_name_router
from routes.brand_kit import router as brand_kit_router
from routes.content_generator import router as content_router
from routes.sentiment_analysis import router as sentiment_router
from routes.branding_assistant import router as assistant_router

# Initialize FastAPI app
app = FastAPI(
    title="BrandCraft API",
    description="Generative AI Powered Branding Automation System",
    version="1.0.0"
)

# Allow cross-origin requests from the frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register all route modules
app.include_router(brand_name_router, tags=["Brand Name"])
app.include_router(brand_kit_router, tags=["Brand Kit"])
app.include_router(content_router, tags=["Content Generator"])
app.include_router(sentiment_router, tags=["Sentiment Analysis"])
app.include_router(assistant_router, tags=["Branding Assistant"])

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "BrandCraft API is running!", "version": "1.0.0"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
