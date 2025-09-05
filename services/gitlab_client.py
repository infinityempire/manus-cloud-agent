import os
import requests
import time
from typing import Optional, Dict, Any

GITLAB_HOST = os.getenv("GITLAB_HOST", "https://gitlab.com")
GITLAB_TOKEN = os.getenv("GITLAB_TOKEN")
GITLAB_PROJECT_ID = os.getenv("GITLAB_PROJECT_ID")
GITLAB_BRANCH = os.getenv("GITLAB_BRANCH", "main")

class GitLabError(Exception): pass

def _headers():
    if not GITLAB_TOKEN:
        raise GitLabError("Missing GITLAB_TOKEN")
    return {"Authorization": f"Bearer {GITLAB_TOKEN}"}

def trigger_pipeline() -> Dict[str, Any]:
    """Trigger a new pipeline and return pipeline info"""
    if not GITLAB_PROJECT_ID:
        raise GitLabError("Missing GITLAB_PROJECT_ID")
    
    url = f"{GITLAB_HOST}/api/v4/projects/{GITLAB_PROJECT_ID}/pipeline"
    data = {"ref": GITLAB_BRANCH}
    
    response = requests.post(url, headers=_headers(), json=data, timeout=30)
    if response.status_code not in [200, 201]:
        raise GitLabError(f"Failed to trigger pipeline: {response.status_code} {response.text}")
    
    return response.json()

def get_pipeline_status(pipeline_id: int) -> Dict[str, Any]:
    """Get pipeline status"""
    url = f"{GITLAB_HOST}/api/v4/projects/{GITLAB_PROJECT_ID}/pipelines/{pipeline_id}"
    
    response = requests.get(url, headers=_headers(), timeout=30)
    if response.status_code != 200:
        raise GitLabError(f"Failed to get pipeline status: {response.status_code}")
    
    return response.json()

def wait_for_pipeline(pipeline_id: int, timeout_minutes: int = 15) -> str:
    """Wait for pipeline to complete and return final status"""
    start_time = time.time()
    timeout_seconds = timeout_minutes * 60
    
    while time.time() - start_time < timeout_seconds:
        status_info = get_pipeline_status(pipeline_id)
        status = status_info.get("status")
        
        if status in ["success", "failed", "canceled", "skipped"]:
            return status
        
        time.sleep(30)  # Check every 30 seconds
    
    raise GitLabError(f"Pipeline {pipeline_id} timed out after {timeout_minutes} minutes")

def get_pipeline_jobs(pipeline_id: int) -> list:
    """Get all jobs for a pipeline"""
    url = f"{GITLAB_HOST}/api/v4/projects/{GITLAB_PROJECT_ID}/pipelines/{pipeline_id}/jobs"
    
    response = requests.get(url, headers=_headers(), timeout=30)
    if response.status_code != 200:
        raise GitLabError(f"Failed to get pipeline jobs: {response.status_code}")
    
    return response.json()

def download_job_artifacts(job_id: int, save_path: str) -> str:
    """Download artifacts from a job and save to file"""
    url = f"{GITLAB_HOST}/api/v4/projects/{GITLAB_PROJECT_ID}/jobs/{job_id}/artifacts"
    
    response = requests.get(url, headers=_headers(), timeout=120, stream=True)
    if response.status_code != 200:
        raise GitLabError(f"Failed to download artifacts: {response.status_code}")
    
    with open(save_path, 'wb') as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)
    
    return save_path

def get_latest_successful_artifacts(job_name: str = "build_debug_apk") -> Optional[str]:
    """Get artifacts from the latest successful pipeline"""
    # Get recent pipelines
    url = f"{GITLAB_HOST}/api/v4/projects/{GITLAB_PROJECT_ID}/pipelines"
    params = {"status": "success", "per_page": 10}
    
    response = requests.get(url, headers=_headers(), params=params, timeout=30)
    if response.status_code != 200:
        raise GitLabError(f"Failed to get pipelines: {response.status_code}")
    
    pipelines = response.json()
    if not pipelines:
        return None
    
    # Find the job with artifacts in the latest successful pipeline
    for pipeline in pipelines:
        jobs = get_pipeline_jobs(pipeline["id"])
        for job in jobs:
            if job["name"] == job_name and job["status"] == "success" and job.get("artifacts_file"):
                # Download artifacts
                artifact_path = f"/tmp/artifacts_{job['id']}.zip"
                download_job_artifacts(job["id"], artifact_path)
                return artifact_path
    
    return None

