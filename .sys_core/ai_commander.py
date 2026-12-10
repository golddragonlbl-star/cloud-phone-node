import ast, glob, os, re, shutil, socket, subprocess, time

def port_up(p):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.4)
        return s.connect_ex(("127.0.0.1", p)) == 0

def auto_heal_code():
    # 1. Tự kiểm tra cú pháp bot.py, nếu lỗi tự khôi phục từ bản sao lưu gần nhất trong backups/
    try:
        ast.parse(open("bot.py", encoding="utf-8").read())
    except Exception:
        baks = sorted(glob.glob("backups/*bot*.py") + glob.glob("*.bak"), key=os.path.getmtime, reverse=True)
        for bk in baks:
            try:
                ast.parse(open(bk, encoding="utf-8").read())
                shutil.copy2(bk, "bot.py")
                break
            except Exception:
                continue

    # 2. Đảm bảo giao diện gốc index.html luôn tồn tại và không rỗng
    if (not os.path.exists("index.html") or os.path.getsize("index.html") < 1000) and os.path.exists("pkcloud_ui.html"):
        shutil.copy2("pkcloud_ui.html", "index.html")

while True:
    try:
        auto_heal_code()

        # 3. Đánh thức toàn bộ đội hình AI chuyên trách chạy ngầm
        for ai_file in glob.glob(".sys_core/ai_*.py") + glob.glob("ai_*.py"):
            if os.path.basename(ai_file) == "ai_commander.py":
                continue
            if subprocess.run(["pgrep", "-f", ai_file], capture_output=True).returncode != 0:
                subprocess.Popen(f"nohup python3 {ai_file} >/dev/null 2>&1 &", shell=True)

        # 4. Ép mở cổng 8080 (Node Android) & cổng 10000 (Bot Discord + Web App)
        if not port_up(8080):
            subprocess.Popen("nohup uvicorn redroid_agent:app --host 0.0.0.0 --port 8080 >> agent.log 2>&1 &", shell=True)
        if not port_up(10000):
            subprocess.Popen("nohup python3 bot.py >> bot.log 2>&1 &", shell=True)

        # 5. Tự mở đường hầm Cloudflare HTTPS & cập nhật link vào bot.py
        if subprocess.run(["pgrep", "-f", "true # disabled_cf"], capture_output=True).returncode != 0:
            subprocess.Popen("nohup true # disabled_cf --url http://127.0.0.1:10000 > cf_tunnel.log 2>&1 &", shell=True)
        elif os.path.exists("cf_tunnel.log"):
            urls = re.findall(r"https://[a-zA-Z0-9.-]+\.trycloudflare\.com", open("cf_tunnel.log", encoding="utf-8", errors="ignore").read())
            if urls:
                live = urls[-1] + "/app"
                b = open("bot.py", encoding="utf-8").read()
                nb = re.sub(r"https?://[^\x27\"]*(?:duckdns\.org|app\.github\.dev|trycloudflare\.com)[^\x27\"]*", live, b)
                if nb != b:
                    open("bot.py", "w", encoding="utf-8").write(nb)
                    subprocess.Popen("pkill -f 'python3 bot.py'", shell=True)
    except Exception:
        pass
    time.sleep(3)
