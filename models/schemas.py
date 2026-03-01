from typing import Optional, List, Any
from pydantic import BaseModel, Field
from datetime import datetime


class GenerateRequest(BaseModel):
    prompt: str = Field(..., min_length=10, max_length=4000)
    language: str = Field(default="english")
    voice_id: str = Field(default="professional_male")
    avatar_id: str = Field(default="avatar_1_business")
    output_type: str = Field(default="both")  # both | ticket | video
    captions_enabled: bool = Field(default=True)


class GenerateResponse(BaseModel):
    project_id: str
    generation_ids: List[str]


class GenerationResponse(BaseModel):
    id: str
    project_id: str
    type: str
    status: str
    output_json: Optional[Any] = None
    output_video_url: Optional[str] = None
    output_srt_url: Optional[str] = None
    error_message: Optional[str] = None
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None


class ProjectSummary(BaseModel):
    id: str
    title: str
    created_at: datetime
    generations: List[GenerationResponse]


class LibraryResponse(BaseModel):
    projects: List[ProjectSummary]


class AvatarResponse(BaseModel):
    avatar_id: str
    name: str
    image_url: str


class AvatarGenerateResponse(BaseModel):
    avatar: AvatarResponse


class ErrorResponse(BaseModel):
    detail: str
