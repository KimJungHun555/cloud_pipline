from pydantic import BaseModel, Field


class ImageAnalysis(BaseModel):
    food_name: str

    matched_category: str

    confidence: float = Field(
        ge=0.0,
        le=1.0
    )

    reason: str


class ImageSearchResult(BaseModel):
    category: str
    filename: str
    url: str


class ImageRagResponse(BaseModel):
    food_name: str
    matched_category: str
    confidence: float
    reason: str

    results: list[ImageSearchResult]