import os
import requests
from datetime import datetime
from typing import Dict, Any

GITHUB_OWNER = os.getenv("GITHUB_OWNER")
GITHUB_REPO = os.getenv("GITHUB_REPO")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

class GitHubError(Exception): pass

def _headers():
    if not GITHUB_TOKEN:
        raise GitHubError("Missing GITHUB_TOKEN")
    return {
        "Authorization": f"token {GITHUB_TOKEN}",
        "Accept": "application/vnd.github.v3+json"
    }

def create_release(tag_name: str, name: str, body: str = "") -> Dict[str, Any]:
    """Create a new GitHub release"""
    if not GITHUB_OWNER or not GITHUB_REPO:
        raise GitHubError("Missing GITHUB_OWNER or GITHUB_REPO")
    
    url = f"https://api.github.com/repos/{GITHUB_OWNER}/{GITHUB_REPO}/releases"
    data = {
        "tag_name": tag_name,
        "name": name,
        "body": body,
        "draft": False,
        "prerelease": False
    }
    
    response = requests.post(url, headers=_headers(), json=data, timeout=30)
    if response.status_code not in [200, 201]:
        raise GitHubError(f"Failed to create release: {response.status_code} {response.text}")
    
    return response.json()

def upload_release_asset(release_id: int, file_path: str, asset_name: str) -> Dict[str, Any]:
    """Upload a file as a release asset"""
    upload_url = f"https://uploads.github.com/repos/{GITHUB_OWNER}/{GITHUB_REPO}/releases/{release_id}/assets"
    
    headers = _headers()
    headers["Content-Type"] = "application/octet-stream"
    
    params = {"name": asset_name}
    
    with open(file_path, 'rb') as f:
        response = requests.post(upload_url, headers=headers, params=params, data=f, timeout=120)
    
    if response.status_code not in [200, 201]:
        raise GitHubError(f"Failed to upload asset: {response.status_code} {response.text}")
    
    return response.json()

def get_latest_release() -> Dict[str, Any]:
    """Get the latest release"""
    url = f"https://api.github.com/repos/{GITHUB_OWNER}/{GITHUB_REPO}/releases/latest"
    
    response = requests.get(url, headers=_headers(), timeout=30)
    if response.status_code == 404:
        return {}  # No releases yet
    elif response.status_code != 200:
        raise GitHubError(f"Failed to get latest release: {response.status_code}")
    
    return response.json()

def create_release_with_asset(file_path: str, asset_name: str) -> str:
    """Create a new release and upload an asset, return download URL"""
    # Generate tag name based on current UTC time
    now = datetime.utcnow()
    tag_name = f"v{now.strftime('%Y.%m.%d-%H%M%S')}"
    release_name = f"Manus AI Android {tag_name}"
    
    # Create release
    release = create_release(tag_name, release_name, "Automated build from Manus Cloud Agent")
    
    # Upload asset
    asset = upload_release_asset(release["id"], file_path, asset_name)
    
    return asset["browser_download_url"]

