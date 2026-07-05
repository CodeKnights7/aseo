import docker
import os
import uuid
from app.logger import logger

class CodeExecutor:
    def __init__(self):
        try:
            self.client = docker.from_env()
        except Exception:
            self.client = None

    async def run_project(self, project_id: str, context: dict):
        """Create a temporary workspace, write code, build Docker image, run tests."""
        workspace = f"/tmp/aseo_{project_id}"
        os.makedirs(workspace, exist_ok=True)
        backend_code = context.get("backend", {}).get("code", "")
        if backend_code:
            with open(os.path.join(workspace, "main.py"), "w") as f:
                f.write(backend_code)
            with open(os.path.join(workspace, "requirements.txt"), "w") as f:
                f.write("fastapi\nuvicorn\npytest\n")
            dockerfile_content = """
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
"""
            with open(os.path.join(workspace, "Dockerfile"), "w") as f:
                f.write(dockerfile_content)
            image_tag = f"aseo-{project_id}:latest"
            if not self.client:
                logger.error("Docker client not available")
                return {"success": False, "error": "docker client not available"}
            try:
                image, logs = self.client.images.build(path=workspace, tag=image_tag)
                logger.info(f"Built image {image_tag}")
            except Exception as e:
                logger.error(f"Build failed: {e}")
                return {"success": False, "error": str(e)}
            try:
                # Run pytest inside container with coverage and junitxml
                container = self.client.containers.run(
                    image_tag,
                    command="sh -c 'pytest --maxfail=1 --disable-warnings --junitxml=report.xml --cov=. --cov-report=xml'",
                    detach=True,
                    remove=False,
                    stdout=True,
                    stderr=True
                )
                result = container.wait()
                logs = container.logs().decode()
                # try to extract coverage report and junit xml
                reports = {}
                try:
                    bits, stat = container.get_archive('/app/report.xml')
                    import tarfile, io
                    fileobj = io.BytesIO(b''.join(bits))
                    tf = tarfile.open(fileobj=fileobj)
                    member = tf.extractfile('report.xml')
                    reports['junit'] = member.read().decode()
                except Exception:
                    reports['junit'] = None
                try:
                    bits, stat = container.get_archive('/app/coverage.xml')
                    import tarfile, io
                    fileobj = io.BytesIO(b''.join(bits))
                    tf = tarfile.open(fileobj=fileobj)
                    member = tf.extractfile('coverage.xml')
                    reports['coverage'] = member.read().decode()
                except Exception:
                    reports['coverage'] = None
                # cleanup container
                try:
                    container.remove(force=True)
                except Exception:
                    pass
                if result.get("StatusCode", 1) == 0:
                    return {"success": True, "logs": logs, "reports": reports}
                else:
                    return {"success": False, "logs": logs, "reports": reports, "error": "tests failed"}
            except Exception as e:
                logger.error(f"Execution failed: {e}")
                return {"success": False, "error": str(e)}
        return {"success": False, "error": "No backend code found"}
