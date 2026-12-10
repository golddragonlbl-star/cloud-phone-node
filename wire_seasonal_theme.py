import ast, re

b = open("bot.py", encoding="utf-8").read()
if "seasonal_theme" not in b:
    b = "from seasonal_theme import get_current_theme\n" + b

b = re.sub(
    r'eb = discord\.Embed\(title="❄️ CỔNG GETKEY".*?color=0x38bdf8\)',
    't = get_current_theme()\n    eb = discord.Embed(title=f"{t[\'main\']} CỔNG GETKEY", description=f"{t[\'bullet\']} **GetKey Tạo Acc** ➔ `+1 Lượt Tạo Máy`\\n{t[\'bullet\']} **GetKey Quay Buff** ➔ `+1 Lượt Quay Buff`", color=t["color"])',
    b,
    flags=re.S
)
b = b.replace('emoji="📱"', 'emoji=t["b1"]').replace('emoji="⚡"', 'emoji=t["b2"]')
ast.parse(b)
open("bot.py", "w", encoding="utf-8").write(b)

w = open("web_getkey_portal.py", encoding="utf-8").read()
if "seasonal_theme" not in w:
    w = "from seasonal_theme import get_current_theme\n" + w
    w = w.replace("❄️ PK CLOUD", "{get_current_theme()['main']} PK CLOUD")
ast.parse(w)
open("web_getkey_portal.py", "w", encoding="utf-8").write(w)
print("SEASONAL_EVENT_EMOJIS_ACTIVE_OK")
