from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from app.api.universities import router as universities_router
from app.api.admin import router as admin_router
from app.api.auth import router as auth_router
from app.dependencies import get_current_user
from app.api import programs
from app.api import auth
from app.api import universities
from app.api import admin
from app.api import courses
from app.api import prerequisites
from app.api import students
from app.api.requirements import router as requirements_router
from app.api import planner
from app.api.coordinator import router as coordinator_router
from app.api.documents import router as documents_router
from app.api.course_offerings import router as course_offerings_router
from app.api.policies import router as policies_router


app = FastAPI(
    title="Student Course Planner",
    description="A university degree planning and course scheduling system",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(universities_router)
app.include_router(admin_router)
app.include_router(programs.router)
app.include_router(courses.router)
app.include_router(prerequisites.router)
app.include_router(students.router)
app.include_router(requirements_router)
app.include_router(planner.router)
app.include_router(coordinator_router)
app.include_router(documents_router)
app.include_router(course_offerings_router)
app.include_router(policies_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to Student Course Planner!",
        "status": "Application is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.get("/auth/me")
def get_my_profile(current_user: dict = Depends(get_current_user)):
    return {
        "message": "Authenticated user",
        "user": current_user
    }
