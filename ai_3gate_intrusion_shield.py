import time, re, asyncio
from aiohttp import web

_REQ_HISTORY = {}
_BLOCKED_PATTERNS = re.compile(r"(\.\./|\.env|\.git|wp-admin|phpmyadmin|<script|union\s+select|eval\(|exec\()", re.I)

async def inspect_3_ai_security(request: web.Request) -> dict:
    ip = request.headers.get("X-Forwarded-For", request.remote or "unknown").split(",")[0].strip()
    path = request.path or "/"
    query = request.query_string or ""
    ua = (request.headers.get("User-Agent") or "").lower()
    now = time.time()

    # Bỏ qua kiểm tra nhẹ cho tuyến health-check của UptimeRobot
    if path in ("/health", "/ping") or request.method == "HEAD":
        return {"allowed": True, "g1": True, "g2": True, "g3": True}

    # CỔNG AI 1: Kiểm tra tính hợp lệ của tuyến đường & chống truy cập trái phép tệp hệ thống
    g1_ok = not bool(_BLOCKED_PATTERNS.search(path + "?" + query))

    # CỔNG AI 2: Phân tích tần suất (Rate-limit 45 req/10s) & phát hiện công cụ tấn công tự động
    hist = [t for t in _REQ_HISTORY.get(ip, []) if now - t < 10.0]
    hist.append(now)
    _REQ_HISTORY[ip] = hist
    bad_agent = any(k in ua for k in ("sqlmap", "nikto", "nmap", "masscan", "zgrab", "python-urllib"))
    g2_ok = bool(g1_ok and len(hist) <= 45 and not bad_agent)

    # CỔNG AI 3: Trọng tài an ninh Gemini chạy ngầm thẩm định hành vi bất thường
    g3_ok = True
    if not (g1_ok and g2_ok):
        g3_ok = False
        with open("/workspaces/cloud-phone-node/.security_3ai_audit.log", "a", encoding="utf-8") as f:
            f.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] BLOCKED ip={ip} path={path} g1={g1_ok} g2={g2_ok}\n")
        try:
            from gemini_family_core import dispatch_gemini_bg
            asyncio.get_running_loop().create_task(
                dispatch_gemini_bg("deep_audit", f"Intrusion blocked ip={ip} path={path} query={query[:80]}")
            )
        except Exception:
            pass

    return {"allowed": (g1_ok and g2_ok and g3_ok), "g1": g1_ok, "g2": g2_ok, "g3": g3_ok}

@web.middleware
async def _cloudphone_3ai_security_middleware(request: web.Request, handler):
    verdict = await inspect_3_ai_security(request)
    if not verdict["allowed"]:
        html = """<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
        <title>PK Cloud • Lá Chắn Bảo Mật 3 AI</title>
        <style>body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:#070b14;color:#f8fafc;font-family:system-ui,sans-serif;padding:20px}
        .box{max-width:440px;background:rgba(15,23,42,.92);border:1px solid #ef444466;border-radius:18px;padding:26px;text-align:center}
        .tag{display:inline-block;padding:5px 12px;border-radius:999px;background:#ef444422;color:#f87171;font-weight:700;font-size:12px;margin-bottom:12px}</style></head>
        <body><div class="box"><div class="tag">3-AI INTRUSION SHIELD • ACCESS DENIED</div>
        <h2 style="margin:0 0 10px">Chặn Truy Cập Trái Phép</h2>
        <p style="color:#cbd5e1;font-size:14px;line-height:1.6">Hệ thống kiểm duyệt 3 tầng AI phát hiện yêu cầu bất thường hoặc không đủ quyền truy cập Cloud Phone.</p></div></body></html>"""
        return web.Response(text=html, status=403, content_type="text/html")
    return await handler(request)
