import uuid
import asyncio
from fastapi import APIRouter, Depends, HTTPException, Request, BackgroundTasks
from sqlalchemy.orm import Session

from models.database import get_db, Project, Generation, GenerationType, GenerationStatus
from models.schemas import GenerateRequest, GenerateResponse
from services.rate_limiter import check_guest_limit, increment_guest_count
from services.deal_ticket import generate_deal_ticket_json

router = APIRouter()


def get_client_ip(request: Request) -> str:
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


async def run_ticket_generation(generation_id: str, prompt: str, language: str, db: Session):
    """Run deal ticket + video script generation in background."""
    gen = db.query(Generation).filter(Generation.id == generation_id).first()
    if not gen:
        return
    gen.status = GenerationStatus.RUNNING
    db.commit()
    try:
        result = await generate_deal_ticket_json(prompt, language)
        gen.output_json = result
        gen.status = GenerationStatus.DONE
    except Exception as e:
        gen.status = GenerationStatus.FAILED
        gen.error_message = str(e)
    db.commit()


@router.post("/generate", response_model=GenerateResponse)
async def generate(
    body: GenerateRequest,
    request: Request,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
) -> GenerateResponse:
    auth_header = request.headers.get("Authorization")
    user_id: str | None = None
    session_id: str | None = None

    if not auth_header:
        ip = get_client_ip(request)
        if not check_guest_limit(ip):
            raise HTTPException(
                status_code=429,
                detail="Guest limit reached (3/day). Sign up for unlimited access.",
            )
        increment_guest_count(ip)
        session_id = request.cookies.get("session_id") or str(uuid.uuid4())

    title = body.prompt[:80] + ("..." if len(body.prompt) > 80 else "")
    project = Project(
        user_id=user_id,
        session_id=session_id,
        title=title,
        prompt=body.prompt,
        language=body.language,
        voice_id=body.voice_id,
        avatar_id=body.avatar_id,
        captions_enabled=body.captions_enabled,
    )
    db.add(project)
    db.flush()

    generation_ids: list[str] = []

    if body.output_type in ("both", "ticket", "video"):
        gen = Generation(
            project_id=project.id,
            type=GenerationType.REEL_VIDEO,
            status=GenerationStatus.QUEUED,
        )
        db.add(gen)
        db.flush()
        generation_ids.append(gen.id)
        background_tasks.add_task(run_ticket_generation, gen.id, body.prompt, body.language, db)

    db.commit()
    return GenerateResponse(project_id=project.id, generation_ids=generation_ids)
