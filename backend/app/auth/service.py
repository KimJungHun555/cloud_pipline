import hashlib
import secrets
from fastapi import HTTPException
from pwdlib import PasswordHash
from app.config import settings
from app.auth.jwt import token_response


passwords = PasswordHash.recommended()



dummy_hash = passwords.hash(secrets.token_urlsafe(32))



COOKIE = "food_refresh"



COOKIE_PATH = "/api/auth"



def unauthorized():
    return HTTPException(401, "로그인이 만료되었습니다. 다시 로그인해주세요.", headers={"WWW-Authenticate": "Bearer"})



LIMIT_SCRIPT = """
local count = redis.call('INCR', KEYS[1])
if count == 1 then redis.call('EXPIRE', KEYS[1], ARGV[1]) end
return count
"""



def limit(redis, key, maximum, seconds=60):
    digest = hashlib.sha256(key.encode()).hexdigest()
    if redis.eval(LIMIT_SCRIPT, 1, f"auth:limit:{digest}", seconds) > maximum:
        raise HTTPException(429, "요청이 많습니다. 잠시 후 다시 시도해주세요.", headers={"Retry-After": str(seconds)})



def auth_limits(request, email, redis):
    # Proxy trust is configured in Uvicorn, never parse arbitrary forwarded headers here.
    limit(redis, f"ip:{request.client.host if request.client else 'unknown'}", 60)
    limit(redis, f"email:{email}", 10)



def refresh_digest(raw):
    return hashlib.sha256(raw.encode()).hexdigest()



def write_cookie(response, raw):
    response.set_cookie(COOKIE, raw, max_age=settings.REFRESH_TOKEN_DAYS * 86400,
                        httponly=True, secure=settings.COOKIE_SECURE, samesite="strict", path=COOKIE_PATH)
    response.headers["Cache-Control"] = "no-store"



def new_session(user, response, redis):
    sid = secrets.token_urlsafe(24)
    raw = f"{sid}.{secrets.token_urlsafe(48)}"
    redis.set(f"auth:session:{sid}", f"{user.id}:{refresh_digest(raw)}", ex=settings.REFRESH_TOKEN_DAYS * 86400)
    write_cookie(response, raw)
    return token_response(user, sid)



ROTATE_SCRIPT = """
if redis.call('GET', KEYS[1]) == ARGV[1] then
  redis.call('SET', KEYS[1], ARGV[2], 'EX', ARGV[3])
  return 1
end
return 0
"""



REVOKE_SCRIPT = """
if redis.call('GET', KEYS[1]) == ARGV[1] then
  return redis.call('DEL', KEYS[1])
end
return 0
"""



def read_refresh(request, redis):
    raw = request.cookies.get(COOKIE, "")
    if len(raw) > 256 or "." not in raw:
        raise unauthorized()
    sid = raw.split(".", 1)[0]
    stored = redis.get(f"auth:session:{sid}")
    if not stored:
        raise unauthorized()
    uid, digest = stored.split(":", 1)
    if not secrets.compare_digest(digest, refresh_digest(raw)):
        raise unauthorized()
    return sid, uid, stored
