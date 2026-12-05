from fastapi import FastAPI
from sqlalchemy import text
from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator
from app.database.session import engine

# Import the modules and routers for the application
from app.modules.organizations.router import router as organization_router

# Application startup and shutdown events
@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    yield
    await engine.dispose()  # Dispose of the database engine on shutdown

# Create the FastAPI application instance with metadata and lifespan context
app = FastAPI(
    title="Camelot API",
    description="Enterprise Workforce Management Platform",
    version="0.1.0",
    lifespan=lifespan
)

# A simple health check endpoint to verify that the application is running and responsive.
@app.get("/health", tags=["Health"])
async def health_check() -> dict[str, str]:
    return {
        "status": "healthy",
        "application": "Camelot",
    }

# A health check endpoint to verify the database connection. It attempts to execute a simple SQL query to ensure that the database is reachable and operational.
@app.get("/health/database", tags=["Health"])
async def database_health_check() -> dict[str, str]:
    async with engine.connect() as connection:
        await connection.execute(text("SELECT 1"))

    return {"status": "healthy", "database": "connected"}

# Organization router inclusion
app.include_router(organization_router)