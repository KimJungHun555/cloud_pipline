import secrets
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.config import settings
from app.database.postgres import get_db
from app.models.user import User
from app.storage.redis import get_redis
from app.auth.schema import Credentials, Registration, Profile, TokenResponse
from app.auth.jwt import token_response
from app.auth.dependency import csrf_guard, current_user
from app.auth.service import (
    COOKIE, COOKIE_PATH, passwords, dummy_hash, auth_limits, new_session,
    read_refresh, unauthorized, ROTATE_SCRIPT, REVOKE_SCRIPT, refresh_digest, write_cookie,
)


router = APIRouter(prefix=COOKIE_PATH, tags=["Authentication"])



@router.post("/register", response_model=TokenResponse, status_code=201, dependencies=[Depends(csrf_guard)])
def register(data: Registration, request: Request, response: Response,
             db: Session = Depends(get_db), redis=Depends(get_redis)):
    auth_limits(request, data.email, redis)
    user = User(email=data.email, name=data.name, password_hash=passwords.hash(data.password))
    db.add(user)
    try:
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "이미 등록된 이메일입니다.") from None
    return new_session(user, response, redis)



@router.post("/login", response_model=TokenResponse, dependencies=[Depends(csrf_guard)])
def login(data: Credentials, request: Request, response: Response,
          db: Session = Depends(get_db), redis=Depends(get_redis)):
    auth_limits(request, data.email, redis)
    user = db.scalar(select(User).where(User.email == data.email))
    valid = passwords.verify(data.password, user.password_hash if user else dummy_hash)
    if not user or not valid:
        raise HTTPException(401, "이메일 또는 비밀번호를 확인해주세요.")
    return new_session(user, response, redis)



@router.post("/refresh", response_model=TokenResponse, dependencies=[Depends(csrf_guard)])
def refresh(request: Request, response: Response, db: Session = Depends(get_db), redis=Depends(get_redis)):
    sid, uid, stored = read_refresh(request, redis)
    user = db.get(User, uid)
    if user is None:
        raise unauthorized()
    raw = f"{sid}.{secrets.token_urlsafe(48)}"
    rotated = redis.eval(ROTATE_SCRIPT, 1, f"auth:session:{sid}", stored,
                         f"{uid}:{refresh_digest(raw)}", settings.REFRESH_TOKEN_DAYS * 86400)
    if not rotated:
        raise unauthorized()
    write_cookie(response, raw)
    return token_response(user, sid)



@router.post("/logout", status_code=204, dependencies=[Depends(csrf_guard)])
def logout(request: Request, response: Response, redis=Depends(get_redis)):
    try:
        sid, _, stored = read_refresh(request, redis)
        redis.eval(REVOKE_SCRIPT, 1, f"auth:session:{sid}", stored)
    except HTTPException as error:
        if error.status_code != 401:
            raise
    response.delete_cookie(COOKIE, path=COOKIE_PATH, httponly=True,
                           secure=settings.COOKIE_SECURE, samesite="strict")
    response.headers["Cache-Control"] = "no-store"



@router.get("/me", response_model=Profile)
def me(response: Response, user: User = Depends(current_user)):
    response.headers["Cache-Control"] = "no-store"
    return user
