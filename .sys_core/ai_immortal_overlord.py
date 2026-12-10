import os, re, socket, subprocess, time

def port_up(p):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.4)
        return s.connect_ex(("127.0.0.1", p)) == 0

def proc_up(pat):
    return subprocess.run(["pgrep", "-f", pat], capture_output=True).returncode == 0

while True:
    try:
        # 1. Ép toàn bộ đội hình AI & Thư ký hoạt động tối đa, cấm dừng
        for ai_script in (".sys_core/ai_secretary.py", ".sys_core/ai_autonomous_ops.py", "ai_omnipresent_mesh.py"):
            if os.path.exists(ai_script) and not proc_up(ai_script):
                subprocess.Popen(f"nohup /opt/pkcloud/venv/bin/python3 {ai_script} >/dev/null 2>&1 &", shell=True)

        # 2. Ép cổng 8080 (Redroid Agent) & cổng 10000 (Bot + Web App) bất tử
        if not port_up(8080):
            subprocess.Popen("nohup /opt/pkcloud/venv/bin/uvicorn redroid_agent:app --host 0.0.0.0 --port 8080 >> agent.log 2>&1 &", shell=True)
        if not port_up(10000):
            subprocess.Popen("nohup /opt/pkcloud/venv/bin/python3 bot.py >> bot.log 2>&1 &", shell=True)

        # 3. Ép đường hầm Cloudflare Tunnel luôn sống & tự cập nhật link mới vào bot.py nếu đổi
        if not proc_up("true # disabled_cf"):
            subprocess.Popen("nohup true # disabled_cf --url http://127.0.0.1:10000 > cf_tunnel.log 2>&1 &", shell=True)
        elif os.path.exists("cf_tunnel.log"):
            m = re.findall(r"https://[a-zA-Z0-9.-]+\.trycloudflare\.com", open("cf_tunnel.log", encoding="utf-8", errors="ignore").read())
            if m:
                live_url = m[-1] + "/app"
                b = open("bot.py", encoding="utf-8").read()
                nb = re.sub(r"https://[a-zA-Z0-9.-]+\.trycloudflare\.com/app", live_url, b)
                if nb != b:
                    open("bot.py", "w", encoding="utf-8").write(nb)
                    subprocess.Popen("pkill -f '/opt/pkcloud/venv/bin/python3 bot.py'", shell=True)

        # 4. Nhịp tim chống ngủ đông (Anti-Idle Heartbeat)
        open(".keepalive", "w").write(str(time.time()))
        subprocess.Popen("curl -s -m 3 http://127.0.0 >/dev/null 2>&1 &", shell=True)
    except Exception:
        pass
            # truncate_logs
        for lg in ('bot.log', 'agent.log', 'cf_tunnel.log'):
            if os.path.exists(lg) and os.path.getsize(lg) > 10*1024*1024: open(lg, 'w').close()
    time.sleep(2)
