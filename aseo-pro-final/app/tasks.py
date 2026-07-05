from celery import Celery
from app.config import settings

broker = f"redis://{settings.DOCKER_HOST if settings.DOCKER_HOST else 'localhost'}:6379/0"
# The above is a fallback; Celery broker URL is configurable via REDIS_URL env if needed.
app = Celery('aseo_tasks', broker='redis://redis:6379/0')

@app.task(bind=True)
def run_ceo(self, project_id, description):
    # Import inside task to avoid circular imports at module import time
    from app.dependencies import get_ceo
    ceo = get_ceo()
    import asyncio
    loop = asyncio.get_event_loop()
    return loop.run_until_complete(ceo.run_project(project_id, description))
