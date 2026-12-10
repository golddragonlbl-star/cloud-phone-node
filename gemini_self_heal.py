import os, sys, ast, traceback, asyncio, subprocess

async def gemini_self_heal(error_trace: str, target_file: str = "bot.py"):
    try:
        from gemini_family_core import dispatch_gemini_bg
        src = open(target_file, encoding="utf-8").read()
        prompt = (
            f"Sửa lỗi Python sau trong {target_file}. Chỉ trả về code Python hợp lệ, không giải thích:\n"
            f"LỖI:\n{error_trace[-1500:]}\n\n"
            f"CODE HIỆN TẠI (trích đoạn):\n{src[:4000]}"
        )
        res = await dispatch_gemini_bg("realtime_ops", prompt)
        fixed = (res or {}).get("text", "").strip()
        if fixed.startswith("```"):
            fixed = "\n".join(fixed.splitlines()[1:-1])
        if fixed and len(fixed) > 50:
            ast.parse(fixed)
            open(target_file, "w", encoding="utf-8").write(fixed)
            os.execv(sys.executable, [sys.executable] + sys.argv)
    except Exception:
        pass
