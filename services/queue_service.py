import os
from redis import Redis
from rq import Queue

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")

_redis_conn: Redis | None = None
_queue: Queue | None = None


def get_redis() -> Redis:
    global _redis_conn
    if _redis_conn is None:
        _redis_conn = Redis.from_url(REDIS_URL)
    return _redis_conn


def get_queue() -> Queue:
    global _queue
    if _queue is None:
        _queue = Queue("adreel", connection=get_redis())
    return _queue


def enqueue_ticket_job(generation_id: str, project_id: str, prompt: str) -> str:
    """Enqueue a deal ticket generation job. Returns job id."""
    queue = get_queue()
    job = queue.enqueue(
        "jobs.generate_ticket.run",
        generation_id=generation_id,
        project_id=project_id,
        prompt=prompt,
        job_timeout=120,
    )
    return job.id


def enqueue_video_job(generation_id: str, project_id: str, voice_id: str,
                      avatar_id: str, captions_enabled: bool, script: str) -> str:
    """Enqueue a video generation job. Returns job id."""
    queue = get_queue()
    job = queue.enqueue(
        "jobs.generate_video.run",
        generation_id=generation_id,
        project_id=project_id,
        voice_id=voice_id,
        avatar_id=avatar_id,
        captions_enabled=captions_enabled,
        script=script,
        job_timeout=600,
    )
    return job.id
