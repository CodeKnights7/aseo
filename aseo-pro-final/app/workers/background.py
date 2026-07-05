from app.logger import logger

async def run_in_background(task, *args, **kwargs):
    logger.info("Background task started")
    return await task(*args, **kwargs)
