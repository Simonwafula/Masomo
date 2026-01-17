from fastapi import APIRouter

from app.api.v1.endpoints import auth, users, curriculum, content, learning, classes, analytics

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(curriculum.router, prefix="/curriculum", tags=["curriculum"])
api_router.include_router(content.router, prefix="/content", tags=["content"])
api_router.include_router(learning.router, prefix="/learning", tags=["learning"])
api_router.include_router(classes.router, prefix="/classes", tags=["classes"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
