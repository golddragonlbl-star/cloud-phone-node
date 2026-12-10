import ast, json, os, re

pub = os.environ.get("PUB_URL", "").strip()
assert pub.startswith("https://"), open("tunnel.log").read()

# 1. Cộng bù +1 Lượt Tạo Máy bị thiếu cho bạn (1275438236818346032) & đồng bộ chuẩn biến của /menu
db = json.load(open("cloud_db.json", encoding="utf-8")) if os.path.exists("cloud_db.json") else {}
u = db.setdefault("users", {}).setdefault("1275438236818346032", {})
u["reg_left"] = int(u.get("reg_left", 0)) + 1
if "turns" in u: u["turns"] = u["reg_left"]
json.dump(db, open("cloud_db.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# 2. Thiết kế lại giao diện /getkey sắc nét, xóa sạch 💠 và footer thừa, gắn link công khai không cảnh báo
b = open("bot.py", encoding="utf-8").read()
b = re.sub(r'^\s*eb\.set_footer\([^\n]*\)\n', '', b, flags=re.M)
b = re.sub(
    r'desc_txt = .*?\n\s*eb = discord\.Embed\([^\n]*\)',
    'desc_txt = "╭───────────────────────╮" + chr(10) + "│  📱 **GetKey Tạo Acc**  ➔  **+1 Máy**" + chr(10) + "│  ⚡ **GetKey Quay Buff** ➔  **+1 Buff**" + chr(10) + "╰───────────────────────╯"\n    eb = discord.Embed(title=f"{t[\'main\']} **CỔNG NHẬN LƯỢT**", description=desc_txt, color=t["color"])',
    b,
    flags=re.S
)
b = re.sub(r'https://[a-zA-Z0-9.-]+\.(?:app\.github\.dev|pinggy-free\.link|trycloudflare\.com|lhr\.life)', pub, b)
ast.parse(b)
open("bot.py", "w", encoding="utf-8").write(b)

# 3. Đồng bộ tên miền công khai & cộng đúng key của /menu trong web_getkey_portal.py
w = open("web_getkey_portal.py", encoding="utf-8").read()
w = re.sub(r'def _base_url\(req\):[^\n]*', f'def _base_url(req): return "{pub}"', w)
w = re.sub(r'https://[a-zA-Z0-9.-]+\.(?:app\.github\.dev|pinggy-free\.link|trycloudflare\.com|lhr\.life)', pub, w)
ast.parse(w)
open("web_getkey_portal.py", "w", encoding="utf-8").write(w)
print("ALL_3_FIXED_AND_ADDED_1_TURN_OK")
