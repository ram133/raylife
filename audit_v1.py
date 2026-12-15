import os
import requests

USERNAME = "ram133"
TOKEN = os.getenv("GITHUB_TOKEN", "")
headers = {"Accept": "application/vnd.github+json"}
if TOKEN:
    headers["Authorization"] = f"Bearer {TOKEN}"

repos = []
page = 1
while True:
    r = requests.get(
        f"https://api.github.com/users/{USERNAME}/repos?per_page=100&page={page}",
        headers=headers,
        timeout=20,
    )
    if r.status_code != 200 or not r.json():
        break
    repos.extend(r.json())
    page += 1

for repo in repos:
    name = repo["name"]
    topics = repo.get("topics") or []
    contents_r = requests.get(
        f"https://api.github.com/repos/{USERNAME}/{name}/contents",
        headers=headers,
        timeout=20,
    )
    files = (
        {item["name"].lower() for item in contents_r.json() if isinstance(item, dict)}
        if contents_r.status_code == 200
        else set()
    )
    missing = []
    if "index.html" not in files:
        missing.append("index.html")
    if "readme.md" not in files:
        missing.append("README.md")
    if not topics:
        missing.append("topics")
    if missing:
        print(f"{name}: missing -> {', '.join(missing)}")
