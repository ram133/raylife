import json, os, urllib.request, urllib.parse

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
ADMIN_ID = os.getenv("TELEGRAM_ADMIN_ID", "").strip()
API = f"https://api.telegram.org/bot{TOKEN}"

def load_json(p, d):
    if not os.path.exists(p): return d
    with open(p, "r", encoding="utf-8") as f:
        try: return json.load(f)
        except Exception: return d

def save_json(p, d):
    with open(p, "w", encoding="utf-8") as f: json.dump(d, f, indent=2)

def tg(m, params=None):
    if not TOKEN: return {}
    req = urllib.request.Request(f"{API}/{m}", data=urllib.parse.urlencode(params or {}).encode())
    with urllib.request.urlopen(req, timeout=20) as r: return json.loads(r.read().decode())

def fmt_q(q, i, tot):
    opts = "\n".join(f"{chr(65+k)}. {o}" for k, o in enumerate(q["options"]))
    return f"RAYLIFE Trivia ({i+1}/{tot}) - {q.get('points',100)} pts\n\n{q['question']}\n\n{opts}\n\nReply A, B, C, or D (/score, /next)."

def main():
    if not TOKEN: return
    qs = load_json("questions.json", [])
    st = load_json("state.json", {"offset": 0, "users": {}})
    sc = load_json("scores.json", {})
    for u in tg("getUpdates", {"offset": st.get("offset", 0), "timeout": 1}).get("result", []):
        st["offset"] = u["update_id"] + 1
        msg = u.get("message")
        if not msg or "text" not in msg: continue
        cid, uid = str(msg["chat"]["id"]), str(msg["from"]["id"])
        name = msg["from"].get("first_name") or msg["from"].get("username") or uid
        txt = msg["text"].strip()
        us = st.setdefault("users", {}).setdefault(uid, {"q_idx": 0, "answered": []})
        sc.setdefault(uid, {"name": name, "points": 0})["name"] = name
        if txt.startswith("/add ") and uid == ADMIN_ID:
            p = [x.strip() for x in txt[5:].split("|")]
            if len(p) == 6 and p[5].upper() in ["A","B","C","D"]:
                qs.append({"id": len(qs)+1, "question": p[0], "options": p[1:5], "answer": ["A","B","C","D"].index(p[5].upper()), "points": 100})
                tg("sendMessage", {"chat_id": cid, "text": f"Added Q#{len(qs)}: {p[0]}"})
            else:
                tg("sendMessage", {"chat_id": cid, "text": "Format: /add Question? | A | B | C | D | A"})
        elif txt in ["/start", "/play", "/next"] and qs:
            i = us["q_idx"] % len(qs)
            tg("sendMessage", {"chat_id": cid, "text": fmt_q(qs[i], i, len(qs))})
        elif txt == "/score":
            top = sorted(sc.values(), key=lambda x: x["points"], reverse=True)[:10]
            tg("sendMessage", {"chat_id": cid, "text": "Leaderboard:\n" + ("\n".join(f"{k+1}. {r['name']}: {r['points']} pts" for k,r in enumerate(top)) or "No scores yet.")})
        elif txt.upper() in ["A","B","C","D"] and qs:
            i = us["q_idx"] % len(qs)
            q = qs[i]
            if ["A","B","C","D"].index(txt.upper()) == q["answer"]:
                if q["id"] not in us["answered"]:
                    sc[uid]["points"] += q.get("points", 100)
                    us["answered"].append(q["id"])
                rep = f"Correct! Total: {sc[uid]['points']} pts"
            else:
                rep = f"Wrong. Answer: {['A','B','C','D'][q['answer']]}. {q['options'][q['answer']]}"
            us["q_idx"] = (i + 1) % len(qs)
            tg("sendMessage", {"chat_id": cid, "text": rep + "\n\n" + fmt_q(qs[us["q_idx"]], us["q_idx"], len(qs))})
    save_json("questions.json", qs); save_json("state.json", st); save_json("scores.json", sc)

if __name__ == "__main__": main()
