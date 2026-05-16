from contextlib import asynccontextmanager
import os

from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from pathlib import Path

from app.core.config import settings
from app.routers import extract
from app.routers.extract import _anthropic_service


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan handler for startup/shutdown events."""
    yield
    # Cleanup on shutdown
    await _anthropic_service.close()


app = FastAPI(
    title="Tangy Location Extractor API",
    version="2.0.0",
    docs_url="/api/docs",
    redoc_url=None,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition"],
)

# API routes - MUST be registered BEFORE static file routes
app.include_router(extract.router, prefix="/api/v1", tags=["extraction"])

# Static files directory
static_dir = Path(__file__).parent.parent / "static"


# API 404 handler - catch API routes that don't exist
@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """Handle HTTP exceptions - return JSON for API routes, HTML for others."""
    path = request.url.path

    # Only handle 404s specially
    if exc.status_code == 404:
        # For API routes, return JSON 404
        if path.startswith("/api/"):
            return JSONResponse(
                status_code=404,
                content={"detail": f"API route not found: {path}"}
            )

        # For other routes, try to serve index.html as SPA fallback
        index_path = static_dir / "index.html"
        if index_path.exists():
            return FileResponse(str(index_path))

    # For other status codes, return JSON
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )


# Serve static files - explicitly exclude API paths
@app.get("/{path:path}")
async def serve_static(request: Request, path: str):
    """
    Serve static files from the static directory.
    If the file doesn't exist, serve index.html for SPA routing.
    """
    full_path = request.url.path

    # Explicitly return JSON 404 for API paths
    if full_path.startswith("/api/"):
        return JSONResponse(
            status_code=404,
            content={"detail": f"API route not found: {full_path}"}
        )

    # If path is empty, serve index.html
    if not path or path == "/" or path == "":
        return FileResponse(str(static_dir / "index.html"))

    # Check if it's a file request
    file_path = static_dir / path

    # If the file exists, serve it
    if file_path.exists() and file_path.is_file():
        return FileResponse(str(file_path))

    # If path has an extension but file doesn't exist -> 404 JSON
    if "." in Path(path).name:
        return JSONResponse(status_code=404, content={"detail": "File not found"})

    # Otherwise it's a SPA route - serve index.html
    return FileResponse(str(static_dir / "index.html"))
