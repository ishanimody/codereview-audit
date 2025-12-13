from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import Base, engine
from .routers import submissions, submission_details


app = FastAPI(title="CodeAudit — Local Version")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://codereview-audit.vercel.app",
        "https://codereview-audit-msixzaokh-ishani-modys-projects.vercel.app",  # Vercel frontend
        "http://localhost:3000",                # local React dev
        "http://localhost:5173",                # if you ever use Vite
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(submissions.router)
app.include_router(submission_details.router)