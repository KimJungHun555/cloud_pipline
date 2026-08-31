import jwt
from fastapi import Depends, Header, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session
from app.config import settings
from app.database.postgres import get_db
from app.models.user import User
from app.storage.redis import get_redis
from app.auth.service import unauthorized


bearer = HTTPBearer(auto_error=False)



def csrf_guard(
    request: Request,
    x_csrf_protection: str | None = Header(
        default=None,
        alias="X-CSRF-Protection",
        description="회원가입·로그인·갱신·로그아웃 요청 시 1을 입력하세요.",
        examples=["1"],
    ),
):
    # Custom headers force browser preflight; only configured origins pass CORS.
    if x_csrf_protection != "1":
        raise HTTPException(403, "요청 보안 헤더가 필요합니다.")
    origin = request.headers.get("origin")
    if origin and origin not in settings.origins:
        raise HTTPException(403, "허용되지 않은 사이트의 요청입니다.")



def current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
                 db: Session = Depends(get_db), redis=Depends(get_redis)):
    if credentials is None:
        raise unauthorized()
    try:
        payload = jwt.decode(credentials.credentials, settings.JWT_SECRET, algorithms=["HS256"],
                             issuer=settings.JWT_ISSUER, audience=settings.JWT_AUDIENCE,
                             options={"require": ["sub", "sid", "type", "exp", "iat", "jti"]})
        if payload["type"] != "access" or not isinstance(payload["sid"], str):
            raise unauthorized()
        session = redis.get(f"auth:session:{payload['sid']}")
        if not session or session.split(":", 1)[0] != payload["sub"]:
            raise unauthorized()
        user = db.get(User, payload["sub"])
        if user is None:
            raise unauthorized()
        return user
    except jwt.InvalidTokenError:
        raise unauthorized() from None
