import os
import json
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from jose import jwt, JWTError

from models.database import get_db, Project, Generation
from models.schemas import LibraryResponse, ProjectSummary, GenerationResponse

router = APIRouter()

SUPABASE_JWT_SECRET = os.getenv("SUPABASE_JWT_SECRET", "")


def get_user_id_from_token(request: Request) -> str:
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid token")
    token = auth[7:]
    try:
        payload = jwt.decode(token, SUPABASE_JWT_SECRET, algorithms=["HS256"],
                             options={"verify_aud": False})
        user_id: str = payload.get("sub", "")
        if not user_id:
            raise HTTPException(status_code=401, detail="Invalid token payload")
        return user_id
    except JWTError as e:
        raise HTTPException(status_code=401, detail=f"Token error: {e}")


@router.get("/library", response_model=LibraryResponse)
def get_library(
    request: Request,
    db: Session = Depends(get_db),
) -> LibraryResponse:
    user_id = get_user_id_from_token(request)
    projects = db.query(Project).filter(Project.user_id == user_id).order_by(Project.created_at.desc()).all()

    result: list[ProjectSummary] = []
    for p in projects:
        gens = []
        for g in p.generations:
            out_json = None
            if g.output_json:
                try:
                    out_json = json.loads(g.output_json)
                except Exception:
                    pass
            gens.append(GenerationResponse(
                id=g.id, project_id=g.project_id, type=g.type.value,
                status=g.status.value, output_json=out_json,
                output_video_url=g.output_video_url, output_srt_url=g.output_srt_url,
                error_message=g.error_message, started_at=g.started_at, finished_at=g.finished_at,
            ))
        result.append(ProjectSummary(id=p.id, title=p.title, created_at=p.created_at, generations=gens))

    return LibraryResponse(projects=result)
