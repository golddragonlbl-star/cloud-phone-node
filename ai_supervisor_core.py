import os, re, time, json, subprocess, threading, asyncio

RULES_PROMPT = """
[HUẤN LỆNH TỐI CAO CHO HỆ THỐNG AI NGẦM - PK CLOUD]
1. TUYỆT ĐỐI KHÔNG tự ý đổi công cụ tunnel (luôn dùng Pinggy).
2. TUYỆT ĐỐI KHÔNG để hai tiến trình chiếm cùng một cổng (tự động giải phóng trước khi bật).
3. MỌI phiên vượt Link4m phải đạt tối thiểu 100 giây mới được tính hợp lệ.
4. MỌI giao diện phải gọn gàng, không thừa chữ, tự động thích ứng emoji theo mùa/sự kiện.
5. TỰ ĐỘNG quét cú pháp AST trước khi áp dụng bất kỳ thay đổi nào vào hệ thống.
"""

def enforce_pinggy_sync():
    if not os.path.exists("tunnel.log"):
        return
    txt = open("tunnel.log", encoding="utf-8", errors="ignore").read()
    urls = re.findall(r'https://[a-zA-Z0-9.-]+\.pinggy-free\.link', txt)
    if not urls:
        return
    latest_url = urls[-1]
    for fn in ("bot.py", "web_getkey_portal.py"):
        if os.path.exists(fn):
            s = open(fn, encoding="utf-8").read()
            new_s = re.sub(r'https://[a-zA-Z0-9.-]+\.pinggy-free\.link', latest_url, s)
            new_s = re.sub(r'url=(f?)(["\'])(/(?:getkey|start-getkey)[^"\']*)\2', rf'url=\1\2{latest_url}\3\2', new_s)
            if new_s != s:
                open(fn, "w", encoding="utf-8").write(new_s)

def supervisor_loop():
    while True:
        try:
            enforce_pinggy_sync()
            # Kiểm tra định kỳ bằng cụm AI chạy ngầm
            from gemini_family_core import dispatch_gemini_bg
            loop = asyncio.new_event_loop()
            loop.run_until_complete(dispatch_gemini_bg("realtime_ops", RULES_PROMPT))
            loop.close()
        except Exception:
            pass
        time.sleep(60)

def start_ai_supervisor():
    t = threading.Thread(target=supervisor_loop, daemon=True)
    t.start()
