import os, sys, re, ast, time, json, shutil, hashlib, traceback, subprocess, threading, asyncio
from datetime import datetime

_SEEN_ERRORS = set()

def _backup_all():
    os.makedirs("backups", exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M")
    for fn in ("bot.py", "web_getkey_portal.py", "ai_3gate_link4m.py"):
        if os.path.exists(fn):
            try:
                ast.parse(open(fn, encoding="utf-8").read())
                shutil.copy2(fn, f"backups/{fn}.{ts}.bak")
            except Exception:
                pass
        baks = sorted([f for f in os.listdir("backups") if f.startswith(fn + ".")])
        for old in baks[:-5]:
            os.remove(os.path.join("backups", old))

def _auto_reap_expired_vms_and_sync_urls():
    cs = os.environ.get("CODESPACE_NAME", "shiny-adventure-rr75x46jpv93wx5p")
    live_app = f"https://{cs}-10000.app.github.dev/app"
    now = int(time.time())
    if os.path.exists("cloud_db.json"):
        try:
            db = json.load(open("cloud_db.json", encoding="utf-8"))
            changed = False
            for uid, u in db.get("users", {}).items():
                if not isinstance(u, dict):
                    continue
                for key in ("vms", "machines"):
                    if isinstance(u.get(key), list):
                        kept = []
                        for vm in u[key]:
                            exp = int(vm.get("expire_at", vm.get("expires_at", 0)) or 0)
                            if exp and exp < now:
                                changed = True
                                continue
                            for ukey in ("url", "screen_url", "app_url"):
                                if isinstance(vm.get(ukey), str) and "/app" in vm[ukey]:
                                    new_u = re.sub(r'https://[a-zA-Z0-9.-]+/app', live_app, vm[ukey])
                                    if new_u != vm[ukey]:
                                        vm[ukey] = new_u
                                        changed = True
                            kept.append(vm)
                        u[key] = kept
            if changed:
                json.dump(db, open("cloud_db.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        except Exception:
            pass

def _sync_pinggy_only_getkey():
    return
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
            for fn in ("web_getkey_portal.py", "bot.py"):
                if os.path.exists(fn):
                    s = open(fn, encoding="utf-8").read()
                    ns = re.sub(r'https://[a-zA-Z0-9.-]+\.pinggy-free\.link(/getkey)', rf'{latest}\1', s) if fn == "bot.py" else re.sub(r'https://[a-zA-Z0-9.-]+\.pinggy-free\.link', latest, s)
                    if ns != s:
                        ast.parse(ns)
                        open(fn, "w", encoding="utf-8").write(ns)

async def _ai_council_heal_traceback(tb_text: str):
    h = hashlib.md5(tb_text.encode()).hexdigest()
    if h in _SEEN_ERRORS:
        return
    _SEEN_ERRORS.add(h)
    from cloudflare_ai_worker import ask_cloudflare_role, ask_qwen_coder
    NL = chr(10)
    analysis = await ask_cloudflare_role("reasoning", "Tìm nguyên nhân gốc rễ trong 2 câu:" + NL + tb_text[-1800:])
    patch = await ask_qwen_coder("Chỉ trả về code Python sửa lỗi (dòng đầu `# FILE: bot.py`). Cấm đổi URL /menu hay /app sang Pinggy:" + NL + tb_text[-2000:])
    with open(".sys_core/ai_coder_audit.log", "a", encoding="utf-8") as f:
        f.write(NL + f"=== [{datetime.now().isoformat()}] DEEPSEEK + QWEN AUTO-HEAL ===" + NL + f"ROOT CAUSE: {analysis}" + NL + patch + NL)

def _install_global_hooks():
    orig_excepthook = sys.excepthook
    def _mesh_excepthook(exc_type, exc_value, exc_tb):
        tb_str = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
        try:
            threading.Thread(target=lambda: asyncio.run(_ai_council_heal_traceback(tb_str)), daemon=True).start()
        except Exception:
            pass
        orig_excepthook(exc_type, exc_value, exc_tb)
    sys.excepthook = _mesh_excepthook

def _mesh_daemon():
    _backup_all()
    cycle = 0
    while True:
        try:
            _auto_reap_expired_vms_and_sync_urls()
            pass
            for fn in ("bot.py", "web_getkey_portal.py", "ai_3gate_link4m.py"):
                if os.path.exists(fn):
                    try:
                        ast.parse(open(fn, encoding="utf-8").read())
                    except SyntaxError:
                        baks = sorted([f for f in os.listdir("backups") if f.startswith(fn + ".")], reverse=True)
                        for bak in baks:
                            cand = open(os.path.join("backups", bak), encoding="utf-8").read()
                            try:
                                ast.parse(cand)
                                open(fn, "w", encoding="utf-8").write(cand)
                                break
                            except Exception:
                                continue
            if os.path.exists("bot.log"):
                tail = open("bot.log", encoding="utf-8", errors="ignore").read()[-3000:]
                if "Traceback (most recent call last):" in tail:
                    tb = "Traceback (most recent call last):" + tail.split("Traceback (most recent call last):")[-1]
                    asyncio.run(_ai_council_heal_traceback(tb))
            if cycle % 20 == 0:
                _backup_all()
                from cloudflare_ai_worker import run_cf_council
                council_res = asyncio.run(run_cf_council("PK Cloud Full Mesh Active"))
                json.dump({"updated_at": datetime.now().isoformat(), "council": council_res}, open(".sys_core/ai_mesh_status.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        except Exception:
            pass
        cycle += 1
        time.sleep(10)

def activate_omnipresent_ai_mesh():
    _install_global_hooks()
    threading.Thread(target=_mesh_daemon, daemon=True).start()
