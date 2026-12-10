import ast, os, re
cs = os.environ.get("CODESPACE_NAME", "shiny-adventure-rr75x46jpv93wx5p")
base_url = f"https://{cs}-10000.app.github.dev"
s = open("bot.py", encoding="utf-8").read()

1. Xóa các route /start-getkey hoặc /verify-getkey cũ gây xung đột

s = re.sub(r'^\sapp.router.add_get(["']/(?:start-getkey|verify-getkey)["'][^\n]\n', '', s, flags=re.M)

2. Đăng ký Cổng Web GetKey Độc Lập ngay trước khi chạy web app

if "web_getkey_portal" not in s:
s = "from web_getkey_portal import register_getkey_portal\n" + s
s = s.replace("app = web.Application(", "app = web.Application(", 1)
s = re.sub(
r'(app.router.add_get(["']/app["'][^\n]*\n)',
r'\1    register_getkey_portal(app, load_db, save_db)\n',
s,
count=1
)

3. Trỏ nút bấm Discord sang Cổng Web GetKey chính thức (/getkey?uid=...)

s = re.sub(r'/start-getkey?uid={([^}]+)}&type=(acc|buff)', r'/getkey/go?uid={\1}&type=\2', s)
ast.parse(s)
open("bot.py", "w", encoding="utf-8").write(s)
print("DEDICATED_WEB_GETKEY_PORTAL_LIVE_OK")
