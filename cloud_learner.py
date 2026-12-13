import os, json, time, urllib.request, urllib.parse
from google import genai

os.makedirs("Knowledge", exist_ok=True)
os.makedirs("Skills", exist_ok=True)

cats = ["Category:Quantum_computing", "Category:NASA", "Category:Programming_languages", "Category:Computer_security"]
entries = []
for c in cats:
    q = urllib.parse.urlencode({"action": "query", "generator": "categorymembers", "gcmtitle": c, "gcmnamespace": "0", "gcmlimit": "50", "prop": "extracts", "exintro": "1", "explaintext": "1", "format": "json"})
    url = f"https://wikipedia.org?{q}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Jarvis24x7Cloud/1.0"})
        data = json.loads(urllib.request.urlopen(req, timeout=10).read().decode("utf-8"))
        for p in data.get("query", {}).get("pages", {}).values():
            if p.get("extract"):
                entries.append({"topic": p["title"], "summary": p["extract"][:500], "ts": time.strftime("%Y-%m-%d %H:%M")})
    except Exception:
        pass

with open("Knowledge/cloud_brain_feed.jsonl", "a", encoding="utf-8") as f:
    for e in entries:
        f.write(json.dumps(e, ensure_ascii=False) + "\n")

api_key = os.environ.get("GEMINI_API_KEY", "").strip()
if api_key:
    client = genai.Client(api_key=api_key)
    reg_file = "Skills/skills_registry.json"
    reg = json.load(open(reg_file, encoding="utf-8")) if os.path.exists(reg_file) else {}
    plan = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=f"Existing skills: {list(reg.keys())[-20:]}. Invent 1 new Python skill for Quantum, Space, Coding, or Cyber Defense. Reply ONLY as: skill_name|short description"
    ).text or ""
    if "|" in plan:
        rname, desc = plan.splitlines()[0].split("|", 1)
        sname = "".join(ch for ch in rname.strip().lower().replace(" ", "_") if ch.isalnum() or ch == "_")
        if sname and sname not in reg:
            code = (client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=f"Write clean Python module `{sname}` for: {desc.strip()}. Include `def run():` returning a string. Output ONLY raw Python code."
            ).text or "").replace("```python", "").replace("```", "").strip()
            if code:
                compile(code, sname, "exec")
                spath = f"Skills/{sname}.py"
                open(spath, "w", encoding="utf-8").write(code)
                reg[sname] = {"file": spath, "updated": time.strftime("%Y-%m-%d %H:%M:%S"), "origin": "github_cloud_24x7"}
                json.dump(reg, open(reg_file, "w", encoding="utf-8"), indent=2)
                print("CLOUD SKILL CREATED:", sname)

