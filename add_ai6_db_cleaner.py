import os, re, ast

# 1. Dọn sạch ngay lập tức mọi link chết/cũ đang nằm trong cloud_db.json và bot.py
cs = os.environ.get("CODESPACE_NAME", "shiny-adventure-rr75x46jpv93wx5p")
direct = f"https://{cs}-10000.app.github.dev"

for fn in ("cloud_db.json", "bot.py"):
    if os.path.exists(fn):
        s = open(fn, encoding="utf-8").read()
        ns = re.sub(r'https://[a-zA-Z0-9.-]+\.(?:trycloudflare\.com|lhr\.life)', direct, s)
        # Chuyển các link /app trong cloud_db.json về đúng tên miền Codespaces hiện tại
        if fn == "cloud_db.json":
            ns = re.sub(r'https://[a-zA-Z0-9.-]+\.(?:app\.github\.dev|pinggy-free\.link)(/app[^"\']*)', rf'{direct}\1', ns)
        if ns != s:
            if fn.endswith(".py"): ast.parse(ns)
            open(fn, "w", encoding="utf-8").write(ns)

# 2. Gắn AI 6 (Link & DB Cleaner) vào vòng lặp tự trị ai_v2_commander.py
cmd = open("ai_v2_commander.py", encoding="utf-8").read()
ai6_func = '''
def _ai6_db_link_cleaner():
    cs_name = os.environ.get("CODESPACE_NAME", "shiny-adventure-rr75x46jpv93wx5p")
    live_direct = f"https://{cs_name}-10000.app.github.dev"
    if os.path.exists("cloud_db.json"):
        raw = open("cloud_db.json", encoding="utf-8").read()
        fixed = re.sub(r'https://[a-zA-Z0-9.-]+\\.(?:trycloudflare\\.com|lhr\\.life|app\\.github\\.dev|pinggy-free\\.link)(/app[^"\\\']*)', rf'{live_direct}\\1', raw)
        if fixed != raw:
            open("cloud_db.json", "w", encoding="utf-8").write(fixed)
'''
if "_ai6_db_link_cleaner" not in cmd:
    cmd = cmd.replace("def _commander_daemon():", ai6_func + "\ndef _commander_daemon():")
    cmd = cmd.replace("_ai5_future_ops_cleaner()", "_ai5_future_ops_cleaner()\n            _ai6_db_link_cleaner()")
    ast.parse(cmd)
    open("ai_v2_commander.py", "w", encoding="utf-8").write(cmd)

print("AI_6_LINK_AND_DB_CLEANER_JOINED_TEAM_OK:", direct)
