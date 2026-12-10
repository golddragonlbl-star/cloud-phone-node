import json, os, socket, subprocess, time

def is_open(p):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", p)) == 0

while True:
    try:
        # 1. Đọc bộ nhớ quy tắc và phát bản nhắc việc cho toàn bộ cụm AI
        rules = json.load(open(".sys_core/ai_memory_rules.json", encoding="utf-8")).get("rules", []) if os.path.exists(".sys_core/ai_memory_rules.json") else []
        briefing = {"updated_at": int(time.time()), "secretary_reminder": "Tuân thủ nghiêm ngặt toàn bộ quy tắc bên dưới!", "rules": rules}
        json.dump(briefing, open(".sys_core/ai_briefing.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)

        # 2. Nhắc & đánh thức các AI khác nếu ngủ quên
        for worker in ("ai_omnipresent_mesh.py", ".sys_core/ai_autonomous_ops.py"):
            if os.path.exists(worker):
                if subprocess.run(["pgrep", "-f", worker], capture_output=True).returncode != 0:
                    subprocess.Popen(f"nohup /opt/pkcloud/venv/bin/python3 {worker} >/dev/null 2>&1 &", shell=True)

        # 3. Chống chạy trùng bot.py (tránh trừ 2-3 lượt) & giữ thông 2 cổng 8080 + 10000
        pids = subprocess.run(["pgrep", "-f", "/opt/pkcloud/venv/bin/python3 bot.py"], capture_output=True, text=True).stdout.split()
        if len(pids) > 1:
            for old_pid in pids[:-1]:
                subprocess.run(["kill", "-9", old_pid], capture_output=True)
        if not is_open(8080):
            subprocess.Popen("nohup /opt/pkcloud/venv/bin/uvicorn redroid_agent:app --host 0.0.0.0 --port 8080 >> agent.log 2>&1 &", shell=True)
        if not is_open(10000):
            subprocess.Popen("nohup /opt/pkcloud/venv/bin/python3 bot.py >> bot.log 2>&1 &", shell=True)
    except Exception:
        pass
    time.sleep(10)
