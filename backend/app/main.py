from fastapi import FastAPI
from app.routers.chat import router as chat_router
from app.routers.rooms import router as rooms_router
from app.routers.service_requests import router as service_requests_router
from fastapi.middleware.cors import CORSMiddleware
from app.routers.chat_history import router as chat_history_router

app = FastAPI(
    title="SmartStay AI",
    description="Intelligent Hotel Guest and Service Assistant",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(chat_router)
app.include_router(rooms_router)
app.include_router(service_requests_router)
app.include_router(chat_history_router)

@app.get("/")
def root():
    return {"message": "Welcome to SmartStay AI"}


@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "application": "SmartStay AI"
    }