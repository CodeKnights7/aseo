from github import Github, GithubException
from app.config import settings
from app.logger import logger

class GitHubClient:
    def __init__(self):
        self.token = settings.GITHUB_TOKEN
        self.client = Github(self.token) if self.token else None

    def create_repo(self, name: str, description: str = ""):
        if not self.client:
            logger.warning("No GitHub token, skipping repo creation")
            return None
        try:
            repo = self.client.get_user().create_repo(
                name, description=description, private=False,
                auto_init=False, gitignore_template="Python"
            )
            return repo.html_url
        except GithubException as e:
            logger.error(f"GitHub error: {e}")
            return None

    def create_pr(self, repo_name: str, branch: str, files: dict, commit_msg: str):
        if not self.client:
            return None
        repo = self.client.get_user().get_repo(repo_name)
        base = repo.get_branch("main")
        repo.create_git_ref(f"refs/heads/{branch}", base.commit.sha)
        for path, content in files.items():
            repo.create_file(path, commit_msg, content, branch=branch)
        pr = repo.create_pull(
            title="ASEO-Pro generated code",
            body="Automated PR from ASEO-Pro",
            head=branch,
            base="main"
        )
        try:
            # request reviewers if available in org
            reviewers = []
            pr.create_review_request(reviewers=reviewers)
        except Exception:
            pass
        return pr.html_url

    def get_pr_status(self, repo_name: str, pr_number: int):
        if not self.client:
            return None
        repo = self.client.get_user().get_repo(repo_name)
        pr = repo.get_pull(pr_number)
        return {"state": pr.state, "merged": pr.is_merged()}
