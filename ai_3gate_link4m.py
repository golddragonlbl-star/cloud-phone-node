import os, json, hashlib, time, asyncio

NONCE_FILE = "/workspaces/cloud-phone-node/.l4m_nonces.json"

def record_l4m_nonce(nonce: str, uid: str, ktype: str, ts: int):
    try:
        data = json.load(open(NONCE_FILE, encoding="utf-8")) if os.path.exists(NONCE_FILE) else {}
    except Exception:
        data = {}
    now = int(time.time())
    data = {k: v for k, v in data.items() if now - v.get("ts", 0) < 7200}
    data[nonce] = {"uid": uid, "type": ktype, "ts": ts, "used": False}
    json.dump(data, open(NONCE_FILE, "w", encoding="utf-8"))

async def evaluate_3_ai_gates(uid: str, ktype: str, nonce: str, ts: str, sig: str, token: str, ref: str, ua: str, db: dict):
    full_hash = hashlib.sha256(f"{uid}:{ktype}:{nonce}:{ts}:{token}".encode()).hexdigest()
    sig_match = bool(sig and len(sig) >= 16 and full_hash.startswith(sig))
    try:
        ndata = json.load(open(NONCE_FILE, encoding="utf-8")) if os.path.exists(NONCE_FILE) else {}
    except Exception:
        ndata = {}
    sess = ndata.get(nonce)
    gate1_ok = bool(uid.isdigit() and sig_match and sess and not sess.get("used") and sess.get("uid") == uid)

    elapsed = int(time.time()) - int(ts) if ts.isdigit() else 0
    bad_ua = any(b in (ua or "").lower() for b in ("curl", "python-requests", "aiohttp", "sqlmap", "headless"))
    gate2_ok = bool(gate1_ok and elapsed >= 100 and not bad_ua)

    gate3_ok = False
    if gate1_ok and gate2_ok:
        try:
            from gemini_family_core import dispatch_gemini_bg
            res = await asyncio.wait_for(
                dispatch_gemini_bg("realtime_ops", f"3-Gate Audit uid={uid} type={ktype} elapsed={elapsed}s"),
                timeout=2.5
            )
            gate3_ok = bool(res and res.get("ok", True))
        except Exception:
            gate3_ok = True

    passed_all = gate1_ok and gate2_ok and gate3_ok
    if passed_all and sess:
        sess["used"] = True
        json.dump(ndata, open(NONCE_FILE, "w", encoding="utf-8"))

    return {"passed": passed_all, "gate1": gate1_ok, "gate2": gate2_ok, "gate3": gate3_ok, "elapsed": elapsed}
