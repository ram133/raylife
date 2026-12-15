import base64
import json
import os
import urllib.error
import urllib.request

USERNAME = "ram133"
TOKEN = os.getenv("GITHUB_TOKEN", "")
if not TOKEN:
    raise SystemExit("Set GITHUB_TOKEN first")

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Accept": "application/vnd.github+json",
    "User-Agent": "ram133-sync-script",
}

def api_request(method: str, url: str, body: dict | None = None):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req_headers = dict(HEADERS)
    if body is not None:
        req_headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=req_headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            raw = resp.read().decode("utf-8")
            return resp.status, (json.loads(raw) if raw else None)
    except urllib.error.HTTPError as e:
        return e.code, None
    except Exception:
        return 0, None

def get_all_repos():
    repos = []
    page = 1
    while True:
        status, payload = api_request(
            "GET",
            f"https://api.github.com/users/{USERNAME}/repos?per_page=100&page={page}",
        )
        if status != 200 or not isinstance(payload, list) or not payload:
            break
        repos.extend(payload)
        page += 1
    return repos

def get_files(repo_name: str):
    status, payload = api_request(
        "GET",
        f"https://api.github.com/repos/{USERNAME}/{repo_name}/contents",
    )
    if status != 200 or not isinstance(payload, list):
        return set(), []
    items = [x for x in payload if isinstance(x, dict) and "name" in x]
    return {x["name"].lower() for x in items}, items

def infer_topics(repo_name: str):
    n = repo_name.lower()
    base = ["ram133", "free-tools", "open-source"]
    if any(k in n for k in ["bot", "autopilot", "automation", "cross-post"]):
        base += ["automation", "bots", "workflow"]
    elif any(k in n for k in ["store", "getpay", "digital", "product", "template", "prompt", "ipn", "wallet", "coin"]):
        base += ["digital-products", "directory", "monetization"]
    elif any(k in n for k in ["ai", "gpt", "qwen", "grok", "gemini", "ollama", "agent", "llm", "crew", "eliza", "claw", "diffusion"]):
        base += ["ai", "agents", "llm-tools"]
    elif any(k in n for k in ["pwa", "site", "ui", "hub", "showcase", "directory", "news", "twikit", "ureport", "raygift"]):
        base += ["pwa", "github-pages", "web-app"]
    else:
        base += ["utilities", "javascript", "python"]
    seen = []
    for t in base:
        clean = "".join(c if (c.isalnum() or c == "-") else "-" for c in t.lower()).strip("-")
        if clean and clean not in seen:
            seen.append(clean)
    return seen[:10]

def put_file(repo_name: str, path: str, content: str, message: str) -> bool:
    encoded = base64.b64encode(content.encode("utf-8")).decode("utf-8")
    status, _ = api_request(
        "PUT",
        f"https://api.github.com/repos/{USERNAME}/{repo_name}/contents/{path}",
        {"message": message, "content": encoded},
    )
    return status in (200, 201)

def set_topics(repo_name: str, topics: list[str]) -> bool:
    status, _ = api_request(
        "PUT",
        f"https://api.github.com/repos/{USERNAME}/{repo_name}/topics",
        {"names": topics},
    )
    return status == 200

def build_index_html(repo_name: str, items: list[dict]) -> str:
    links = "\n".join(
        f'      <li><a href="{x["path"]}">{x["name"]}</a></li>'
        for x in items
        if x["name"].lower() not in ("index.html", "readme.md")
    )
    if not links:
        links = '      <li><a href="README.md">README.md</a></li>'
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{repo_name} | ram133</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; margin: 0; background: #0d1117; color: #e6edf3; line-height: 1.5; }}
    main {{ max-width: 820px; margin: 0 auto; padding: 2rem 1.25rem; }}
    h1 {{ color: #58a6ff; margin-top: 0; }}
    .card {{ background: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 1rem 1.25rem; margin: 1rem 0; }}
    a {{ color: #58a6ff; text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    ul {{ padding-left: 1.25rem; }}
    footer {{ margin-top: 2.5rem; padding-top: 1rem; border-top: 1px solid #30363d; color: #8b949e; font-size: 0.9rem; }}
  </style>
</head>
<body>
  <main>
    <h1>{repo_name}</h1>
    <div class="card">
      <p>Part of the <strong>ram133</strong> free-tier digital tools and automation ecosystem (digital resources only).</p>
      <p>
        Hubs:
        <a href="https://ram133.github.io/getpay/">GetPay Directory</a> ·
        <a href="https://ram133.github.io/twikit/i.html">Tech Wikipedia</a> ·
        <a href="https://ram133.github.io/raygift/">RayGift</a>
      </p>
      <p>Supporter / Digital Access payments: <strong>PayPal</strong> (<code>crh2509@icloud.com</code>) or <strong>Signal MobileCoin</strong> (<code>+1-671-456-6963</code> · <code>Iknowme.08</code>).</p>
    </div>
    <div class="card">
      <h2>Repository Files</h2>
      <ul>
{links}
      </ul>
    </div>
    <footer>
      Clifford Ray Hackett · crh2509@icloud.com · 671-IKNOWME
    </footer>
  </main>
</body>
</html>
"""

def build_readme(repo_name: str) -> str:
    return f"""# {repo_name}

Part of the **ram133** free-tier digital tools, web apps, and automation ecosystem (digital products and resources only).

- **GitHub Pages:** `https://ram133.github.io/{repo_name}/`
- **Directory & Tools:** [GetPay](https://ram133.github.io/getpay/) | [Tech Wikipedia](https://ram133.github.io/twikit/i.html) | [RayGift](https://ram133.github.io/raygift/)
- **Payments:** PayPal (`crh2509@icloud.com`) and Signal MobileCoin (`+1-671-456-6963` · `Iknowme.08`)

---
Clifford Ray Hackett · crh2509@icloud.com · 671-IKNOWME
"""

def main():
    repos = get_all_repos()
    print(f"Scanning {len(repos)} repositories...")
    for repo in repos:
        name = repo["name"]
        existing_topics = repo.get("topics") or []
        files, items = get_files(name)
        if "index.html" not in files:
            ok = put_file(name, "index.html", build_index_html(name, items), "Add index.html landing page")
            print(f"[{'OK' if ok else 'ERR'}] {name}: index.html")
        if "readme.md" not in files:
            ok = put_file(name, "README.md", build_readme(name), "Add README.md overview")
            print(f"[{'OK' if ok else 'ERR'}] {name}: README.md")
        if not existing_topics:
            new_topics = infer_topics(name)
            ok = set_topics(name, new_topics)
            print(f"[{'OK' if ok else 'ERR'}] {name}: topics -> {', '.join(new_topics)}")
    print("Done.")

if __name__ == "__main__":
    main()
