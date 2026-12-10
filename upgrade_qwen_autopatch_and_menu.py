import ast, json, os, re

# 1. Nâng cấp AI 7 (Qwen-2.5-Coder-32B) sang chế độ TỰ ĐỘNG VÁ CODE THẬT (Auto-Patch + AST Guard + Backup)
cmd = open("ai_v2_commander.py", encoding="utf-8").read()
autopatch_block = '''
                fix_code = await ask_qwen_coder(
                    f"Chỉ trả về DUY NHẤT đoạn code Python sửa lỗi cho file nào gây ra Traceback dưới đây (kèm dòng đầu tiên là comment `# FILE: ten_file.py`). Cấm sửa URL /menu hay /app sang Pinggy:\\n{tb}\\n\\nTrích đoạn bot.py:\\n" + open("bot.py", encoding="utf-8").read()[:3500]
                )
                if fix_code:
                    with open(".sys_core/ai_coder_audit.log", "a", encoding="utf-8") as f:
                        f.write(f"\\n=== [{datetime.now().isoformat()}] QWEN-2.5-CODER AUTO-PATCH ===\\n{fix_code}\\n")
                    clean = fix_code.strip()
                    if clean.startswith("```"):
                        clean = "\\n".join(clean.splitlines()[1:-1]).strip()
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
'''
cmd = re.sub(
    r'fix_suggestion = await ask_qwen_coder\(.*?f\.write\(f"\\n=== \[\{datetime\.now\(\)\.isoformat\(\)\}\] QWEN-2\.5-CODER DIAGNOSIS ===\\n\{fix_suggestion\}\\n"\)',
    autopatch_block.strip(),
    cmd,
    flags=re.S
)
ast.parse(cmd)
open("ai_v2_commander.py", "w", encoding="utf-8").write(cmd)

# 2. Mở thông luồng /menu & tạo thiết bị Cloud Phone nhanh (cấp sẵn lượt & nâng giới hạn tạo máy cho tài khoản của bạn)
cs = os.environ.get("CODESPACE_NAME", "shiny-adventure-rr75x46jpv93wx5p")
direct = f"https://{cs}-10000.app.github.dev"

if os.path.exists("cloud_db.json"):
    db = json.load(open("cloud_db.json", encoding="utf-8"))
    u = db.setdefault("users", {}).setdefault("1275438236818346032", {})
    u["reg_left"] = max(int(u.get("reg_left", 0)), 5)
    if "turns" in u: u["turns"] = u["reg_left"]
    json.dump(db, open("cloud_db.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)

b = open("bot.py", encoding="utf-8").read()
# Đảm bảo toàn bộ link /app trong /menu trỏ thẳng Codespaces, không qua Pinggy
b = re.sub(r'https://[a-zA-Z0-9.-]+\.pinggy-free\.link(/app[^"\']*)', rf'{direct}\1', b)
# Nâng giới hạn tạo máy tối đa từ 2 lên 10 để tạo thiết bị mới không bị chặn
b = re.sub(r'(len\([^\)]*vms[^\)]*\)\s*>=\s*)2\b', r'\g<1>10', b)
ast.parse(b)
open("bot.py", "w", encoding="utf-8").write(b)
print("QWEN_AUTO_PATCH_AND_FAST_DEVICE_CREATION_READY_OK:", direct)
