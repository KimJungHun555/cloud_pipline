from datetime import datetime, timedelta, timezone
from uuid import uuid4
import jwt
from app.config import settings
from app.auth.schema import Profile, TokenResponse


def token_response(user, sid):
    now = datetime.now(timezone.utc)
    access = jwt.encode({"sub": user.id, "sid": sid, "type": "access", "jti": str(uuid4()),
                         "iat": now, "exp": now + timedelta(minutes=settings.ACCESS_TOKEN_MINUTES),
                         "iss": settings.JWT_ISSUER, "aud": settings.JWT_AUDIENCE},
                        settings.JWT_SECRET, algorithm="HS256")
    return TokenResponse(access_token=access, user=Profile.model_validate(user))
