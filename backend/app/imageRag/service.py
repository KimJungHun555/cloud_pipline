import base64

from openai import AsyncOpenAI
from botocore.exceptions import ClientError, BotoCoreError

from app.config import settings
from app.imageRag.schema import ImageAnalysis

from app.storage.s3 import (
    s3_client,
    BUCKET_NAME,
    IMAGE_PREFIX,
    list_images_with_urls,
)


# =========================================================
# OpenAI Client
# =========================================================

client = AsyncOpenAI(
    api_key=settings.OPENAI_API_KEY
)


# =========================================================
# S3 음식 카테고리 조회
#
# S3:
#
# shawn-s3-resource
# └─ images/
#    ├─ 갈비탕/
#    ├─ 김밥/
#    ├─ 떡국/
#    └─ ...
# =========================================================

def get_categories() -> list[str]:

    prefix = f"{IMAGE_PREFIX}/"

    try:

        response = s3_client.list_objects_v2(
            Bucket=BUCKET_NAME,
            Prefix=prefix,
            Delimiter="/",
        )

        categories = []

        for item in response.get(
            "CommonPrefixes",
            [],
        ):

            category_prefix = item["Prefix"]

            # images/김밥/
            #       ↓
            # 김밥

            category = (
                category_prefix
                .replace(prefix, "", 1)
                .rstrip("/")
            )

            if category:
                categories.append(category)

        return sorted(categories)

    except (
        ClientError,
        BotoCoreError,
    ) as e:

        raise RuntimeError(
            f"S3 카테고리 조회 실패: {e}"
        ) from e


# =========================================================
# 업로드된 이미지 → Base64 Data URL
# =========================================================

def image_to_data_url(
    image_bytes: bytes,
    content_type: str,
) -> str:

    encoded = base64.b64encode(
        image_bytes
    ).decode("utf-8")

    return (
        f"data:{content_type};base64,{encoded}"
    )


# =========================================================
# OpenAI 음식 이미지 분석
# =========================================================

async def analyze_food_image(
    image_bytes: bytes,
    content_type: str,
) -> ImageAnalysis:

    # -----------------------------------------------------
    # 1. S3에서 실제 음식 카테고리 가져오기
    # -----------------------------------------------------

    categories = get_categories()

    if not categories:

        raise ValueError(
            "S3 images 폴더에 "
            "음식 카테고리가 없습니다."
        )


    # -----------------------------------------------------
    # 2. 카테고리를 OpenAI Prompt에 전달
    # -----------------------------------------------------

    category_text = ", ".join(
        categories
    )


    # -----------------------------------------------------
    # 3. 업로드 이미지 → Base64
    # -----------------------------------------------------

    image_url = image_to_data_url(
        image_bytes=image_bytes,
        content_type=content_type,
    )


    # -----------------------------------------------------
    # 4. Prompt
    # -----------------------------------------------------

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


    # -----------------------------------------------------
    # 5. OpenAI 이미지 분석
    # -----------------------------------------------------

    response = await client.responses.parse(

        model=settings.OPENAI_MODEL,

        input=[
            {
                "role": "user",

                "content": [
                    {
                        "type": "input_text",
                        "text": prompt,
                    },
                    {
                        "type": "input_image",
                        "image_url": image_url,
                        "detail": "auto",
                    },
                ],
            }
        ],

        text_format=ImageAnalysis,
    )


    result = response.output_parsed


    # -----------------------------------------------------
    # 6. 결과 확인
    # -----------------------------------------------------

    if result is None:

        raise ValueError(
            "OpenAI 이미지 분석 결과가 없습니다."
        )


    # -----------------------------------------------------
    # 7. 존재하지 않는 카테고리 방지
    # -----------------------------------------------------

    if result.matched_category not in categories:

        normalized = {
            category.strip(): category
            for category in categories
        }

        category = normalized.get(
            result.matched_category.strip()
        )

        if category is None:

            raise ValueError(
                "존재하지 않는 카테고리가 "
                f"반환되었습니다: "
                f"{result.matched_category}"
            )

        result.matched_category = category


    return result


# =========================================================
# S3 카테고리 이미지 검색
# =========================================================

def search_category_images(
    category: str,
    top_k: int = 5,
) -> list[dict]:

    """
    예:

    category = "김밥"

    ↓

    S3

    shawn-s3-resource
    └─ images/
       └─ 김밥/
          ├─ Img_001.jpg
          ├─ Img_002.jpg
          └─ ...

    ↓

    Presigned URL 포함 Top K 반환
    """

    categories = get_categories()


    # -----------------------------------------------------
    # 존재하는 카테고리인지 확인
    # -----------------------------------------------------

    if category not in categories:

        return []


    # -----------------------------------------------------
    # S3 이미지 조회
    # -----------------------------------------------------

    images = list_images_with_urls(
        category=category,
        limit=top_k,
        expires_in=3600,
    )


    return images