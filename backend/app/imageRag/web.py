from urllib.parse import quote

from fastapi import (
    APIRouter,
    File,
    HTTPException,
    Query,
    Request,
    UploadFile
)

from app.imageRag.schema import (
    ImageRagResponse,
    ImageSearchResult
)

from app.imageRag.service import (
    analyze_food_image,
    search_category_images
)


router = APIRouter(
    prefix="/api/image-rag",
    tags=["Image RAG"]
)


@router.post(
    "/search",
    response_model=ImageRagResponse
)
async def search_image_rag(
    request: Request,

    file: UploadFile = File(...),

    top_k: int = Query(
        default=5,
        ge=1,
        le=20
    )
):

    # -----------------------------------------------------
    # 1. 이미지인지 확인
    # -----------------------------------------------------

    if (
        file.content_type is None
        or not file.content_type.startswith("image/")
    ):
        raise HTTPException(
            status_code=400,
            detail="이미지 파일만 업로드할 수 있습니다."
        )

    # -----------------------------------------------------
    # 2. 이미지 읽기
    # -----------------------------------------------------

    image_bytes = await file.read()

    if not image_bytes:
        raise HTTPException(
            status_code=400,
            detail="빈 이미지 파일입니다."
        )

    # 최대 10MB
    max_size = 10 * 1024 * 1024

    if len(image_bytes) > max_size:
        raise HTTPException(
            status_code=413,
            detail="이미지는 최대 10MB까지 가능합니다."
        )

    try:

        # -------------------------------------------------
        # 3. OpenAI 이미지 분석
        # -------------------------------------------------

        analysis = await analyze_food_image(
            image_bytes=image_bytes,
            content_type=file.content_type
        )

        # -------------------------------------------------
        # 4. 해당 음식 폴더에서 이미지 검색
        # -------------------------------------------------

        matched_images = search_category_images(
            category=analysis.matched_category,
            top_k=top_k
        )

        # -------------------------------------------------
        # 5. 이미지 URL 생성
        # -------------------------------------------------

        base_url = str(
            request.base_url
        ).rstrip("/")

        results = []

        for image_path in matched_images:

            relative_path = (
                f"{analysis.matched_category}/"
                f"{image_path.name}"
            )

            encoded_path = quote(
                relative_path,
                safe="/"
            )

            image_url = (
                f"{base_url}/images/{encoded_path}"
            )

            results.append(
                ImageSearchResult(
                    category=analysis.matched_category,
                    filename=image_path.name,
                    url=image_url
                )
            )

        # -------------------------------------------------
        # 6. Response
        # -------------------------------------------------

        return ImageRagResponse(
            food_name=analysis.food_name,
            matched_category=analysis.matched_category,
            confidence=analysis.confidence,
            reason=analysis.reason,
            results=results
        )

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except Exception as e:

        print("Image RAG Error:", e)

        raise HTTPException(
            status_code=500,
            detail="이미지 분석 중 오류가 발생했습니다."
        )