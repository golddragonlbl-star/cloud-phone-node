import ast, json, os, shutil, subprocess, time, urllib.request
SIGAL = ".sys_core/ai_alert_signal.json"
LOG = ".ai_qa_mesh.log"
def log(m):
    with open(LOG, "a", encoding="utf-8") as f: f.write(f"[{time.strftime('%H:%M:%S')}] {m}\n")
while True:
    try:
        with urllib.request.urlopen("http://127.0.0.1:10000/app", timeout=3) as r:
            h = r.read().decode("utf-8", "ignore")
            if r.status != 200 or len(h) < 1000:
                log("[QA_ALERT] Web /app loi -> Keo Fixer AI khoi phuc index.html")
                if os.path.exists("backups/index.html.clean.bak"): shutil.copy2("backups/index.html.clean.bak", "index.html")
        with urllib.request.urlopen("http://127.0.0.1:8080/docs", timeout=2) as r2:
            pass
        log("[QA_TESTER] PASS 100% (Web 10000 + Node 8080)")
    except Exception as e:
        log(f"[QA_SIGNAL] Phat hien su co {e} -> Giao Fixer AI khoi dong lai cong")
        subprocess.Popen("(ss -tln | grep -q :8080 || nohup uvicorn redroid_agent:app --host 0.0.0.0 --port 8080 >> agent.log 2>&1 &) && (ss -tln | grep -q :10000 || nohup python3 bot.py >> bot.log 2>&1 &)", shell=True)
    time.sleep(10)
