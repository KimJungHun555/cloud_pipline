#s3 crud 코드

import mimetypes
import uuid
from pathlib import Path
from typing import BinaryIO

import boto3

from botocore.exceptions import (
    BotoCoreError,
    ClientError,
)

from app.config import settings


# =========================================================
# S3 Client
# =========================================================

s3_client = boto3.client(
    "s3",
    region_name=settings.AWS_REGION,
)


BUCKET_NAME = settings.S3_BUCKET_NAME

IMAGE_PREFIX = settings.S3_IMAGE_PREFIX.strip("/")


# =========================================================
# 공통
# =========================================================

ALLOWED_IMAGE_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp",
    ".gif",
}


def _validate_image_filename(
    filename: str,
) -> None:
    """
    이미지 확장자 검사
    """

    extension = Path(filename).suffix.lower()

    if extension not in ALLOWED_IMAGE_EXTENSIONS:
        raise ValueError(
            "지원하지 않는 이미지 형식입니다. "
            "jpg, jpeg, png, webp, gif만 가능합니다."
        )


def _safe_filename(
    filename: str,
) -> str:
    """
    경로 조작 방지.
    파일명만 추출합니다.
    """

    return Path(filename).name


def _make_key(
    filename: str,
    category: str | None = None,
) -> str:
    """
    S3 Object Key 생성

    category 없음:
    images/test.jpg

    category=김밥:
    images/김밥/test.jpg
    """

    filename = _safe_filename(filename)

    if category:

        category = category.strip().strip("/")

        return (
            f"{IMAGE_PREFIX}/"
            f"{category}/"
            f"{filename}"
        )

    return (
        f"{IMAGE_PREFIX}/"
        f"{filename}"
    )


def _get_content_type(
    filename: str,
) -> str:

    content_type, _ = mimetypes.guess_type(
        filename
    )

    return (
        content_type
        or "application/octet-stream"
    )


# =========================================================
# CREATE
# 이미지 업로드
# =========================================================

def upload_image(
    file: BinaryIO,
    filename: str,
    category: str | None = None,
    content_type: str | None = None,
    unique_name: bool = False,
) -> dict:

    """
    이미지 파일을 S3에 업로드합니다.

    예:
    images/김밥/Img_001.jpg
    """

    _validate_image_filename(
        filename
    )

    filename = _safe_filename(
        filename
    )


    # 같은 이름 충돌 방지가 필요하면 UUID 추가
    if unique_name:

        extension = Path(
            filename
        ).suffix

        filename = (
            f"{uuid.uuid4().hex}"
            f"{extension}"
        )


    key = _make_key(
        filename=filename,
        category=category,
    )


    if content_type is None:

        content_type = (
            _get_content_type(
                filename
            )
        )


    try:

        s3_client.upload_fileobj(
            Fileobj=file,
            Bucket=BUCKET_NAME,
            Key=key,
            ExtraArgs={
                "ContentType": content_type
            },
        )


        return {
            "bucket": BUCKET_NAME,
            "key": key,
            "filename": filename,
            "category": category,
        }


    except (
        ClientError,
        BotoCoreError,
    ) as e:

        raise RuntimeError(
            f"S3 이미지 업로드 실패: {e}"
        ) from e


# =========================================================
# CREATE
# bytes 방식 업로드
# =========================================================

def upload_image_bytes(
    image_bytes: bytes,
    filename: str,
    category: str | None = None,
    content_type: str | None = None,
) -> dict:

    """
    bytes 데이터를 S3에 직접 저장합니다.
    """

    _validate_image_filename(
        filename
    )

    filename = _safe_filename(
        filename
    )

    key = _make_key(
        filename=filename,
        category=category,
    )


    if content_type is None:

        content_type = (
            _get_content_type(
                filename
            )
        )


    try:

        s3_client.put_object(
            Bucket=BUCKET_NAME,
            Key=key,
            Body=image_bytes,
            ContentType=content_type,
        )


        return {
            "bucket": BUCKET_NAME,
            "key": key,
            "filename": filename,
            "category": category,
        }


    except (
        ClientError,
        BotoCoreError,
    ) as e:

        raise RuntimeError(
            f"S3 이미지 업로드 실패: {e}"
        ) from e


# =========================================================
# READ
# 이미지 목록 조회
# =========================================================

def list_images(
    category: str | None = None,
    limit: int | None = None,
) -> list[dict]:

    """
    S3 images 폴더 이미지 목록 조회

    category=None
        images/ 전체

    category="김밥"
        images/김밥/ 만 조회
    """

    if category:

        prefix = (
            f"{IMAGE_PREFIX}/"
            f"{category.strip().strip('/')}/"
        )

    else:

        prefix = (
            f"{IMAGE_PREFIX}/"
        )


    images = []

    paginator = (
        s3_client
        .get_paginator(
            "list_objects_v2"
        )
    )


    try:

        pages = paginator.paginate(
            Bucket=BUCKET_NAME,
            Prefix=prefix,
        )


        for page in pages:

            for obj in page.get(
                "Contents",
                [],
            ):

                key = obj["Key"]

                extension = (
                    Path(key)
                    .suffix
                    .lower()
                )


                if (
                    extension
                    not in
                    ALLOWED_IMAGE_EXTENSIONS
                ):
                    continue


                images.append({
                    "key": key,
                    "filename": (
                        Path(key).name
                    ),
                    "size": obj["Size"],
                    "last_modified": (
                        obj[
                            "LastModified"
                        ].isoformat()
                    ),
                })


                if (
                    limit is not None
                    and len(images) >= limit
                ):

                    return images


        return images


    except (
        ClientError,
        BotoCoreError,
    ) as e:

        raise RuntimeError(
            f"S3 이미지 목록 조회 실패: {e}"
        ) from e


# =========================================================
# READ
# 특정 이미지 존재 여부
# =========================================================

def image_exists(
    key: str,
) -> bool:

    try:

        s3_client.head_object(
            Bucket=BUCKET_NAME,
            Key=key,
        )

        return True


    except ClientError as e:

        error_code = (
            e.response
            .get("Error", {})
            .get("Code")
        )


        if error_code in {
            "404",
            "NoSuchKey",
            "NotFound",
        }:

            return False


        raise


# =========================================================
# READ
# Presigned URL 생성
# =========================================================

def get_image_url(
    key: str,
    expires_in: int = 3600,
) -> str:

    """
    private S3 bucket 이미지를
    프론트에서 잠시 볼 수 있는 URL 생성

    기본 유효시간: 1시간
    """

    try:

        url = (
            s3_client
            .generate_presigned_url(
                ClientMethod="get_object",

                Params={
                    "Bucket": BUCKET_NAME,
                    "Key": key,
                },

                ExpiresIn=expires_in,
            )
        )


        return url


    except (
        ClientError,
        BotoCoreError,
    ) as e:

        raise RuntimeError(
            f"S3 이미지 URL 생성 실패: {e}"
        ) from e


# =========================================================
# READ
# 이미지 목록 + URL
# =========================================================

def list_images_with_urls(
    category: str | None = None,
    limit: int | None = None,
    expires_in: int = 3600,
) -> list[dict]:

    images = list_images(
        category=category,
        limit=limit,
    )


    results = []


    for image in images:

        results.append({
            **image,

            "url": get_image_url(
                key=image["key"],
                expires_in=expires_in,
            ),
        })


    return results


# =========================================================
# UPDATE
# 같은 key의 이미지 덮어쓰기
# =========================================================

def update_image(
    key: str,
    file: BinaryIO,
    content_type: str | None = None,
) -> dict:

    """
    기존 S3 이미지 덮어쓰기

    S3는 일반적인 DB UPDATE가 없으므로
    같은 Object Key로 다시 PUT하면
    기존 객체가 교체됩니다.
    """

    filename = Path(
        key
    ).name


    _validate_image_filename(
        filename
    )


    if content_type is None:

        content_type = (
            _get_content_type(
                filename
            )
        )


    if not image_exists(
        key
    ):

        raise FileNotFoundError(
            f"존재하지 않는 이미지입니다: {key}"
        )


    try:

        s3_client.upload_fileobj(
            Fileobj=file,
            Bucket=BUCKET_NAME,
            Key=key,

            ExtraArgs={
                "ContentType": content_type
            },
        )


        return {
            "bucket": BUCKET_NAME,
            "key": key,
            "filename": filename,
        }


    except (
        ClientError,
        BotoCoreError,
    ) as e:

        raise RuntimeError(
            f"S3 이미지 수정 실패: {e}"
        ) from e


# =========================================================
# UPDATE
# 이미지 이동 / 이름 변경
# =========================================================

def move_image(
    old_key: str,
    new_filename: str,
    new_category: str | None = None,
) -> dict:

    """
    S3에는 rename 명령이 없으므로

    COPY
       ↓
    DELETE

    방식으로 파일명/폴더를 변경합니다.
    """

    _validate_image_filename(
        new_filename
    )


    if not image_exists(
        old_key
    ):

        raise FileNotFoundError(
            f"존재하지 않는 이미지입니다: {old_key}"
        )


    new_key = _make_key(
        filename=new_filename,
        category=new_category,
    )


    try:

        # 새 위치에 복사
        s3_client.copy_object(
            Bucket=BUCKET_NAME,

            CopySource={
                "Bucket": BUCKET_NAME,
                "Key": old_key,
            },

            Key=new_key,
        )


        # 기존 파일 삭제
        s3_client.delete_object(
            Bucket=BUCKET_NAME,
            Key=old_key,
        )


        return {
            "old_key": old_key,
            "new_key": new_key,
        }


    except (
        ClientError,
        BotoCoreError,
    ) as e:

        raise RuntimeError(
            f"S3 이미지 이동 실패: {e}"
        ) from e


# =========================================================
# DELETE
# 이미지 삭제
# =========================================================

def delete_image(
    key: str,
) -> dict:

    if not image_exists(
        key
    ):

        raise FileNotFoundError(
            f"존재하지 않는 이미지입니다: {key}"
        )


    try:

        s3_client.delete_object(
            Bucket=BUCKET_NAME,
            Key=key,
        )


        return {
            "deleted": True,
            "key": key,
        }


    except (
        ClientError,
        BotoCoreError,
    ) as e:

        raise RuntimeError(
            f"S3 이미지 삭제 실패: {e}"
        ) from e