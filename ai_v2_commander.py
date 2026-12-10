import os, re, ast, time, shutil, hashlib, subprocess, threading, asyncio
from datetime import datetime

V2_MANIFESTO = "[HUẤN LỆNH AI ĐỢT 2 - 7 CHUYÊN VIÊN TỰ TRỊ PK CLOUD]"
_LAST_TRACE_HASH = ""

def _backup_critical_files():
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

def _ai1_infra_sentinel():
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
            if os.path.exists("web_getkey_portal.py"):
                w = open("web_getkey_portal.py", encoding="utf-8").read()
                nw = re.sub(r'https://[a-zA-Z0-9.-]+\.pinggy-free\.link', latest, w)
                if nw != w:
                    ast.parse(nw)
                    open("web_getkey_portal.py", "w", encoding="utf-8").write(nw)
            if os.path.exists("bot.py"):
                b = open("bot.py", encoding="utf-8").read()
                nb = re.sub(r'https://[a-zA-Z0-9.-]+\.pinggy-free\.link(/getkey)', rf'{latest}\1', b)
                if nb != b:
                    ast.parse(nb)
                    open("bot.py", "w", encoding="utf-8").write(nb)

def _ai5_future_ops_cleaner():
    for log_fn in ("bot.log", "tunnel.log", ".sys_core/ai_internal.log", ".sys_core/ai_coder_audit.log"):
        if os.path.exists(log_fn) and os.path.getsize(log_fn) > 2 * 1024 * 1024:
            lines = open(log_fn, encoding="utf-8", errors="ignore").readlines()[-500:]
            open(log_fn, "w", encoding="utf-8").writelines(lines)

def _ai6_db_link_cleaner():
    cs_name = os.environ.get("CODESPACE_NAME", "shiny-adventure-rr75x46jpv93wx5p")
    live_direct = f"https://{cs_name}-10000.app.github.dev"
    if os.path.exists("cloud_db.json"):
        raw = open("cloud_db.json", encoding="utf-8").read()
        fixed = re.sub(
            r'https://[a-zA-Z0-9.-]+\.(?:trycloudflare\.com|lhr\.life|app\.github\.dev|pinggy-free\.link)(/app[^"\']*)',
            rf'{live_direct}\1',
            raw
        )
        if fixed != raw:
            open("cloud_db.json", "w", encoding="utf-8").write(fixed)

async def _ai7_qwen_code_guardian():
    global _LAST_TRACE_HASH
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
        log_txt = open("bot.log", encoding="utf-8", errors="ignore").read()[-3500:]
        if "Traceback (most recent call last):" in log_txt:
            tb = "Traceback (most recent call last):" + log_txt.split("Traceback (most recent call last):")[-1]
            h = hashlib.md5(tb.encode()).hexdigest()
            if h != _LAST_TRACE_HASH:
                _LAST_TRACE_HASH = h
                from cloudflare_ai_worker import ask_qwen_coder
                NL = chr(10)
                prompt_txt = "Chỉ trả về DUY NHẤT code Python sửa lỗi (dòng đầu là `# FILE: ten_file.py`). Cấm sửa URL /menu hay /app sang Pinggy:" + NL + tb
                fix_code = await ask_qwen_coder(prompt_txt)
                if fix_code:
                    with open(".sys_core/ai_coder_audit.log", "a", encoding="utf-8") as f:
                        f.write(NL + f"=== [{datetime.now().isoformat()}] QWEN-2.5-CODER AUTO-PATCH ===" + NL + fix_code + NL)
                    clean = fix_code.strip()
                    if clean.startswith("```"):
                        clean = NL.join(clean.splitlines()[1:-1]).strip()
                    first_line = clean.splitlines()[0] if clean else ""
                    target = "bot.py"
                    if first_line.startswith("# FILE:"):
                        cand_fn = first_line.split(":", 1)[1].strip()
                        if cand_fn in ("bot.py", "web_getkey_portal.py", "ai_3gate_link4m.py"):
                            target = cand_fn
                    if len(clean) > 300 and "def " in clean:
                        try:
                            ast.parse(clean)
                            _backup_critical_files()
                            open(target, "w", encoding="utf-8").write(clean)
                            os.system("pkill -9 -f bot.py")
                        except Exception:
                            pass

def _commander_daemon():
    _backup_critical_files()
    _ai6_db_link_cleaner()
    cycle = 0
    while True:
        try:
            _ai1_infra_sentinel()
            _ai5_future_ops_cleaner()
            _ai6_db_link_cleaner()
            loop = asyncio.new_event_loop()
            loop.run_until_complete(_ai7_qwen_code_guardian())
            if cycle % 10 == 0:
                _backup_critical_files()
                from gemini_family_core import dispatch_gemini_bg
                loop.run_until_complete(dispatch_gemini_bg("realtime_ops", V2_MANIFESTO))
            loop.close()
        except Exception:
            pass
        cycle += 1
        time.sleep(45)

def boot_ai_v2_commander():
    t = threading.Thread(target=_commander_daemon, daemon=True)
    t.start()
