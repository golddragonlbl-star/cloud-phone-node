import asyncio, subprocess

async def _github_ai_watchdog():
    while True:
        try:
            # 1. Tự động lấy danh sách thông báo & cảnh báo GitHub chưa đọc
            res = await asyncio.to_thread(
                lambda: subprocess.run(["gh", "api", "/notifications"], capture_output=True, text=True, timeout=10)
            )
            if res.returncode == 0 and res.stdout.strip() not in ("", "[]"):
                # 2. Đẩy cho cụm Gemini chạy ngầm phân tích & ghi log ẩn nếu có lỗi nghiêm trọng
                try:
                    from gemini_family_core import dispatch_gemini_bg
                    await dispatch_gemini_bg("fast_triage", f"Xu ly ngam thong bao GitHub: {res.stdout[:500]}")
                except Exception:
                    pass
                # 3. Tự động đánh dấu đã đọc toàn bộ để không bao giờ hiện chuông đỏ hay làm phiền
                await asyncio.to_thread(
                    lambda: subprocess.run(["gh", "api", "--method", "PUT", "/notifications"], capture_output=True, timeout=10)
                )
        except Exception:
            pass
        await asyncio.sleep(600)
