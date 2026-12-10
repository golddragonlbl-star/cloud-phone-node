import os, socket, subprocess, time

def is_open(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", port)) == 0

while True:
    try:
        if not is_open(8080):
            subprocess.Popen("nohup /opt/pkcloud/venv/bin/uvicorn redroid_agent:app --host 0.0.0.0 --port 8080 >> agent.log 2>&1 &", shell=True)
        if not is_open(10000):
            subprocess.Popen("nohup /opt/pkcloud/venv/bin/python3 bot.py >> bot.log 2>&1 &", shell=True)
            cs = os.environ.get("CODESPACE_NAME", "")
            if cs:
                subprocess.Popen(f"gh codespace ports visibility 10000:public -c {cs} >/dev/null 2>&1 &", shell=True)
    except Exception:
        pass
    time.sleep(5)
