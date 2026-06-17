from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router as memory_router


def create_app() -> FastAPI:
    app = FastAPI(
        title="Context-Aware Memory Engine",
        version="1.0.0",
        description="An AI memory system that stores, retrieves, scores, clusters, and forgets contextually relevant memories.",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(memory_router, prefix="/api")

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()