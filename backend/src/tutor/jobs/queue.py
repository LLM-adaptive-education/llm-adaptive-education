"""İş kuyruğu. Faz 0 sürümü süreç içinde (asyncio) çalışır; arayüz aynı kalarak ileride
`arq` + Redis ile değiştirilebilir (bkz. docs/proje_a_sistem_tasarimi.md, Mimari kararlar 1).

Her işin durumu ve olayları `runs/<job_id>/job.json` dosyasına yazılır. Bir aboneye önce
geçmiş olaylar, sonra yeni olaylar iletilir; böylece sayfa yenilenince ilerleme kaybolmaz.
"""

import asyncio
import uuid
from collections.abc import AsyncIterator, Awaitable, Callable
from pathlib import Path
from typing import Any

from tutor.config import settings
from tutor.errors import UserFacingError

from .models import EventType, Job, JobEvent


class JobContext:
    """Çalışan işin olay yayınlamak için kullandığı nesne."""

    def __init__(self, queue: "InProcessJobQueue", job: Job) -> None:
        self._queue = queue
        self.job = job

    @property
    def run_dir(self) -> Path:
        return self._queue.run_dir(self.job.id)

    def emit(self, type: EventType, message: str = "", **data: Any) -> None:
        self._queue._emit(self.job, type, message, data)


JobFn = Callable[[JobContext], Awaitable[None]]


class InProcessJobQueue:
    def __init__(self, max_concurrent: int = 4) -> None:
        self._jobs: dict[str, Job] = {}
        self._subscribers: dict[str, list[asyncio.Queue[JobEvent]]] = {}
        self._tasks: set[asyncio.Task] = set()
        self._limit = asyncio.Semaphore(max_concurrent)

    def run_dir(self, job_id: str) -> Path:
        path = settings.runs_dir / job_id
        path.mkdir(parents=True, exist_ok=True)
        return path

    def submit(self, kind: str, fn: JobFn) -> Job:
        """İşi kuyruğa ekler. Çalışan bir event loop içinden çağrılmalıdır (async uç nokta)."""
        asyncio.get_running_loop()  # yoksa hemen hata ver; iş sessizce "sırada" kalmasın
        job = Job(id=f"{kind}_{uuid.uuid4().hex[:10]}", kind=kind)
        self._jobs[job.id] = job
        self._subscribers[job.id] = []
        self._emit(job, "status", "sırada", {"status": "queued"})
        task = asyncio.create_task(self._run(job, fn))
        self._tasks.add(task)
        task.add_done_callback(self._tasks.discard)
        return job

    def get(self, job_id: str) -> Job | None:
        return self._jobs.get(job_id)

    async def subscribe(self, job_id: str, after_seq: int = -1) -> AsyncIterator[JobEvent]:
        """Olayları sırayla verir; iş bitince (done/error) akış kapanır."""
        job = self._jobs[job_id]
        inbox: asyncio.Queue[JobEvent] = asyncio.Queue()
        self._subscribers[job_id].append(inbox)
        try:
            for event in list(job.events):
                if event.seq > after_seq:
                    yield event
                    after_seq = event.seq
            if job.status in ("done", "failed"):
                return
            while True:
                event = await inbox.get()
                if event.seq <= after_seq:
                    continue
                yield event
                after_seq = event.seq
                if event.type in ("done", "error"):
                    return
        finally:
            self._subscribers[job_id].remove(inbox)

    async def _run(self, job: Job, fn: JobFn) -> None:
        async with self._limit:
            job.status = "running"
            self._emit(job, "status", "çalışıyor", {"status": "running"})
            try:
                await fn(JobContext(self, job))
            except Exception as e:  # iş hatası olay olarak bildirilir, sunucu çökmez
                job.status = "failed"
                job.error = str(e) if isinstance(e, UserFacingError) else f"{type(e).__name__}: {e}"
                self._emit(job, "error", job.error)
                return
            job.status = "done"
            self._emit(job, "done", "tamamlandı")

    def _emit(
        self, job: Job, type: EventType, message: str, data: dict[str, Any] | None = None
    ) -> None:
        event = JobEvent(seq=len(job.events), type=type, message=message, data=data or {})
        job.events.append(event)
        (self.run_dir(job.id) / "job.json").write_text(
            job.model_dump_json(indent=2), encoding="utf-8"
        )
        for inbox in self._subscribers.get(job.id, []):
            inbox.put_nowait(event)
