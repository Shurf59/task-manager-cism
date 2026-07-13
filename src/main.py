from fastapi import FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from src.api.v1.tasks import router as tasks_router
import uvicorn
import os


def get_application() -> FastAPI:
    app = FastAPI(
        title="Task Manager API",
        description="Асинхронный менеджер задач с поддержкой фоновых операций",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc"
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000", "http://localhost:5173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/health", tags=["Health"], status_code=status.HTTP_200_OK)
    async def health_check():
        return {
            "status": "healthy",
            "service": "Task Manager API"
        }

    app.include_router(tasks_router, prefix="/api/v1")

    return app


application = get_application()

if __name__ == "__main__":
    uvicorn.run(
        "src.main:application",
        host="0.0.0.0",
        port=int(os.getenv("APP_PORT", 8000)),
        reload=True
    )
