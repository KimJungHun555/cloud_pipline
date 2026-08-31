from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.imageRag.web import router as image_rag_router


app = FastAPI(
    title="Korean Food Image RAG API",
    version="1.0.0"
)


# ---------------------------------------------------------
# CORS
# React Vite Frontend 허용
# ---------------------------------------------------------

origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]


app.add_middleware(
    CORSMiddleware,

    # React 프론트 주소
    allow_origins=origins,

    # 쿠키 / 인증정보 허용
    allow_credentials=True,

    # GET, POST, PUT, DELETE 등 모두 허용
    allow_methods=["*"],

    # Content-Type, Authorization 등 모두 허용
    allow_headers=["*"],
)


# ---------------------------------------------------------
# images 폴더
# ---------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[1]

IMAGES_DIR = BASE_DIR / "images"


app.mount(
    "/images",
    StaticFiles(directory=str(IMAGES_DIR)),
    name="images"
)


# ---------------------------------------------------------
# API Router
# ---------------------------------------------------------

app.include_router(
    image_rag_router
)


# ---------------------------------------------------------
# Server Test
# ---------------------------------------------------------

@app.get("/")
def root():
    return {
        "message": "Image RAG Server Running"
    }