import random
from fastapi import APIRouter
from models.schemas import AvatarGenerateResponse, AvatarResponse

router = APIRouter()

PRESET_AVATARS = [
    {"avatar_id": "avatar_1_business", "name": "Alex (Business)", "image_url": "/static/avatars/avatar1.png"},
    {"avatar_id": "avatar_2_casual", "name": "Jordan (Casual)", "image_url": "/static/avatars/avatar2.png"},
    {"avatar_id": "avatar_3_energetic", "name": "Sam (Energetic)", "image_url": "/static/avatars/avatar3.png"},
]


@router.post("/avatars/generate", response_model=AvatarGenerateResponse)
def generate_avatar() -> AvatarGenerateResponse:
    """For MVP: return a random preset avatar."""
    avatar_data = random.choice(PRESET_AVATARS)
    return AvatarGenerateResponse(
        avatar=AvatarResponse(
            avatar_id=avatar_data["avatar_id"],
            name=avatar_data["name"],
            image_url=avatar_data["image_url"],
        )
    )


@router.get("/avatars", response_model=list[AvatarResponse])
def list_avatars() -> list[AvatarResponse]:
    """Return all preset avatars."""
    return [AvatarResponse(**a) for a in PRESET_AVATARS]
