import base64
from pathlib import Path

from openai import AsyncOpenAI

from app.config import settings
from app.imageRag.schema import ImageAnalysis


# ---------------------------------------------------------
# 경로 설정
# ---------------------------------------------------------

# service.py
# backend/app/imageRag/service.py
#
# parents[0] = imageRag
# parents[1] = app
# parents[2] = backend

BASE_DIR = Path(__file__).resolve().parents[2]

IMAGES_DIR = BASE_DIR / "images"


# ---------------------------------------------------------
# OpenAI Client
# ---------------------------------------------------------

client = AsyncOpenAI(
    api_key=settings.OPENAI_API_KEY
)


# ---------------------------------------------------------
# 이미지 카테고리 가져오기
# ---------------------------------------------------------

def get_categories() -> list[str]:

    if not IMAGES_DIR.exists():
        return []

    categories = [
        folder.name
        for folder in IMAGES_DIR.iterdir()
        if folder.is_dir()
    ]

    return sorted(categories)


# ---------------------------------------------------------
# 업로드된 이미지 → Base64
# ---------------------------------------------------------

def image_to_data_url(
    image_bytes: bytes,
    content_type: str
) -> str:

    encoded = base64.b64encode(
        image_bytes
    ).decode("utf-8")

    return (
        f"data:{content_type};base64,{encoded}"
    )


# ---------------------------------------------------------
# OpenAI 이미지 분석
# ---------------------------------------------------------

async def analyze_food_image(
    image_bytes: bytes,
    content_type: str
) -> ImageAnalysis:

    categories = get_categories()

    if not categories:
        raise ValueError(
            "images 폴더에 음식 카테고리가 없습니다."
        )

    category_text = ", ".join(categories)

    image_url = image_to_data_url(
        image_bytes=image_bytes,
        content_type=content_type
    )

    prompt = f"""
너는 한국 음식 이미지 분류 시스템이다.

업로드된 음식 이미지를 분석해서
아래 데이터셋 카테고리 중 가장 적절한
카테고리 하나를 선택해야 한다.

사용 가능한 카테고리:

{category_text}

규칙:

1. matched_category는 반드시 위 카테고리 중
   정확히 하나를 사용한다.

2. food_name은 이미지에서 실제로 보이는
   음식 이름을 작성한다.

3. confidence는 0.0 ~ 1.0 사이 값이다.

4. reason에는 왜 해당 음식이라고 판단했는지
   짧게 설명한다.

5. 새로운 카테고리를 만들지 않는다.
"""

    response = await client.responses.parse(
        model=settings.OPENAI_MODEL,

        input=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "input_text",
                        "text": prompt
                    },
                    {
                        "type": "input_image",
                        "image_url": image_url,
                        "detail": "auto"
                    }
                ]
            }
        ],

        text_format=ImageAnalysis
    )

    result = response.output_parsed

    if result is None:
        raise ValueError(
            "OpenAI 이미지 분석 결과가 없습니다."
        )

    # OpenAI가 혹시 존재하지 않는 카테고리를 반환했는지 검사
    if result.matched_category not in categories:

        # 공백 등을 제거해서 한 번 더 검사
        normalized = {
            category.strip(): category
            for category in categories
        }

        category = normalized.get(
            result.matched_category.strip()
        )

        if category is None:
            raise ValueError(
                f"존재하지 않는 카테고리가 반환되었습니다: "
                f"{result.matched_category}"
            )

        result.matched_category = category

    return result


# ---------------------------------------------------------
# 해당 카테고리 이미지 검색
# ---------------------------------------------------------

def search_category_images(
    category: str,
    top_k: int = 5
) -> list[Path]:

    category_dir = IMAGES_DIR / category

    if not category_dir.exists():
        return []

    allowed_extensions = {
        ".jpg",
        ".jpeg",
        ".png",
        ".webp"
    }

    images = [
        file
        for file in category_dir.iterdir()
        if (
            file.is_file()
            and file.suffix.lower()
            in allowed_extensions
        )
    ]

    images = sorted(images)

    return images[:top_k]