# API Router initialization
from fastapi import APIRouter
from .endpoints import compliance, reference

api_router = APIRouter()
api_router.include_router(compliance.router, prefix="/compliance", tags=["compliance"])
api_router.include_router(reference.router, prefix="/reference", tags=["reference"])
