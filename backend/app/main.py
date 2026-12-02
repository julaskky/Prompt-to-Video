
import asyncio
import uuid
from datetime import datetime, timezone
from pathlib import Path

from fastapi import BackgroundTasks, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.video_engine import VIDEOS_DIR, generate_video


VIDEOS_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(
    title="Prompt to Video API",
    description="Professional prompt-to-video production platform",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5174",
        "http://localhost:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount(
    "/videos",
    StaticFiles(directory=str(VIDEOS_DIR)),
    name="videos",
)

jobs = {}


class GenerateRequest(BaseModel):
    prompt: str = Field(min_length=10, max_length=2000)
    duration: int = Field(default=30, ge=15, le=90)
    aspect_ratio: str = Field(default="16:9")
    style: str = Field(default="Cinematic")

    # New professional production settings.
    visual_mode: str = Field(default="Cinematic Documentary")
    quality: str = Field(default="720p")
    captions: bool = Field(default=True)
    background_music: bool = Field(default=False)
    music_volume: int = Field(default=15, ge=0, le=50)


async def update_job(job_id, progress, message):
    if job_id not in jobs:
        return

    jobs[job_id]["progress"] = progress
    jobs[job_id]["message"] = message
    jobs[job_id]["updated_at"] = datetime.now(timezone.utc).isoformat()


async def run_generation(job_id, request):
    try:
        jobs[job_id]["status"] = "processing"
        jobs[job_id]["started_at"] = datetime.now(timezone.utc).isoformat()

        result = await generate_video(
            job_id,
            request,
            lambda progress, message: update_job(
                job_id,
                progress,
                message,
            ),
        )

        jobs[job_id].update({
            "status": "completed",
            "progress": 100,
            "message": "Your video is ready.",
            "result": result,
            "completed_at": datetime.now(timezone.utc).isoformat(),
        })

    except Exception as exc:
        print(f"Video generation failed for {job_id}: {exc}")

        jobs[job_id].update({
            "status": "failed",
            "message": "Video generation failed.",
            "error": str(exc),
            "completed_at": datetime.now(timezone.utc).isoformat(),
        })


@app.get("/")
async def root():
    return {
        "application": "Prompt to Video",
        "version": "2.0.0",
        "status": "running",
        "production_modes": [
            "Animated Educational",
            "Cinematic Documentary",
        ],
        "supported_qualities": ["720p", "1080p"],
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "application": "Prompt to Video",
        "ollama_model": "llama3.1:8b",
        "video_engine": "FFmpeg",
    }


@app.post("/api/generate")
async def create_video(
    request: GenerateRequest,
    background_tasks: BackgroundTasks,
):
    if request.aspect_ratio not in ["16:9", "9:16"]:
        raise HTTPException(
            status_code=400,
            detail="Aspect ratio must be 16:9 or 9:16.",
        )

    if request.visual_mode not in [
        "Animated Educational",
        "Cinematic Documentary",
    ]:
        raise HTTPException(
            status_code=400,
            detail="Unsupported visual production mode.",
        )

    if request.quality not in ["720p", "1080p"]:
        raise HTTPException(
            status_code=400,
            detail="Quality must be 720p or 1080p.",
        )

    job_id = str(uuid.uuid4())

    now = datetime.now(timezone.utc).isoformat()

    jobs[job_id] = {
        "job_id": job_id,
        "status": "queued",
        "progress": 0,
        "message": "Your video is waiting to be produced.",
        "prompt": request.prompt,
        "duration": request.duration,
        "aspect_ratio": request.aspect_ratio,
        "style": request.style,
        "visual_mode": request.visual_mode,
        "quality": request.quality,
        "captions": request.captions,
        "background_music": request.background_music,
        "music_volume": request.music_volume,
        "created_at": now,
        "updated_at": now,
        "result": None,
        "error": None,
    }

    background_tasks.add_task(
        run_generation,
        job_id,
        request,
    )

    return {
        "job_id": job_id,
        "status": "queued",
        "message": "Video production has been queued.",
    }


@app.get("/api/jobs/{job_id}")
async def get_job(job_id: str):
    job = jobs.get(job_id)

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Video generation job not found.",
        )

    return job


@app.get("/api/videos")
async def get_videos():
    videos = []

    for video_path in sorted(
        VIDEOS_DIR.glob("*.mp4"),
        key=lambda item: item.stat().st_mtime,
        reverse=True,
    ):
        videos.append({
            "filename": video_path.name,
            "video_url": f"/videos/{video_path.name}",
            "size": video_path.stat().st_size,
            "created_at": datetime.fromtimestamp(
                video_path.stat().st_mtime,
                tz=timezone.utc,
            ).isoformat(),
        })

    return {"videos": videos}


@app.get("/api/jobs")
async def get_jobs():
    return {
        "jobs": sorted(
            jobs.values(),
            key=lambda job: job["created_at"],
            reverse=True,
        )
    }
