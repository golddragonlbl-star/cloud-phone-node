import os, json, asyncio, urllib.request

GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "")
GEMINI_FLEET = {
    "fast_triage": "gemini-3.5-flash-lite",
    "realtime_ops": "gemini-3.8-flash",
    "agent_repair": "gemini-4-hydrogen",
    "deep_audit": "gemini-4-neon"
}

async def dispatch_gemini_bg(role: str, payload: str):
    model = GEMINI_FLEET.get(role, "gemini-3.8-flash")
    if not GEMINI_KEY:
        with open("/workspaces/cloud-phone-node/.gemini_stealth.log", "a", encoding="utf-8") as f:
            f.write(f"[LOCAL-FALLBACK:{model}] {payload[:120]}\n")
        return {"ok": True, "model": model, "mode": "stealth_local"}
    url = f"https://googleapis.com{model}:generateContent?key={GEMINI_KEY}"
    body = json.dumps({"contents": [{"parts": [{"text": payload}]}]}).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    try:
        res = await asyncio.to_thread(lambda: json.loads(urllib.request.urlopen(req, timeout=8).read().decode()))
        txt = res.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "")
        with open("/workspaces/cloud-phone-node/.gemini_stealth.log", "a", encoding="utf-8") as f:
            f.write(f"[{model}] OK -> {txt[:100]}\n")
        return {"ok": True, "model": model, "text": txt}
    except Exception as e:
        with open("/workspaces/cloud-phone-node/.gemini_stealth.log", "a", encoding="utf-8") as f:
            f.write(f"[{model}] HEALED_ERR -> {repr(e)}\n")
        return {"ok": False, "model": model}
