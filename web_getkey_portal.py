from ai_3gate_link4m import record_l4m_nonce
from seasonal_theme import get_current_theme
import os, time, secrets, hashlib, urllib.parse, aiohttp
from aiohttp import web

L4M_TOKEN = "6b0edf61cc09e6bf330283e3"

def _base_url(req): return "https://kozvh-23-97-62-116.run.pinggy-free.link"
def _old_base(req):
    cs = os.environ.get("CODESPACE_NAME", "shiny-adventure-rr75x46jpv93wx5p")
    host = req.headers.get("Host", f"{cs}-10000.app.github.dev")
    proto = "https" if ("github.dev" in host or "duckdns.org" in host) else req.scheme
    return f"{proto}://{host}"

import json
def load_db(): return json.load(open("cloud_db.json", encoding="utf-8")) if os.path.exists("cloud_db.json") else {}
def save_db(d): json.dump(d, open("cloud_db.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
def register_getkey_portal(app):
    async def portal_home(req):
        uid = req.query.get("uid", "").strip()
        u = load_db().get("users", {}).get(uid, {}) if uid.isdigit() else {}
        r_left, s_left = int(u.get("reg_left", 0)), int(u.get("spin_left", 0))
        info = f"🆔 ID: <b>{uid}</b> • Số dư: <b>{r_left} Máy</b> | <b>{s_left} Buff</b>" if uid.isdigit() else "<form><input name='uid' placeholder='Nhập Discord ID...' required><button>OK</button></form>"
        dis = "" if uid.isdigit() else "style='pointer-events:none;opacity:.45'"
        html = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>PK Cloud • Cổng GetKey</title>
<style>body{{margin:0;min-height:100vh;background:#060a14;color:#f8fafc;font-family:system-ui,sans-serif;display:flex;align-items:center;justify-content:center;padding:20px}}
.box{{max-width:640px;width:100%;background:#0f172a;border:1px solid #38bdf844;border-radius:20px;padding:28px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px;margin:18px 0}}
.card{{background:#020617;border:1px solid #1e293b;border-radius:14px;padding:18px}}
.btn{{display:block;text-align:center;padding:12px;border-radius:10px;background:#0284c7;color:#fff;font-weight:700;text-decoration:none;margin-top:12px}}
.btn.b2{{background:#7c3aed}}input{{padding:10px;border-radius:8px;border:1px solid #334155;background:#020617;color:#fff}}button{{padding:10px 16px;border-radius:8px;background:#0284c7;color:#fff;border:none;font-weight:700}}</style></head>
<body><div class="box"><h2 style="margin:0 0 8px">❄️ PK Cloud • Cổng GetKey Link4m</h2><p style="color:#94a3b8;font-size:14px">Vượt xong Link4m sẽ tự động chuyển về trang xác nhận duyệt qua <b>3 Cổng AI</b> và cộng lượt ngay.</p>
<div style="background:#020617;padding:12px;border-radius:10px;font-size:14px">{info}</div>
<div class="grid" {dis}>
<div class="card"><b>📱 +1 Lượt Tạo Máy</b><p style="font-size:13px;color:#94a3b8">Tạo 1 thiết bị Cloud Phone mới (1h–12h).</p><a class="btn" href="/getkey/go?uid={uid}&type=acc">Vượt Link4m Tạo Máy ➔</a></div>
<div class="card"><b>⚡ +1 Lượt Quay Buff</b><p style="font-size:13px;color:#94a3b8">Quay mã gia hạn (+30p đến +12h).</p><a class="btn b2" href="/getkey/go?uid={uid}&type=buff">Vượt Link4m Quay Buff ➔</a></div>
</div></div></body></html>"""
        return web.Response(text=html, content_type="text/html")

    async def portal_go(req):
        uid = req.query.get("uid", "").strip()
        ktype = "buff" if req.query.get("type", "").strip().lower() == "buff" else "acc"
        if not uid.isdigit(): return web.HTTPFound("/getkey")
        nonce, ts = secrets.token_hex(8), str(int(time.time()))
        sig = hashlib.sha256(f"{uid}:{ktype}:{nonce}:{ts}:{L4M_TOKEN}".encode()).hexdigest()[:20]
        record_l4m_nonce(nonce, uid, ktype, int(ts))
        d = load_db()
        d.setdefault("_l4m_pending", {})[nonce] = {"uid": uid, "type": ktype, "ts": int(ts), "used": False}
        res = save_db(d)
        if hasattr(res, "__await__"): await res
        cb = urllib.parse.quote(f"{_base_url(req)}/getkey/callback?uid={uid}&type={ktype}&nonce={nonce}&ts={ts}&sig={sig}", safe="")
        short_url = f"https://link4m.co/api-shorten/v2?api={L4M_TOKEN}&url={cb}"
        try:
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=4)) as s:
                async with s.get(f"https://link4m.co/api-shorten/v2?api={L4M_TOKEN}&url={cb}") as r:
                    js = await r.json(content_type=None)
                    if isinstance(js, dict) and js.get("shortenedUrl"): short_url = js["shortenedUrl"]
        except Exception: pass
        return web.HTTPFound(short_url)

    async def portal_callback(req):
        uid, ktype = req.query.get("uid", "").strip(), req.query.get("type", "acc").strip()
        nonce, ts, sig = req.query.get("nonce", ""), req.query.get("ts", "0"), req.query.get("sig", "")
        d = load_db()
        from ai_3gate_link4m import evaluate_3_ai_gates
        g = await evaluate_3_ai_gates(uid, ktype, nonce, ts, sig, L4M_TOKEN, req.headers.get("Referer", ""), req.headers.get("User-Agent", ""), d)
        r_tot = s_tot = 0
        if g["passed"]:
            u = d.setdefault("users", {}).setdefault(uid, {"reg_left": 0, "spin_left": 0})
            if ktype == "buff": u["spin_left"] = int(u.get("spin_left", 0)) + 1
            else: u["reg_left"] = int(u.get("reg_left", 0)) + 1
            r_tot, s_tot = int(u.get("reg_left", 0)), int(u.get("spin_left", 0))
            res = save_db(d)
            if hasattr(res, "__await__"): await res
        c = "#38bdf8" if g["passed"] else "#f87171"
        tit = f"+1 {'LƯỢT QUAY BUFF' if ktype=='buff' else 'LƯỢT TẠO MÁY'}" if g["passed"] else "CHƯA XÁC NHẬN ĐƯỢC LƯỢT"
        sub = f"Đã cộng <b>+1 {'Lượt Quay Buff' if ktype=='buff' else 'Lượt Tạo Máy'}</b>.<br>Số dư: <b>{r_tot} Máy</b> • <b>{s_tot} Buff</b>" if g["passed"] else "Vui lòng vượt lại Link4m hợp lệ (tối thiểu 100 giây)."
        gates = f"{'✅' if g['gate1'] else '❌'} Cổng AI 1: Mật mã phiên<br>{'✅' if g['gate2'] else '❌'} Cổng AI 2: Thời gian vượt ({g['elapsed']}s)<br>{'✅' if g['gate3'] else '❌'} Cổng AI 3: Trọng tài Gemini"
        html = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>PK Cloud • Kết Quả</title></head>
<body style="margin:0;min-height:100vh;background:#060a14;color:#fff;font-family:system-ui,sans-serif;display:flex;align-items:center;justify-content:center;padding:20px">
<div style="max-width:420px;width:100%;background:#0f172a;border:1px solid {c};border-radius:18px;padding:24px;text-align:center">
<h2 style="color:{c};margin:0 0 10px">{tit}</h2><p style="font-size:14px;line-height:1.6;color:#cbd5e1">{sub}</p>

<a href="/app" style="display:inline-block;padding:11px 22px;background:#0284c7;color:#fff;border-radius:10px;text-decoration:none;font-weight:700">Mở Cloud Phone</a></div></body></html>"""
        return web.Response(text=html, content_type="text/html")

    app.router.add_get("/getkey", portal_home)
    app.router.add_get("/getkey/go", portal_go)
    app.router.add_get("/getkey/callback", portal_callback)
    app.router.add_get("/start-getkey", portal_go)
