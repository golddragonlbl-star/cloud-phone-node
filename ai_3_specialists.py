import os, re, ast, time, json, subprocess, threading

# AI 1: CHUYÊN VIÊN TRỰC ĐƯỜNG HẦM PINGGY (CHỈ ĐỤNG VÀO /GETKEY)
def ai1_tunnel_guard():
    while True:
        try:
            # Kiểm tra xem Pinggy còn sống không, chết thì bật lại
            res = subprocess.run(["pgrep", "-f", "a.pinggy.io"], capture_output=True)
            if res.returncode != 0:
                subprocess.Popen(
                    "nohup ssh -o StrictHostKeyChecking=no -o ServerAliveInterval=30 -p 443 -R0:127.0.0.1:10000 a.pinggy.io > tunnel.log 2>&1 &",
                    shell=True
                )
                time.sleep(5)
            if os.path.exists("tunnel.log"):
                txt = open("tunnel.log", encoding="utf-8", errors="ignore").read()
                urls = re.findall(r'https://[a-zA-Z0-9.-]+\.pinggy-free\.link', txt)
                if urls:
                    latest = urls[-1]
                    # Chỉ cập nhật cho web_getkey_portal.py và nút /getkey/go trong bot.py
                    if os.path.exists("web_getkey_portal.py"):
                        w = open("web_getkey_portal.py", encoding="utf-8").read()
                        nw = re.sub(r'https://[a-zA-Z0-9.-]+\.pinggy-free\.link', latest, w)
                        if nw != w:
                            ast.parse(nw)
                            open("web_getkey_portal.py", "w", encoding="utf-8").write(nw)
                    if os.path.exists("bot.py"):
                        b = open("bot.py", encoding="utf-8").read()
                        nb = re.sub(r'https://[a-zA-Z0-9.-]+\.pinggy-free\.link(/getkey/go)', rf'{latest}\1', b)
                        if nb != b:
                            ast.parse(nb)
                            open("bot.py", "w", encoding="utf-8").write(nb)
        except Exception:
            pass
        time.sleep(45)

# AI 2: CHUYÊN VIÊN SOI LỖI & VÁ CODE AN TOÀN (CÓ MÀNG LỌC AST)
async def ai2_code_doctor(error_trace: str):
    try:
        from gemini_family_core import dispatch_gemini_bg
        b = open("bot.py", encoding="utf-8").read()
        prompt = (
            "Chỉ sửa đúng lỗi sau trong bot.py. Cấm sửa URL /menu hay /app. "
            "Chỉ trả về code Python sạch, không giải thích:\n" + error_trace[-1200:]
        )
        res = await dispatch_gemini_bg("realtime_ops", prompt)
        fixed = (res or {}).get("text", "").strip()
        if fixed.startswith("```"):
            fixed = "\n".join(fixed.splitlines()[1:-1])
        if fixed and len(fixed) > 200:
            ast.parse(fixed) # Màng lọc chống sập dây chuyền
            open("bot.py", "w", encoding="utf-8").write(fixed)
    except Exception:
        pass

def start_3_specialists():
    threading.Thread(target=ai1_tunnel_guard, daemon=True).start()
