import ast, re

s = open("bot.py", encoding="utf-8").read()

# Thay thế nội dung embed & nút bấm của lệnh getkey theo đúng khung đỏ/xanh
s = re.sub(
    r'eb = discord\.Embed\(\s*title="❄️🔑 CỔNG GETKEY LINK4M",.*?eb\.set_footer\([^\)]*\)\n',
    '''eb = discord.Embed(
        title="❄️ CỔNG GETKEY",
        description=(
            "◈ **GetKey Tạo Acc** ➔ `+1 Lượt Tạo Máy`\\n"
            "◈ **GetKey Quay Buff** ➔ `+1 Lượt Quay Buff`"
        ),
        color=0x38bdf8
    )
''',
    s,
    flags=re.S
)

s = s.replace('label="GetKey Tạo Acc"', 'label="GetKey Tạo Acc (+1 Máy)"')
s = s.replace('label="GetKey Quay Buff"', 'label="GetKey Quay Buff (+1 Buff)"')

ast.parse(s)
open("bot.py", "w", encoding="utf-8").write(s)
print("STYLED_GETKEY_CLEAN_PERFECT_OK")
