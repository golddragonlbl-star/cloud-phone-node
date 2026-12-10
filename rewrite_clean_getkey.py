import ast, os, re

cs = os.environ.get("CODESPACE_NAME", "shiny-adventure-rr75x46jpv93wx5p")
base_url = f"https://{cs}-10000.app.github.dev"

s = open("bot.py", encoding="utf-8").read()

clean_getkey_fn = f'''@bot.tree.command(name="getkey", description="Vượt Link4m qua 3 Cổng AI để nhận Lượt Tạo Máy hoặc Lượt Quay Buff")
async def getkey_clean_cmd(i: discord.Interaction):
    eb = discord.Embed(
        title="❄️🔑 CỔNG GETKEY LINK4M • DUYỆT 3 CỔNG AI",
        description=(
            "Chọn một trong hai cổng bên dưới để vượt **Link4m**:\\n"
            "• **📱 GetKey Tạo Acc:** Cộng **+1 Lượt Tạo Máy** sau khi vượt xong.\\n"
            "• **⚡ GetKey Quay Buff:** Cộng **+1 Lượt Quay Buff** sau khi vượt xong.\\n\\n"
            "*Hệ thống AI sẽ tự động chuyển bạn tới trang xác nhận nhận lượt ngay khi hoàn tất.*"
        ),
        color=0x38bdf8
    )
    eb.set_footer(text="PK Cloud • Bảo vệ công bằng bởi Hội đồng 3 Cổng AI")
    v = discord.ui.View(timeout=None)
    v.add_item(discord.ui.Button(
        label="GetKey Tạo Acc",
        emoji="📱",
        style=discord.ButtonStyle.link,
        url=f"{base_url}/start-getkey?uid={{i.user.id}}&type=acc"
    ))
    v.add_item(discord.ui.Button(
        label="GetKey Quay Buff",
        emoji="⚡",
        style=discord.ButtonStyle.link,
        url=f"{base_url}/start-getkey?uid={{i.user.id}}&type=buff"
    ))
    await _safe_send(i, embed=eb, view=v, ephemeral=True)
'''

# Thay thế toàn bộ hàm lệnh name="getkey" cũ bằng bản sạch 100%
s = re.sub(
    r'@(?:bot\.tree|tree)\.command\([^\)]*name=["\']getkey["\'][^\)]*\).*?(?=\n@|\nclass |\nasync def |\ndef |\Z)',
    clean_getkey_fn + "\n",
    s,
    flags=re.S
)

ast.parse(s)
open("bot.py", "w", encoding="utf-8").write(s)
print("GETKEY_COMPLETELY_REWRITTEN_CLEAN_OK")
