# 한입 · 로그인 / 로컬 실행 / Jenkins 배포

기존 React + FastAPI + OpenAI + S3 음식 이미지 분석 기능에 JWT 인증을 추가했습니다.
S3 버킷, 이미지 프리픽스와 조회 방식은 그대로 사용합니다. 회원 정보는 PostgreSQL,
로그인 세션은 Redis에 저장합니다. Redis는 Jenkins **안에 설치하는 것이 아니라**
Jenkins가 Docker Compose로 함께 배포하는 독립 서비스입니다.

## 먼저 알아둘 점

- 기존 `.env`와 `.git`을 덮어쓰지 않습니다. 비밀키를 Git에 올리지 마세요.
- `git push`만으로 최초 설정까지 끝나지는 않습니다. Jenkins의 `project-env` 비밀 파일에
  새 인증 환경변수를 한 번 추가해야 합니다. 이후에는 기존 파이프라인으로 배포합니다.
- 운영 사이트는 HTTPS가 필요합니다. 현재 Nginx는 HTTP 80 포트이므로 기존 ALB/리버스 프록시에서
  HTTPS를 종료하고 HTTP 접근을 HTTPS로 리다이렉트하세요. 인증 요청을 HTTP로 보내지 마세요.
- 확인 완료: 인증·마이그레이션 자동 테스트 12개(SQLite + fakeredis), 프론트엔드 빌드·린트,
  Docker Compose 설정 문법 검사.
  실제 RDS의 `postgres` DB에 `users`와 `alembic_version`을 생성하고, EC2 SSH 터널로
  RDS 연결 및 Redis PONG 응답을 확인했습니다. 전체 Jenkins 배포와 S3/OpenAI 호출은 미검증입니다.

## 1. 로컬 실행 (Windows)

현재 구성은 로컬 앱이 EC2의 SSH 터널을 통해 RDS와 Redis에 접속합니다.
Python 3.13 이상, uv, Node.js, OpenSSH 클라이언트가 필요하며 이 방식에서는 로컬 Docker가 필요 없습니다.
이미 8000 포트에서 백엔드를 실행 중이라면 이전 서버를 종료한 뒤 시작하세요.

1. `backend/start_ssh_tunnel.cmd`를 실행하고 창을 열어둡니다.
2. 다른 창에서 `backend/start_local_auth.cmd`를 실행합니다. 의존성을 확인하고 테이블 마이그레이션 후 API를 시작합니다.
3. 터미널을 사용하면 backend 폴더에서 `uv run --locked python start_ssh_tunnel.py`를 실행한 뒤,
   다른 터미널에서 `uv run --locked uvicorn app.main:app --reload`로 API만 실행할 수도 있습니다.
4. 또 다른 터미널에서 프론트엔드를 시작합니다.

로컬 `.env`의 `DATABASE_URL`은 `127.0.0.1:15432`, `REDIS_URL`은 `127.0.0.1:16379`입니다.
SSH 접속용 호스트·사용자·키 경로도 `.env`에 있습니다. 비밀번호와 원래 RDS 주소는 유지했습니다.
`COMPOSE_DATABASE_URL` 및 운영용 `.env.jenkins`는 실제 RDS 주소를 유지하므로 Jenkins는 로컬 터널을 사용하지 않습니다.
IDE에 설정한 SSH 터널은 Python 프로그램에 자동 적용되지 않으므로 위 실행 파일을 따로 켜야 합니다.
이미 터널을 실행 중이면 같은 포트로 두 번째 터널을 실행하지 마세요.

별도 로컬 DB/Redis 컨테이너 방식을 사용하려면 `.env.example`을 참고해 환경을 분리하세요.
`SSH_HOST`가 없는 로컬 구성에서 `start_local_auth.cmd`는 기존처럼 로컬 Docker 저장소를 실행합니다.

```powershell
cd frontend
npm ci
npm run dev
```

브라우저에서 Vite가 출력한 주소(기본 `http://localhost:5173`)를 열고 회원가입합니다.
화면 오른쪽에서 로그인/회원가입, 왼쪽에서 사진 선택·분석을 할 수 있습니다.
헤더와 사이드바에서 이미지 분석 / 내 계정 / 이용 안내를 이동합니다.
모바일에서는 메뉴 버튼으로 사이드바를 열며, 좁은 화면은 세로 배치로 바뀝니다.
큰 결과 목록은 결과 영역 안에서 스크롤합니다.

로그인 확인만 할 때는 OpenAI/AWS 키가 없어도 됩니다. 실제 음식 분석은 기존 OpenAI 키,
S3 접근 권한과 데이터셋이 있어야 합니다. 분석 사진은 기존 흐름대로 OpenAI에 전송되며,
관련 이미지는 S3의 **같은 카테고리**에서 조회합니다. 벡터 유사도 순위 검색은 아닙니다.

## 2. users 테이블만 만들기

### Swagger에서 회원가입 테스트

`http://localhost:8000/docs`에서 `POST /api/auth/register` → Try it out을 누르고,
Parameters의 `X-CSRF-Protection`에 `1`을 입력한 뒤 JSON을 작성해 Execute를 누르세요.
이 헤더가 없거나 값이 다르면 403으로 거부합니다. 프론트엔드는 이 헤더를 자동 전송합니다.
로컬 `.env`의 `ALLOWED_ORIGINS`에는 기존 프론트엔드 주소에 더해
`http://localhost:8000,http://127.0.0.1:8000`을 포함해야 합니다.
`.env`를 수정한 후에는 백엔드를 재시작하세요. 운영 `.env.jenkins`에는 로컬 주소를 추가하지 않습니다.

PostgreSQL이 이미 실행 중이면 프로젝트 `.env`의 `DATABASE_URL`을 해당 DB에 맞추고
`backend/create_user_table.cmd`를 더블클릭하세요.
현재 RDS 구성에서는 SSH 터널을 먼저 실행해야 합니다. 이 DB의 테이블 생성은 이미 완료했습니다.

- `.venv` 준비 → 누락된 로컬 설정 추가 → PostgreSQL 연결 확인 → Alembic 마이그레이션 실행.
- `users`와 `alembic_version` 테이블을 생성합니다. 재실행해도 회원 데이터는 유지됩니다.
- 데이터베이스 자체는 미리 있어야 합니다. Docker 방식은 시작 시 `POSTGRES_DB`를 생성합니다.
- 별도 PostgreSQL을 쓰면 DB 사용자에게 대상 DB/schema의 테이블 생성 권한이 필요합니다.
- Redis는 **테이블 생성에 필요하지 않습니다**. 실제 로그인에는 필요합니다.
- 이미 이름이 같은 `users` 테이블이 다른 구조로 존재하면 실패시킵니다. 임의 삭제하거나
  자동으로 `stamp`하지 말고 기존 스키마와 마이그레이션을 먼저 비교하세요.

이미 가상환경이 준비됐다면 터미널에서도 실행할 수 있습니다.

```powershell
cd backend
.venv\Scripts\python.exe create_user_table.py
```

테이블 구조:

| 컬럼 | 내용 |
| --- | --- |
| id | UUID 문자열, 기본키 |
| email | 소문자로 정규화된 이메일, UNIQUE |
| name | 표시 이름 |
| password_hash | Argon2id 비밀번호 해시 |
| created_at | 가입 시각 |

## 3. PostgreSQL / Redis 직접 확인

프로젝트 루트에서 아래 명령으로 psql에 접속한 뒤 `backend/verify_postgres.sql`의 SQL을 실행하세요.
`.env`에서 사용자나 DB 이름을 바꿨다면 `food`도 바꿉니다.

```powershell
docker compose -f docker-compose.local.yml exec postgres psql -U food -d food
```

```sql
SELECT id, email, name, created_at,
       password_hash LIKE '$argon2id$%' AS uses_argon2id
FROM users ORDER BY created_at DESC LIMIT 20;
SELECT version_num FROM alembic_version;
```

회원가입 후 `uses_argon2id = true`여야 합니다. 비밀번호 원문은 저장하지 않습니다.

```powershell
docker compose -f docker-compose.local.yml exec redis redis-cli --scan --pattern 'auth:session:*'
```

실제 PostgreSQL·Redis와 API가 실행 중일 때 전체 인증 연결을 확인할 수 있습니다.

```powershell
cd backend
.venv\Scripts\python.exe verify_local_auth.py
```

무작위 테스트 계정을 만들고 DB 해시, Redis TTL, JWT 인증, 토큰 갱신, 로그아웃 후
접근 거절을 확인합니다. 종료 시 그 테스트 계정과 세션만 정리합니다.
일반 회원이나 테이블을 지우지 않습니다. 로컬 HTTP 검증용이므로 COOKIE_SECURE=false로 실행하세요.

## 4. AWS / Jenkins 최초 설정

Jenkins Credential ID **`project-env`**는 기존처럼 Secret file을 사용합니다.
기존 OpenAI/S3 설정을 유지한 파일에 다음 항목을 추가하세요.
JWT 키와 DB 비밀번호 예시 문구는 실제 무작위 값으로 반드시 바꿉니다.

```dotenv
APP_ENV=production
JWT_SECRET=REPLACE_WITH_64_HEX_CHARACTERS
POSTGRES_USER=food
POSTGRES_PASSWORD=REPLACE_WITH_RANDOM_HEX_PASSWORD
POSTGRES_DB=food
COOKIE_SECURE=true
ALLOWED_ORIGINS=https://YOUR_SITE_DOMAIN
ACCESS_TOKEN_MINUTES=15
REFRESH_TOKEN_DAYS=7
```

키 생성: `python -c "import secrets; print(secrets.token_hex(32))"`
DB 비밀번호는 별도로 생성하세요. hex 비밀번호는 URL 인코딩 문제를 피할 수 있습니다.
위 `JWT_SECRET` 예시는 길이 검증에도 걸리도록 되어 있어 그대로 배포할 수 없습니다.

같은 Compose의 DB/Redis를 쓰면 내부 주소 `postgres:5432`, `redis:6379`가 자동 적용됩니다.
호스트 실행용 `.env`의 localhost 주소를 컨테이너에 그대로 넣지 않습니다.
RDS/ElastiCache 등 외부 저장소를 쓸 때는 Compose용 주소를 명시하세요.

```dotenv
COMPOSE_DATABASE_URL=postgresql+psycopg://USER:URL_ENCODED_PASSWORD@RDS_HOST:5432/food?sslmode=require
COMPOSE_REDIS_URL=rediss://USER:URL_ENCODED_PASSWORD@REDIS_HOST:6379/0
```

외부 저장소 전용으로 운영할 때는 Compose와 Jenkins의 `postgres`, `redis` 시작 단계를
제거하고 `depends_on`도 함께 정리하세요. 기본 제공 설정은 동일 호스트의 독립 컨테이너 방식입니다.

프론트는 기본 `/api` 상대 주소를 사용하므로 도메인을 바꿔도 빌드를 수정할 필요가 없습니다.
서로 다른 도메인에 프론트/API를 나누는 것은 주소 변경만으로 끝나지 않습니다.
현재 refresh 쿠키는 SameSite=Strict이므로 같은 사이트/출처의 Nginx `/api` 구성을 권장합니다.

파이프라인 순서:

1. Git checkout, `project-env` 복사 및 Compose 설정 검사
2. 백엔드와 프론트 이미지 빌드
3. 인증 테스트 컨테이너 실행
4. PostgreSQL·Redis 기동 및 healthcheck
5. `alembic upgrade head`로 users 테이블 생성/변경
6. 백엔드·Nginx 기동 및 `/api/health` 확인

Compose v2의 `--wait`를 지원해야 합니다. 배포 때 `docker compose down`을 호출하지 않으며,
DB/Redis는 named volume에 보관됩니다. `docker compose down -v`는 데이터를 삭제하므로 사용하지 마세요.
DB 비밀번호는 기존 데이터 볼륨 생성 이후 `.env`만 바꿔서는 변경되지 않습니다.
실제 PostgreSQL 비밀번호도 관리 절차에 따라 바꿔야 합니다.

S3 접근은 기존 인증 방식을 유지하세요. EC2 IAM 역할 사용을 권장하며 비밀키를 Git에 넣지 않습니다.
Redis/PostgreSQL 포트를 AWS 보안그룹에 공개하지 마세요. 기본 배포 Compose는 두 포트를 호스트에 열지 않습니다.
프록시를 통한 로그인 제한은 기본적으로 API가 보는 프록시 IP와 이메일을 기준으로 동작합니다.
사용자별 IP 제한이 필요하면 Uvicorn에 **실제 신뢰할 Nginx/프록시 주소만** 설정하세요.
`FORWARDED_ALLOW_IPS=*`를 외부에서 직접 접근할 수 있는 API에 적용하지 마세요.

배포 실패 시 자동 롤백은 제공하지 않습니다. 로그와 DB 마이그레이션 상태를 확인하고
이전 이미지/코드로 복구하세요. 운영 DB 백업은 별도로 구성해야 합니다.

## 5. 인증 API

인증 POST에는 `X-CSRF-Protection: 1` 헤더가 필요합니다.
브라우저 요청의 Origin은 ALLOWED_ORIGINS에 등록된 값이어야 합니다.

| 경로 | 동작 |
| --- | --- |
| POST /api/auth/register | 이메일·이름·비밀번호로 가입 후 로그인 |
| POST /api/auth/login | 이메일·비밀번호 확인 후 로그인 |
| POST /api/auth/refresh | HttpOnly refresh 쿠키 교체, 새 JWT 발급 |
| POST /api/auth/logout | 현재 Redis 세션과 쿠키 삭제 |
| GET /api/auth/me | Bearer JWT로 현재 회원 확인 |
| POST /api/image-rag/search | 로그인한 사용자만 기존 음식 이미지 분석 실행 |
| GET /api/health | DB 테이블 및 Redis 연결 확인 |

JWT access token은 15분이며 브라우저 메모리에만 보관합니다. refresh credential은
HttpOnly 쿠키에 저장하고 Redis에는 그 SHA-256 해시와 회원 ID만 7일 TTL로 저장합니다.
갱신할 때 Redis Lua로 원자적으로 교체해 같은 refresh credential을 두 번 쓸 수 없도록 합니다.
재사용 시 요청을 거절합니다(전체 세션 강제 취소 정책은 아닙니다).
로그아웃 후엔 같은 JWT도 즉시 거절합니다. Redis 장애 시 인증을 허용하지 않고 503을 반환합니다.
로그인 요청은 이메일별 10회/분, IP별 60회/분으로 제한합니다.
비밀번호는 4~128자입니다. 이메일 인증, 비밀번호 재설정, 소셜 로그인은 이번 범위에 포함하지 않았습니다.

## 6. 자동 테스트

```powershell
cd backend
uv sync --locked
uv run --locked python -m pytest -q
```

자동 테스트는 SQLite + fakeredis를 사용합니다. 실제 PostgreSQL 검증을 대신하지 않습니다.
프론트 확인: `cd frontend`에서 `npm run build`, `npm run lint`.

uv 환경은 `pyproject.toml`과 `uv.lock`을 기준으로 설치합니다. pip가 포함되지 않은 uv 가상환경도
정상입니다. 서버는 backend 폴더에서 `uv run --locked uvicorn app.main:app --reload`로 실행합니다.
`Booktype`은 이 프로젝트에서 사용하지 않으며 오래된 Python 2용 redis 코드를 포함하므로 설치하지 마세요.
Docker 이미지는 기존처럼 `requirements.txt`를 사용합니다. 의존성을 변경하면 두 목록을 함께 맞추세요.

## EC2 Redis 연결 확인 (2026-08-31)

EC2의 기존 `food-image-rag` Compose 프로젝트에 Redis 서비스만 먼저 실행했습니다.
기존 Nginx, 백엔드, Jenkins 컨테이너와 RDS 데이터는 변경하지 않았습니다.
Redis 컨테이너는 `food-image-rag-redis-1`, 영속 볼륨은 `food-image-rag_redis-data`입니다.
호스트 포트는 `127.0.0.1:6379`에만 연결했고, PC에서 SSH 터널을 통한 PING/PONG을 확인했습니다.
초기 실행용 파일은 EC2의 `/home/ubuntu/food-image-rag-redis-bootstrap/compose.yml`에 있습니다.
이후 전체 Jenkins 배포는 프로젝트 루트 Compose의 동일한 Redis 서비스·볼륨을 사용합니다.
SSH 접속용 Redis 포트는 기본 `docker-compose.yml`을 수정하지 않고 Jenkinsfile에서 관리합니다.
Jenkins의 `Deployment settings` 단계가 `.jenkins-compose.override.yml`을 생성하고,
`COMPOSE_FILE`로 기본 파일과 함께 적용합니다. 생성 파일은 배포 종료 시 삭제합니다.
기본 Compose 파일만 수동 실행하면 이 포트 설정은 적용되지 않으므로, 운영 배포는 Jenkins로 진행하세요.
Redis만 포함한 초기 실행 파일에 `--remove-orphans`를 사용하면 다른 앱 서비스가 삭제될 수 있으니 사용하지 마세요.
IDE 일반 탭은 호스트 `127.0.0.1`, 포트 `6379`, 인증 `No auth`, DB `0`으로 설정하고,
SSH 탭에는 EC2 접속 구성을 선택합니다. EC2 보안 그룹에서 6379를 공개하지 않습니다.

참고: [FastAPI JWT/비밀번호 해시 안내](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/),
[Redis Lua 원자적 실행](https://redis.io/docs/latest/develop/programmability/eval-intro/).
