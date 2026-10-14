"""İş uç noktaları: durum sorgulama ve SSE ile ilerleme akışı."""

import asyncio

from fastapi import APIRouter, Header, HTTPException, Request
from fastapi.responses import StreamingResponse

from tutor.jobs import InProcessJobQueue, Job, JobContext

router = APIRouter(prefix="/jobs", tags=["jobs"])


def get_queue(request: Request) -> InProcessJobQueue:
    return request.app.state.queue


@router.get("/{job_id}", response_model=Job)
def get_job(job_id: str, request: Request) -> Job:
    job = get_queue(request).get(job_id)
    if job is None:
        raise HTTPException(404, "iş bulunamadı")
    return job


@router.get("/{job_id}/events")
async def job_events(
    job_id: str, request: Request, last_event_id: int | None = Header(default=None)
) -> StreamingResponse:
    """SSE akışı. Tarayıcı yeniden bağlanınca `Last-Event-ID` ile kaldığı yerden devam eder."""
    queue = get_queue(request)
    if queue.get(job_id) is None:
        raise HTTPException(404, "iş bulunamadı")

    async def stream():
        after = last_event_id if last_event_id is not None else -1
        async for event in queue.subscribe(job_id, after_seq=after):
            yield f"id: {event.seq}\nevent: {event.type}\ndata: {event.model_dump_json()}\n\n"

    return StreamingResponse(stream(), media_type="text/event-stream")


@router.post("/demo", response_model=Job, status_code=202)
async def start_demo_job(request: Request, steps: int = 3, delay_ms: int = 300) -> Job:
    """Altyapıyı denemek için sahte iş: ilerleme ve "segment hazır" olayları yayınlar.

    Gerçek pipeline işleri (konu hazırlığı, ders üretimi) Faz 1-2'de eklenecek."""

    async def run(ctx: JobContext) -> None:
        for i in range(steps):
            await asyncio.sleep(delay_ms / 1000)
            ctx.emit("progress", f"adım {i + 1}/{steps}", step=i + 1, total=steps)
        ctx.emit("segment_ready", "segment hazır", segment_index=0)

    return get_queue(request).submit("demo", run)
