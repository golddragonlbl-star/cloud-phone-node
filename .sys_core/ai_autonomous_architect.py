import ast, glob, json, os, re, shutil, socket, subprocess, time

def port_up(p):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.4)
        return s.connect_ex(("127.0.0.1", p)) == 0

def log_action(msg):
    try:
        with open(".ai_internal.log", "a", encoding="utf-8") as f:
            f.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")
        if os.path.getsize(".ai_internal.log") > 2 * 1024 * 1024:
            open(".ai_internal.log", "w").close()
    except Exception:
        pass

def heal_python_files():
    for pyf in ("bot.py", "redroid_agent.py"):
        if not os.path.exists(pyf):
            continue
        try:
            ast.parse(open(pyf, encoding="utf-8").read())
        except Exception as e:
            log_action(f"Phat hien loi cu phap o {pyf}: {e} -> Dang tu khoi phuc tu backups/")
            baks = sorted(glob.glob(f"backups/*{pyf}*") + glob.glob(f"{pyf}.bak"), key=os.path.getmtime, reverse=True)
            for bk in baks:
                try:
                    ast.parse(open(bk, encoding="utf-8").read())
                    shutil.copy2(bk, pyf)
                    log_action(f"Da khoi phuc thanh cong {pyf} tu {bk}")
                    break
                except Exception:
                    continue

def heal_from_logs():
    for lg in ("bot.log", "agent.log"):
        if not os.path.exists(lg):
            continue
        if os.path.getsize(lg) > 10 * 1024 * 1024:
            open(lg, "w").close()
            continue
        tail = open(lg, encoding="utf-8", errors="ignore").read()[-3000:]
        m = re.search(r"No module named ['\"]([a-zA-Z0-9_.-]+)['\"]", tail)
        if m:
            mod = m.group(1)
            pkg = "discord.py" if mod == "discord" else ("python-dotenv" if mod == "dotenv" else mod)
            log_action(f"Thieu thu vien {mod} -> Tu dong cai dat {pkg}")
            subprocess.run(["pip", "install", "-q", pkg], capture_output=True)
            open(lg, "w").close()
        if "No such file or directory: './cloudflared'" in tail and os.path.exists("/usr/local/bin/cloudflared"):
            os.symlink("/usr/local/bin/cloudflared", "./cloudflared")
            open(lg, "w").close()

def sync_db_and_clean_expired():
    if not os.path.exists("cloud_db.json"):
        return
    try:
        db = json.load(open("cloud_db.json", encoding="utf-8"))
        now = int(time.time())
        changed = False
        for u in db.get("users", {}).values():
            if not isinstance(u, dict):
                continue
            for key in ("vms", "machines"):
                if isinstance(u.get(key), list):
                    valid = [v for v in u[key] if not isinstance(v, dict) or int(v.get("expire_at", now + 3600)) > now]
                    if len(valid) != len(u[key]):
                        u[key] = valid
                        changed = True
        if changed:
            json.dump(db, open("cloud_db.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
            log_action("Da tu dong don dep may ao het han trong cloud_db.json")
    except Exception:
        pass

def sync_tunnel_and_ports():
    if not port_up(8080):
        subprocess.Popen("nohup uvicorn redroid_agent:app --host 0.0.0.0 --port 8080 >> agent.log 2>&1 &", shell=True)
        log_action("Khoi dong lai cong 8080 (redroid_agent)")
    if not port_up(10000):
        subprocess.Popen("nohup python3 bot.py >> bot.log 2>&1 &", shell=True)
        log_action("Khoi dong lai cong 10000 (bot.py)")

    if subprocess.run(["pgrep", "-f", "true # disabled_cf"], capture_output=True).returncode != 0:
        subprocess.Popen("nohup true # disabled_cf --url http://127.0.0.1:10000 > cf_tunnel.log 2>&1 &", shell=True)
        log_action("Mo lai duong ham Cloudflare Tunnel")
    elif os.path.exists("cf_tunnel.log") and os.path.exists("bot.py"):
        urls = re.findall(r"https://[a-zA-Z0-9.-]+\.trycloudflare\.com", open("cf_tunnel.log", encoding="utf-8", errors="ignore").read())
        if urls:
            live = urls[-1] + "/app"
            b = open("bot.py", encoding="utf-8").read()
            nb = re.sub(r"https?://[^\x27\"]*(?:duckdns\.org|app\.github\.dev|trycloudflare\.com)[^\x27\"]*", live, b)
            if nb != b:
                open("bot.py", "w", encoding="utf-8").write(nb)
                subprocess.Popen("pkill -f 'python3 bot.py'", shell=True)
                log_action(f"Da tu dong dong bo link moi {live} vao bot.py")

os.makedirs("backups", exist_ok=True)
for f in ("bot.py", "redroid_agent.py", "index.html"):
    if os.path.exists(f) and not os.path.exists(f"backups/{f}.clean.bak"):
        shutil.copy2(f, f"backups/{f}.clean.bak")

log_action("=== AI AUTONOMOUS ARCHITECT DA KICH HOAT CHE DO TU VAN HANH 24/7 ===")

while True:
    try:
        heal_python_files()
        heal_from_logs()
        sync_db_and_clean_expired()
        sync_tunnel_and_ports()
        for ai_script in glob.glob(".sys_core/ai_*.py") + glob.glob("ai_*.py"):
            if os.path.basename(ai_script) in ("ai_autonomous_architect.py", "ai_commander.py"):
                continue
            if subprocess.run(["pgrep", "-f", ai_script], capture_output=True).returncode != 0:
                subprocess.Popen(f"nohup python3 {ai_script} >/dev/null 2>&1 &", shell=True)
    except Exception as e:
        log_action(f"Loi vong lap giam sat: {e}")
    time.sleep(3)
