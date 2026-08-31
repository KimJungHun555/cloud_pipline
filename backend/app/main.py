from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.imageRag.web import router as image_rag_router


app = FastAPI(
    title="Korean Food Image RAG API",
    version="1.0.0"
)


# ==========================================
# CORS
# ==========================================

origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]


app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================
# Router
# ==========================================

app.include_router(
    image_rag_router
)


# ==========================================
# Test
# ==========================================

@app.get("/")
def root():
    return {
        "message": "Image RAG Server Running"
    }