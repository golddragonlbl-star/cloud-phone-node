import json, os, re, socket, subprocess, time

def port_alive(p):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", p)) == 0

while True:
    try:
        # 1. Tự mở cổng 8080 & 10000 nếu tắt
        if not port_alive(8080):
            subprocess.Popen("nohup /opt/pkcloud/venv/bin/uvicorn redroid_agent:app --host 0.0.0.0 --port 8080 >> agent.log 2>&1 &", shell=True)
        if not port_alive(10000):
            subprocess.Popen("nohup /opt/pkcloud/venv/bin/python3 bot.py >> bot.log 2>&1 &", shell=True)

        # 2. Tự đồng bộ tên miền riêng (DuckDNS) nếu có trong .env
        if os.path.exists(".env"):
            env_txt = open(".env", encoding="utf-8", errors="ignore").read()
            m = re.search(r'CUSTOM_DOMAIN\s*=\s*["\']?([a-zA-Z0-9.-]+\.duckdns\.org)["\']?', env_txt)
            if m:
                dom = f"https://{m.group(1)}"
                bot_txt = open("bot.py", encoding="utf-8").read()
                new_bot = re.sub(r"https://[a-zA-Z0-9.-]+\.app\.github\.dev", dom, bot_txt)
                if new_bot != bot_txt:
                    open("bot.py", "w", encoding="utf-8").write(new_bot)
                    subprocess.Popen("pkill -x python3", shell=True)

        # 3. Tự động dọn máy ma không có container thật chạy trong Docker
        res = subprocess.run(["docker", "ps", "--format", "{{.Names}}"], capture_output=True, text=True)
        running = res.stdout if res.returncode == 0 else ""
        if os.path.exists("cloud_db.json"):
            db = json.load(open("cloud_db.json", encoding="utf-8"))
            changed = False
            for u in db.get("users", {}).values():
                if isinstance(u, dict):
                    for k in ("vms", "machines"):
                        if isinstance(u.get(k), list) and u[k]:
                            valid = [v for v in u[k] if str(v.get("id", "")) in running or time.time() < float(v.get("expire_at", 0))]
                            if len(valid) != len(u[k]):
                                u[k] = valid
                                changed = True
            if changed:
                json.dump(db, open("cloud_db.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    except Exception:
        pass
    time.sleep(5)
