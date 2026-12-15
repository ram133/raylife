import datetime
import json
import os
import re
from pathlib import Path

BASE_DIR = Path(".")
PRODUCTS_DIR = BASE_DIR / "products"
CATALOG_PATH = BASE_DIR / "catalog.json"
REPORT_PATH = BASE_DIR / "daily_report.json"
INDEX_PATH = BASE_DIR / "index.html"
MONETIZATION_PATH = BASE_DIR / "MONETIZATION.md"

CATEGORIES = [
    "PWA Tool",
    "Guam Resource",
    "AI Workflow",
    "Prompt Pack",
    "Automation Kit",
    "Digital Template",
    "Micro SaaS Starter",
    "Content System",
    "Agent Toolkit",
    "Local Business Asset",
]

TOPICS_BY_CATEGORY = {
    "PWA Tool": ["offline PWA web app", "single-file browser utility", "mobile-first tracker"],
    "Guam Resource": ["Guam business & community guide", "ChST time-zone & workflow helper", "local digital directory kit"],
    "AI Workflow": ["multi-step prompt chain", "free-tier model router template", "structured output checklist"],
    "Prompt Pack": ["copy-paste research prompts", "content batching prompt set", "audit & QA prompt kit"],
    "Automation Kit": ["GitHub Actions & script bundle", "Google Sheets & Apps Script helper", "scheduled digest workflow"],
    "Digital Template": ["clean Markdown & HTML starter", "client intake & brief sheet", "project tracker template"],
    "Micro SaaS Starter": ["static landing & pricing layout", "JSON-backed mini catalog", "lightweight state store"],
    "Content System": ["short-form video script grid", "cross-post caption matrix", "weekly publishing calendar"],
    "Agent Toolkit": ["role & guardrail spec", "task handoff schema", "tool-use verification checklist"],
    "Local Business Asset": ["digital service menu & FAQ", "follow-up & review message kit", "appointment & quote sheet"],
}

PAYPAL_EMAIL = "crh2509@icloud.com"
BACKUP_EMAIL = "3659745@gmail.com"
PHONE_DISPLAY = "+1-671-456-6963 (671-IKNOWME)"
SIGNAL_HANDLE = "Iknowme.08"

def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s or "digital-item"

def load_catalog() -> list[dict]:
    if not CATALOG_PATH.exists():
        return []
    try:
        data = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []

def render_product_html(item: dict) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{item["title"]} | ram133</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; margin: 0; background: #0d1117; color: #e6edf3; line-height: 1.55; }}
    main {{ max-width: 820px; margin: 0 auto; padding: 2rem 1.25rem; }}
    .badge {{ display: inline-block; background: #1f6feb33; color: #79c0ff; border: 1px solid #1f6feb; border-radius: 999px; padding: 0.2rem 0.7rem; font-size: 0.85rem; }}
    .box {{ background: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 1rem 1.25rem; margin: 1rem 0; }}
    a {{ color: #58a6ff; text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    footer {{ margin-top: 2.5rem; padding-top: 1rem; border-top: 1px solid #30363d; color: #8b949e; font-size: 0.9rem; }}
  </style>
</head>
<body>
  <main>
    <span class="badge">{item["category"]} · Digital Product Only</span>
    <h1>{item["title"]}</h1>
    <div class="box">
      <p>{item["summary"]}</p>
      <p><strong>Focus:</strong> {item["focus"]}</p>
      <p><strong>Delivery:</strong> Instant digital download/access after payment confirmation (no physical shipping).</p>
    </div>
    <div class="box">
      <h2>How to Pay &amp; Claim (PayPal &amp; Signal MobileCoin Only)</h2>
      <p><strong>PayPal:</strong> {PAYPAL_EMAIL}</p>
      <p><strong>Signal MobileCoin &amp; Phone:</strong> {PHONE_DISPLAY} · Signal: <code>{SIGNAL_HANDLE}</code></p>
      <p><strong>Backup Contact Email:</strong> {BACKUP_EMAIL}</p>
    </div>
    <p>
      <a href="../index.html">Back to Catalog</a> ·
      <a href="https://ram133.github.io/getpay/">GetPay</a> ·
      <a href="https://ram133.github.io/twikit/i.html">Tech Wikipedia</a> ·
      <a href="https://ram133.github.io/raygift/">RayGift</a>
    </p>
    <footer>
      Clifford Ray Hackett · {PAYPAL_EMAIL} · 671-IKNOWME
    </footer>
  </main>
</body>
</html>
"""

def render_index_html(catalog: list[dict]) -> str:
    cards = []
    for entry in reversed(catalog):
        cards.append(
            f'<article class="card"><h3><a href="products/{entry["slug"]}.html">{entry["title"]}</a></h3>'
            f'<p class="meta">{entry["category"]} · Added {entry["created_date"]}</p>'
            f'<p>{entry["summary"]}</p></article>'
        )
    cards_html = "\n    ".join(cards) if cards else "<p>No digital products generated yet.</p>"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Digital Factory Catalog | ram133</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; margin: 0; background: #0d1117; color: #e6edf3; line-height: 1.5; }}
    main {{ max-width: 900px; margin: 0 auto; padding: 2rem 1.25rem; }}
    h1 {{ color: #58a6ff; margin-top: 0; }}
    .card {{ background: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 1rem 1.25rem; margin: 0.9rem 0; }}
    .meta {{ color: #8b949e; font-size: 0.88rem; margin: 0.25rem 0 0.5rem; }}
    a {{ color: #58a6ff; text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    footer {{ margin-top: 2.5rem; padding-top: 1rem; border-top: 1px solid #30363d; color: #8b949e; font-size: 0.9rem; }}
  </style>
</head>
<body>
  <main>
    <h1>Digital Factory Catalog (Digital Only)</h1>
    <div class="card">
      <p><strong>Payment Methods:</strong> PayPal (<code>{PAYPAL_EMAIL}</code>) or Signal MobileCoin via <code>{PHONE_DISPLAY}</code> (Signal: <code>{SIGNAL_HANDLE}</code>). Backup email: <code>{BACKUP_EMAIL}</code>.</p>
      <p>
        Hubs:
        <a href="https://ram133.github.io/getpay/">GetPay</a> ·
        <a href="https://ram133.github.io/twikit/i.html">Tech Wikipedia</a> ·
        <a href="https://ram133.github.io/raygift/">RayGift</a>
      </p>
    </div>
    {cards_html}
    <footer>
      Clifford Ray Hackett · {PAYPAL_EMAIL} · 671-IKNOWME
    </footer>
  </main>
</body>
</html>
"""

def update_monetization_md() -> None:
    content = f"""# Monetization Policy

- **Digital Products Only:** All catalog listings are digital tools, templates, prompts, and guides (no physical products).
- **Zero-Cost Infrastructure:** Built and hosted on free-tier tools only.
- **Allowed Payment Methods:** **PayPal** (`{PAYPAL_EMAIL}`) and **Signal MobileCoin** via `{PHONE_DISPLAY}` (Signal username: `{SIGNAL_HANDLE}`). Backup contact email: `{BACKUP_EMAIL}`.
- **Reinvestment Rule:** Allocate 50% of net generated revenue back into free-tier automation, content distribution, and growth.

Clifford Ray Hackett · {PAYPAL_EMAIL} · 671-IKNOWME
"""
    MONETIZATION_PATH.write_text(content, encoding="utf-8")

def main() -> None:
    PRODUCTS_DIR.mkdir(parents=True, exist_ok=True)
    catalog = load_catalog()
    existing_slugs = {item.get("slug") for item in catalog}
    today = datetime.date.today().isoformat()

    created_item = None
    for idx in range(len(CATEGORIES)):
        cat = CATEGORIES[(len(catalog) + idx) % len(CATEGORIES)]
        topics = TOPICS_BY_CATEGORY[cat]
        focus = topics[len(catalog) % len(topics)]
        title = f"{cat}: {focus.title()} ({today})"
        slug = slugify(f"{cat}-{focus}-{today}")
        if slug not in existing_slugs:
            created_item = {
                "slug": slug,
                "title": title,
                "category": cat,
                "focus": focus,
                "summary": f"Ready-to-use digital {cat.lower()} focused on {focus} for fast solo execution.",
                "created_date": today,
                "payment_methods": ["PayPal", "Signal MobileCoin"],
                "paypal": PAYPAL_EMAIL,
                "phone": PHONE_DISPLAY,
                "signal": SIGNAL_HANDLE,
            }
            break

    if created_item:
        catalog.append(created_item)
        (PRODUCTS_DIR / f'{created_item["slug"]}.html').write_text(
            render_product_html(created_item), encoding="utf-8"
        )

    CATALOG_PATH.write_text(json.dumps(catalog, indent=2), encoding="utf-8")
    INDEX_PATH.write_text(render_index_html(catalog), encoding="utf-8")
    update_monetization_md()

    report = {
        "updated_date": today,
        "total_products": len(catalog),
        "latest_product": created_item or (catalog[-1] if catalog else None),
    }
    REPORT_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Catalog count: {len(catalog)} | Added: {created_item['slug'] if created_item else 'none (already generated today)'}")

if __name__ == "__main__":
    main()
