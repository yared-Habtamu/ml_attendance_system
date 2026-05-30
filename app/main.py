import os
import datetime
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from app.database.connection import engine, Base
from app.routes import auth, students, courses, sessions, attendance, dashboard, reports
from app.config import STATIC_DIR

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="LAN Face Recognition Attendance System",
    description="Classroom attendance system using Face Recognition on Local Area Network",
    version="1.0.0"
)

# CORS middleware for LAN access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # allow all origins in local networks
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static folder
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# Include routes
app.include_router(dashboard.router)  # handles root /
app.include_router(auth.router)
app.include_router(students.router)
app.include_router(courses.router)
app.include_router(sessions.router)
app.include_router(attendance.router)
app.include_router(reports.router)


@app.get("/health", tags=["health"])
def health_check():
    """
    Lightweight health-check endpoint.
    Returns server status and current timestamp so clients (e.g. monitoring
    scripts or mobile apps) can verify the server is reachable before
    attempting face-recognition operations.
    """
    return JSONResponse({
        "status": "ok",
        "timestamp": datetime.datetime.now().isoformat(),
        "version": app.version,
    })


@app.exception_handler(404)
async def custom_404_handler(request: Request, exc):
    # Simply redirect to dashboard or return simple message
    return RedirectResponse(url="/")
