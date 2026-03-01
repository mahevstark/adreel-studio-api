import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from models.database import get_db, Generation
from models.schemas import GenerationResponse

router = APIRouter()


@router.get("/generations/{generation_id}", response_model=GenerationResponse)
def get_generation(
    generation_id: str,
    db: Session = Depends(get_db),
) -> GenerationResponse:
    gen = db.query(Generation).filter(Generation.id == generation_id).first()
    if not gen:
        raise HTTPException(status_code=404, detail="Generation not found")

    output_json = None
    if gen.output_json:
        try:
            output_json = json.loads(gen.output_json)
        except (json.JSONDecodeError, TypeError):
            output_json = None

    return GenerationResponse(
        id=gen.id,
        project_id=gen.project_id,
        type=gen.type.value,
        status=gen.status.value,
        output_json=output_json,
        output_video_url=gen.output_video_url,
        output_srt_url=gen.output_srt_url,
        error_message=gen.error_message,
        started_at=gen.started_at,
        finished_at=gen.finished_at,
    )
