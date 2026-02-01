# -*- coding: utf-8 -*-
"""
CodeCheck - Building Energy Compliance API

FastAPI application for checking building energy code compliance
against NECB 2020 and ASHRAE 90.1-2019 standards.
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import time

from app.core.config import settings
from app.api import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    print(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    yield
    # Shutdown
    print("Shutting down...")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
    CodeCheck Building Energy Compliance API

    Check buildings against Canadian energy codes:
    - NECB 2020 (National Energy Code of Canada for Buildings)
    - ASHRAE 90.1-2019

    Features:
    - Comprehensive envelope, lighting, and HVAC compliance checking
    - Energy use intensity (EUI) prediction
    - Probability-based compliance scoring
    - Recommendations for improvement
    """,
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request timing middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(round(process_time * 1000, 2))
    return response


# Include API routes
app.include_router(api_router, prefix=settings.API_V1_PREFIX)


@app.get("/")
async def root():
    """Root endpoint with API info."""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "description": "Building Energy Code Compliance Checker for Canadian Buildings",
        "standards": ["NECB 2020", "ASHRAE 90.1-2019"],
        "endpoints": {
            "compliance_check": f"{settings.API_V1_PREFIX}/compliance/check",
            "energy_prediction": f"{settings.API_V1_PREFIX}/compliance/energy-prediction",
            "quick_check": f"{settings.API_V1_PREFIX}/compliance/quick-check",
            "provinces": f"{settings.API_V1_PREFIX}/reference/provinces",
            "building_types": f"{settings.API_V1_PREFIX}/reference/building-types",
            "requirements": f"{settings.API_V1_PREFIX}/reference/requirements/necb/{{climate_zone}}",
        },
        "documentation": "/docs",
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "version": settings.APP_VERSION}


# Exception handlers
@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    return JSONResponse(
        status_code=400,
        content={"detail": str(exc), "type": "validation_error"},
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal error occurred", "type": "internal_error"},
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
    )
