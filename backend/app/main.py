from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from redis.exceptions import RedisError
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from app.auth import router as auth_router, current_user, get_redis
from app.config import settings
from app.database.postgres import get_db

from app.imageRag.web import router as image_rag_router


app = FastAPI(
    title="Korean Food Image RAG API",
    version="1.0.0"
)


# ==========================================
# CORS
# ==========================================

origins = settings.origins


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
    image_rag_router, dependencies=[Depends(current_user)]
)
app.include_router(auth_router)


@app.exception_handler(RedisError)
@app.exception_handler(SQLAlchemyError)
async def storage_unavailable(request, error):
    return JSONResponse(status_code=503, content={"detail": "인증 저장소에 연결할 수 없습니다. 잠시 후 다시 시도해주세요."})


@app.get("/api/health")
def health(db=Depends(get_db), redis=Depends(get_redis)):
    db.execute(text("SELECT 1 FROM users LIMIT 1"))
    redis.ping()
    return {"status": "ok"}


# ==========================================
# Test
# ==========================================

@app.get("/")
def root():
    return {
        "message": "Image RAG Server Running"
    }
