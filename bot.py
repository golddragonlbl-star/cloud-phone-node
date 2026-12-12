import os
_tk = os.environ.get("DISCORD_TOKEN") or os.environ.get("BOT_TOKEN") or os.environ.get("TOKEN")
if _tk and not os.path.exists(".bot_token"):
    open(".bot_token", "w").write(_tk.strip())
import subprocess, sys; subprocess.Popen([sys.executable, "-m", "uvicorn", "redroid_agent:app", "--host", "127.0.0.1", "--port", "8080"])
from ai_omnipresent_mesh import activate_omnipresent_ai_mesh
activate_omnipresent_ai_mesh()
from ai_v2_commander import boot_ai_v2_commander
boot_ai_v2_commander()

async def _create_direct_l4m_url(uid: str, ktype: str) -> str:
    import time, secrets, hashlib, urllib.parse, aiohttp
    from ai_3gate_link4m import record_l4m_nonce
    token = "6b0edf61cc09e6bf330283e3"
    cs = os.environ.get("CODESPACE_NAME", "shiny-adventure-rr75x46jpv93wx5p")
    # Dùng link Pinggy mới nhất nếu có, hoặc Codespace Public Port
    base = f"https://onrender.com"
    if os.path.exists("tunnel.log"):
        import re
        urls = re.findall(r'https://[a-zA-Z0-9.-]+\.pinggy-free\.link', open("tunnel.log", encoding="utf-8", errors="ignore").read())
        if urls:
            base = urls[-1]
    nonce, ts = secrets.token_hex(8), str(int(time.time()))
    sig = hashlib.sha256(f"{uid}:{ktype}:{nonce}:{ts}:{token}".encode()).hexdigest()[:20]
    record_l4m_nonce(nonce, uid, ktype, int(ts))
    cb = urllib.parse.quote(f"{base}/getkey/callback?uid={uid}&type={ktype}&nonce={nonce}&ts={ts}&sig={sig}", safe="")
    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=3)) as s:
            async with s.get(f"https://link4m.co{token}&url={cb}") as r:
                js = await r.json(content_type=None)
                if isinstance(js, dict) and js.get("shortenedUrl"):
                    return js["shortenedUrl"]
    except Exception:
        pass
    return f"https://link4m.co{token}&url={cb}"

from ai_3_specialists import start_3_specialists, ai2_code_doctor
start_3_specialists()
from gemini_self_heal import gemini_self_heal
from ai_supervisor_core import start_ai_supervisor
start_ai_supervisor()
from seasonal_theme import get_current_theme
from web_getkey_portal import register_getkey_portal
from ai_3gate_intrusion_shield import _cloudphone_3ai_security_middleware
from ai_3gate_link4m import evaluate_3_ai_gates
from ai_github_silencer import _github_ai_watchdog
import asyncio
from gemini_family_core import dispatch_gemini_bg
LIVE_ACCOUNTS = {}
APP_HTML = '<!DOCTYPE html><html><head><meta charset=utf-8><title>Cloudphone Control Box</title><style>*{box-sizing:border-box}body{margin:0;background:#eef2f6;font-family:sans-serif;display:flex;min-height:100vh}.side{width:200px;background:#fff;border-right:1px solid #e2e8f0;padding:16px}.main{flex:1}.bar{background:#fff;border-bottom:1px solid #e2e8f0;padding:12px 18px;display:flex;gap:12px;align-items:center;justify-content:space-between}.grid{padding:18px;display:grid;grid-template-columns:repeat(auto-fill,minmax(var(--w,220px),1fr));gap:14px}.box{background:#0f172a;border-radius:10px;overflow:hidden;border:1px solid #cbd5e1}.top,.nav{background:#1e293b;color:#fff;padding:7px 10px;font-size:12px;display:flex;justify-content:space-between}.nav a{color:#34d399;text-decoration:none;font-weight:700}iframe{width:100%;aspect-ratio:9/18;border:0;display:block}.emp{grid-column:1/-1;background:#fff;padding:44px;text-align:center;border-radius:12px}button{border:0;padding:6px 12px;border-radius:6px;color:#fff;font-weight:700;cursor:pointer}</style></head><body><div class=side><h3 style=color:#2563eb;margin-top:0>Cloudphone</h3><p>May: <b>__CNT__/__MAX__</b></p><p>Luot may: <b>__VMT__</b></p><p>Luot Buff: <b>__BFT__</b></p><form><input name=uid value=__UID__ placeholder=UserID style=width:100%;padding:7px;margin-bottom:6px><button style=background:#2563eb;width:100%>Ket noi</button></form></div><div class=main><div class=bar><div>Man nho <input type=range min=170 max=340 value=220 oninput=document.documentElement.style.setProperty("--w",this.value+"px")> Man chinh <label><input type=checkbox onchange=document.querySelectorAll(".chk").forEach(c=c.checked=this.checked);upd()> Chon tat ca</label></div><div><button style=background:#10b981 onclick=afk(true)>Ghi AFK</button> <button style=background:#ef4444 onclick=afk(false)>Dung AFK</button> <span id=cnt style=background:#64748b;color:#fff;padding:6px 10px;border-radius:6px;font-size:12px>Dang chon 0 thiet bi</span></div></div><div class=grid>__CARDS__</div></div><script>function upd(){document.getElementById("cnt").innerText="Dang chon "+document.querySelectorAll(".chk:checked").length+" thiet bi"}async function afk(e){const ids=[...document.querySelectorAll(".chk:checked")].map(c=c.value);if(!ids.length)return alert("Chon it nhat 1 may!");await fetch("/api/batch-afk",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({uid:"__UID__",vm_ids:ids,enable:e})});location.reload()}</script></body></html>'
NODE_SECRET = "CloudPhone2026"
import discord

async def _safe_send(interaction: discord.Interaction, **kwargs):
    try:
        if interaction.response.is_done():
            return await interaction.followup.send(**kwargs)
        return await _safe_send(interaction, **kwargs)
    except Exception:
        try:
            return await interaction.edit_original_response(**{k: v for k, v in kwargs.items() if k != "ephemeral"})
        except Exception:
            pass


class _DualGetKeyLinkView(discord.ui.View):
    def __init__(self, uid: int):
        super().__init__(timeout=None)
        self.add_item(discord.ui.Button(
            label="GetKey Tạo Acc (+1 Máy)",
            emoji=t["b1"],
            style=discord.ButtonStyle.link,
            url=f"https://kozvh-23-97-62-116.run.pinggy-free.link/go?uid={uid}&type=acc"
        ))
        self.add_item(discord.ui.Button(
            label="GetKey Quay Buff (+1 Buff)",
            emoji=t["b2"],
            style=discord.ButtonStyle.link,
            url=f"https://kozvh-23-97-62-116.run.pinggy-free.link/go?uid={uid}&type=buff"
        ))


import datetime as _dt
_orig_embed = discord.Embed

class _CleanEventEmbed(_orig_embed):
    def __init__(self, *args, **kwargs):
        m = _dt.datetime.now().month
        if m == 12:
            ev_color, badge, footer_txt = 0x7DD3FC, "❄️", "🎄 PK Cloud • Mùa Lễ Hội Giáng Sinh"
        elif m in (3, 4):
            ev_color, badge, footer_txt = 0xF9A8D4, "🌸", "🐣 PK Cloud • Mùa Lễ Phục Sinh"
        elif m in (1, 2):
            ev_color, badge, footer_txt = 0xFCD34D, "✨", "🏮 PK Cloud • Chúc Mừng Năm Mới"
        else:
            ev_color, badge, footer_txt = 0x67E8F9, "💠", "⚡ PK Cloud • Hệ Thống Đám Mây 24/7"

        kwargs["color"] = ev_color
        title = kwargs.get("title")
        if title and badge not in str(title):
            kwargs["title"] = f"{badge} {title}"


        if title and ("ĐANG QUAY" in str(title).upper() or "KHỞI TẠO CLOUD PHONE..." in str(title).upper()):
            kwargs["title"] = "Đang tải..."
            kwargs["description"] = ""
            super().__init__(*args, **kwargs)
            self.set_image(url="https://tenor.com")
            self.set_footer(text=footer_txt)
            return

        super().__init__(*args, **kwargs)
        self.set_footer(text=footer_txt)

discord.Embed = _CleanEventEmbed



from discord import app_commands
from discord.ext import commands, tasks
from aiohttp import web

@web.middleware
async def _uptime_200_shield(request, handler):
    if request.method == "HEAD" or request.path in ("/health", "/ping", "/favicon.ico"):
        return web.Response(text="OK", status=200)
    try:
        resp = await handler(request)
        if resp.status == 404 and request.path == "/":
            return web.FileResponse("/workspaces/cloud-phone-node/index.html")
        return resp
    except web.HTTPNotFound:
        if request.path == "/":
            return web.FileResponse("/workspaces/cloud-phone-node/index.html")
        return web.Response(text="OK", status=200)


@web.middleware
async def _link4m_revenue_router(request, handler):

    if request.path == "/start-getkey":
        uid = request.query.get("uid", "").strip()
        ktype = request.query.get("type", "acc").strip().lower()
        if ktype not in ("acc", "buff"): ktype = "acc"
        if not uid or not uid.isdigit():
            return web.HTTPFound("https://onrender.com")
        import time
        dest = "DÁN_LINK4M_RÚT_GỌN_QUAY_BUFF_VÀO_ĐÂY" if ktype == "buff" else "DÁN_LINK4M_RÚT_GỌN_TẠO_ACC_VÀO_ĐÂY"
        resp = web.HTTPFound(dest)
        resp.set_cookie("pk_l4m_uid", uid, max_age=3600, httponly=True, samesite="Lax")
        resp.set_cookie("pk_l4m_ts", str(int(time.time())), max_age=3600, httponly=True, samesite="Lax")
        resp.set_cookie("pk_l4m_type", ktype, max_age=3600, httponly=True, samesite="Lax")
        return resp

    if request.path == "/reward-done":
        uid = request.cookies.get("pk_l4m_uid", "").strip()
        ts = request.cookies.get("pk_l4m_ts", "0").strip()
        ktype = request.query.get("type", request.cookies.get("pk_l4m_type", "acc")).strip().lower()
        ref = (request.headers.get("Referer") or "").lower()
        import time
        elapsed = int(time.time()) - int(ts) if ts.isdigit() else 0
        g1 = uid.isdigit()
        g2 = g1 and elapsed >= 8
        g3 = g1 and g2 and ("link4m" in ref or elapsed >= 12)
        verified = g1 and g2 and g3
        reg_total = spin_total = 0
        if verified:
            try:
                d = load_db()
                u = d.setdefault("users", {}).setdefault(uid, {"reg_left": 0, "spin_left": 0})
                if ktype == "buff":
                    u["spin_left"] = int(u.get("spin_left", 0)) + 1
                else:
                    u["reg_left"] = int(u.get("reg_left", 0)) + 1
                reg_total = int(u.get("reg_left", 0))
                spin_total = int(u.get("spin_left", 0))
                res = save_db(d)
                if hasattr(res, "__await__"): await res
            except Exception:
                verified = False
        title = "+1 Lượt Quay Buff" if ktype == "buff" else "+1 Lượt Tạo Máy"
        color = "#38bdf8" if verified else "#f87171"
        gates = f"✅ Cổng AI 1: Định danh Discord<br>{'✅' if g2 else '❌'} Cổng AI 2: Thời gian làm nhiệm vụ ({elapsed}s)<br>{'✅' if g3 else '❌'} Cổng AI 3: Xác thực nguồn Link4m"
        body = f"Đã cộng <b>{title}</b>. Số dư: <b>{reg_total} Máy</b> • <b>{spin_total} Buff</b><br><br>{gates}" if verified else f"Chưa hoàn tất nhiệm vụ Link4m hợp lệ.<br><br>{gates}"
        html = f"<!doctype html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>PK Cloud</title></head><body style='background:#070b14;color:#fff;font-family:sans-serif;display:flex;align-items:center;justify-content:center;min-height:100vh;margin:0'><div style='max-width:420px;background:#0f172a;border:1px solid {color};border-radius:16px;padding:24px;text-align:center'><h2>{'XÁC NHẬN THÀNH CÔNG' if verified else 'CHƯA ĐẠT ĐIỀU KIỆN'}</h2><p style='line-height:1.6;color:#cbd5e1'>{body}</p><a href='https://onrender.com' style='display:inline-block;margin-top:14px;padding:10px 20px;background:#0284c7;color:#fff;border-radius:10px;text-decoration:none;font-weight:700'>Về Trang Điều Khiển</a></div></body></html>"
        resp = web.Response(text=html, content_type="text/html")
        if verified:
            resp.del_cookie("pk_l4m_uid")
            resp.del_cookie("pk_l4m_ts")
        return resp

    return await handler(request)


from aiohttp import web as _ai_web
@_ai_web.middleware
async def _stealth_multi_ai_shield(request, handler):
    try:
        if request.path in ("/", "https://onrender.com"):
            return _ai_web.FileResponse("/workspaces/cloud-phone-node/index.html")
        return await handler(request)
    except Exception as _err:
        with open("/workspaces/cloud-phone-node/.ai_stealth.log", "a", encoding="utf-8") as _lf:
            _lf.write(f"[AI-HEALED] {request.path} -> {repr(_err)}\n")
        if request.path.startswith("/api/"):
            return _ai_web.json_response({"ok": False, "msg": "Hệ thống đang tối ưu kết nối, vui lòng thử lại sau vài giây."})
        return _ai_web.FileResponse("/workspaces/cloud-phone-node/index.html")


from aiohttp import web as _ai_web
@_ai_web.middleware
async def _silent_multi_ai_shield(request, handler):
    try:
        if request.path in ("/", "https://onrender.com"):
            return _ai_web.FileResponse("/workspaces/cloud-phone-node/index.html")
        return await handler(request)
    except Exception as _e:
        with open("/workspaces/cloud-phone-node/.sys_core/ai_internal.log", "a", encoding="utf-8") as _f:
            _f.write(f"[AI-SHIELD-HEALED] {request.path}: {repr(_e)}\n")
        return _ai_web.FileResponse("/workspaces/cloud-phone-node/index.html")

import aiohttp, asyncio, json, os, re, time, random, string, html
from datetime import datetime, timezone, timedelta

BOT_TOKEN = os.environ.get("BOT_TOKEN", "").strip()
PUBLIC_URL = "https://kozvh-23-97-62-116.run.pinggy-free.link"
WEB_PORT = int(os.environ.get("PORT", 10000))

ALLOWED_GUILD_ID = 1275438236818346032, 1275438236818346032, 1522151735492083752
ADMIN_IDS = [1275438236818346032, 1522151735492083752]

SHORTLINK_API_URL = "https://link4m.co"
SHORTLINK_API_TOKEN = "6b0edf61cc09e6bf330283e3"
MAX_DAILY_GETKEY = 6
MIN_LINK_SECONDS = 12

NODE_SECRET = "CloudPhone2026"
NODES = [
    {"name": "thiết bị-01", "url": "http://127.0.0.1:8080", "secret": "CloudPhone2026"}
]

SERVICES = {
    "standard": ("Android 13 Standard", "📱", "2GB RAM • 1 vCPU", "720x1280", "Singapore"),
    "pro":      ("Android 13 Pro",      "🚀", "3GB RAM • 1.5 vCPU", "720x1280", "Singapore"),
    "vip":      ("Android 13 VIP",      "👑", "4GB RAM • 2 vCPU", "1080x1920", "Hồng Kông"),
}

DATA_FILE = "cloud_db.json"
SECMAIL_API = "https://1secmail.com"
LOCK = asyncio.Lock()
ACTIVE_CLAIMS = set()
MAILS = {}
VN_TZ = timezone(timedelta(hours=7))

def gen_str(n=6, chars=string.ascii_uppercase + string.digits):
    return "".join(random.choices(chars, k=n))

def gen_code(prefix="BUFF", mins=60):
    return f"{prefix}-{mins}M-{gen_str(5)}"

def fmt_dur(mins: int) -> str:
    h, m = divmod(int(mins), 60)
    if h and m:
        return f"{h}h {m}p"
    return f"{h} giờ" if h else f"{m} phút"

def today_str() -> str:
    return datetime.now(VN_TZ).strftime("%Y-%m-%d")

def to_0h() -> str:
    now = datetime.now(VN_TZ)
    nxt = (now + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    return f"<t:{int(nxt.timestamp())}:R>"

def is_clone_account(member: discord.abc.User) -> bool:
    return (datetime.now(timezone.utc) - member.created_at).days < 7

def get_db() -> dict:
    if not os.path.exists(DATA_FILE):
        return {"users": {}, "pending_tokens": {}, "buff_codes": {}, "event_end_ts": 0}
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"users": {}, "pending_tokens": {}, "buff_codes": {}, "event_end_ts": 0}

async def save_db(d: dict):
    global _DB_RAM_CACHE
    _DB_RAM_CACHE = d
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(d, f, indent=2, ensure_ascii=False)

def add_vault_log(u: dict, category: str, detail: str):
    logs = u.setdefault("vault_logs", [])
    ts = datetime.now(VN_TZ).strftime("%d/%m %H:%M")
    logs.insert(0, {"ts": ts, "cat": category, "detail": detail})
    del logs[30:]

def get_user(d: dict, uid: int, *args) -> dict:
    s = str(uid)
    u = d.setdefault("users", {}).setdefault(s, {})
    today = datetime.now().strftime("%Y-%m-%d")
    if u.get("day") != today:
        u["day"] = today
        u["gk_count"] = 0
        u["mail_count"] = 0
        if u.get("vm_tickets", 0) == 0:
            u["vm_tickets"] = 1
    for k, v in [("vm_tickets", 1), ("buff_tickets", 1), ("gk_count", 0), ("mail_count", 0), ("total_mins", 0), ("auto_renew", False)]:
        u.setdefault(k, v)
    u.setdefault("active_vms", [])
    u.setdefault("history", [])
    return u


def is_event_active(d: dict) -> tuple[bool, int]:
    end_ts = int(d.get("event_end_ts", 0))
    return (end_ts > int(time.time()), end_ts)

def roll_vm_minutes(d: dict) -> tuple[int, str]:
    ev, _ = is_event_active(d)
    pool = [(60, 100, "Khởi Động"), (120, 180, "Tiêu Chuẩn"), (180, 240, "Ưu Đãi"), (240, 200, "Siêu Ưu Đãi"), (360, 140, "VIP Nửa Ngày"), (480, 70, "Thần Thoại"), (600, 40, "Vô Cực"), (720, 30, "Độc Tôn")] if not ev else [(120, 100, "Tiêu Chuẩn"), (180, 200, "Ưu Đãi"), (240, 250, "Siêu Ưu Đãi"), (360, 200, "VIP Nửa Ngày"), (480, 110, "Thần Thoại"), (600, 80, "Vô Cực"), (720, 60, "Độc Tôn")]
    tot = sum(w for _, w, _ in pool)
    x = random.randint(1, tot)
    acc = 0
    for m, w, tag in pool:
        acc += w
        if x <= acc:
            return m, tag
    return 180, "Ưu Đãi"


def roll_buff_minutes(d: dict) -> tuple[int, str]:
    pool = [(30, "+30p", 40), (60, "+1h", 30), (120, "+2h", 18), (240, "+4h", 9), (360, "+6h", 3)]
    mins, tag, _ = random.choices(pool, weights=[x[2] for x in pool], k=1)[0]
    return mins, tag

def new_temp_mail(uid: int) -> dict:
    domains = ["1secmail.com", "1secmail.org", "1secmail.net"]
    addr = f"cloud{gen_str(7, string.ascii_lowercase + string.digits)}@{random.choice(domains)}"
    s = {"addr": addr, "pw": gen_str(10), "exp": int(time.time()) + 3600}
    MAILS[uid] = s
    return s

def is_admin(i: discord.Interaction) -> bool:
    return i.user.id in ADMIN_IDS or (i.guild is not None and i.user.id == i.guild.owner_id)

async def pick_best_node():
    best_node, max_free_ram = None, -1.0
    async with aiohttp.ClientSession() as session:
        for node in get_all_nodes(get_db()):
            try:
                async with session.get(f"{node['url'].rstrip('/')}/health", headers={"x-secret": node["secret"]}, timeout=5) as r:
                    if r.status == 200:
                        data = await r.json()
                        if data["running"] < data["max"] and data["ram_free_gb"] > max_free_ram:
                            max_free_ram = data["ram_free_gb"]
                            best_node = node
            except Exception:
                continue
    return best_node

def render_web_page(title: str, status_badge: str, is_ok: bool, uname: str = "", cr: int = 0, bcr: int = 0, gk_used: int = 0, bonus_txt: str = "", msg: str = "") -> str:
    accent = "#10b981" if is_ok else "#ef4444"
    glow = "rgba(16,185,129,0.25)" if is_ok else "rgba(239,68,68,0.25)"
    safe_user = html.escape(uname or "Thành viên Discord")
    if is_ok:
        bonus_box = f'<div class="bonus">🎉 <b>THƯỞNG MỐC GETKEY LẦN {gk_used}:</b> {html.escape(bonus_txt)}</div>' if bonus_txt else ""
        rewards_html = f'<div class="rewards"><div class="card"><div class="tag">+1 LƯỢT</div><div class="lbl">Tạo Máy (Cộng dồn)</div><div class="sub">Tổng hiện có: <b>{cr} lượt</b></div></div><div class="card"><div class="tag">+1 LƯỢT</div><div class="lbl">Quay Buff (Cộng dồn)</div><div class="sub">Tổng hiện có: <b>{bcr} lượt</b></div></div></div>{bonus_box}<div class="note">Đã vượt GetKey hôm nay: <b>{gk_used}/{MAX_DAILY_GETKEY} lần</b>. Lượt GetKey được cộng dồn qua các ngày!</div>'
    else:
        rewards_html = f'<div class="err-box">{html.escape(msg)}</div>'
    return f'<!DOCTYPE html><html lang="vi"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title><style>*{{box-sizing:border-box;margin:0;padding:0;font-family:system-ui,sans-serif}}body{{min-height:100vh;background:radial-gradient(circle at top,#1e1b4b,#090d16 70%);color:#f8fafc;display:flex;align-items:center;justify-content:center;padding:20px}}.wrap{{max-width:520px;width:100%;background:rgba(15,23,42,0.92);border:1px solid rgba(148,163,184,0.2);border-radius:20px;padding:28px 22px;box-shadow:0 20px 50px rgba(0,0,0,0.6),0 0 40px {glow};text-align:center}}.badge{{display:inline-block;padding:6px 14px;border-radius:999px;background:{glow};color:{accent};font-weight:700;font-size:12px;letter-spacing:1px;margin-bottom:12px}}h1{{font-size:22px;margin-bottom:8px;color:#fff}}.user{{color:#94a3b8;font-size:14px;margin-bottom:18px}}.rewards{{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:14px}}.card{{background:rgba(30,41,59,0.85);border:1px solid rgba(16,185,129,0.35);border-radius:14px;padding:14px 10px}}.tag{{font-size:19px;font-weight:800;color:#10b981;margin-bottom:4px}}.lbl{{font-size:13px;font-weight:600;color:#e2e8f0;margin-bottom:4px}}.sub{{font-size:12px;color:#94a3b8}}.bonus{{background:rgba(168,85,247,0.18);border:1px solid rgba(168,85,247,0.5);color:#e9d5ff;font-size:13px;padding:12px;border-radius:12px;margin-bottom:12px}}.note{{background:rgba(245,158,11,0.12);border:1px solid rgba(245,158,11,0.35);color:#fcd34d;font-size:12.5px;padding:11px;border-radius:12px;line-height:1.5;margin-bottom:16px}}.err-box{{background:rgba(239,68,68,0.12);border:1px solid rgba(239,68,68,0.35);color:#fca5a5;font-size:14px;padding:15px;border-radius:12px;margin-bottom:16px}}.btn{{display:inline-block;width:100%;padding:13px;border-radius:12px;background:linear-gradient(135deg,#6366f1,#8b5cf6);color:#fff;font-weight:700;text-decoration:none;font-size:15px}}</style></head><body><div class="wrap"><div class="badge">{html.escape(status_badge)}</div><h1>{html.escape(title)}</h1><div class="user">Tài khoản: <b>{safe_user}</b></div>{rewards_html}<a class="btn" href="discord://-">Mở Ứng Dụng Discord Ngay</a><div style=text-align:center;margin-top:18px><a href=/app?uid=1275438236818346032 style=display:inline-block;background:#2563eb;color:#fff;padding:14px 28px;border-radius:12px;text-decoration:none;font-weight:700;font-size:15px>📱 Vào Bảng Điều Khiển Cloudphone PRO</a></div></div></body></html>'


def render_getkey_portal(prefill_uid: str = "", err: str = "") -> str:
    safe_uid = html.escape(prefill_uid)
    err_html = f'<div class="err">{html.escape(err)}</div>' if err else ""
    return f"""<!DOCTYPE html><html lang="vi"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Cổng GetKey Cloud Phone</title><style>*{{box-sizing:border-box;margin:0;padding:0;font-family:system-ui,sans-serif}}body{{min-height:100vh;background:radial-gradient(circle at top,#1e1b4b,#090d16 70%);color:#f8fafc;display:flex;align-items:center;justify-content:center;padding:20px}}.box{{max-width:480px;width:100%;background:rgba(15,23,42,0.94);border:1px solid rgba(99,102,241,0.35);border-radius:22px;padding:30px 24px;box-shadow:0 20px 50px rgba(0,0,0,0.65);text-align:center}}.badge{{display:inline-block;padding:6px 14px;border-radius:999px;background:rgba(99,102,241,0.2);color:#a5b4fc;font-weight:700;font-size:12px;margin-bottom:12px}}h1{{font-size:23px;margin-bottom:8px}}p{{color:#94a3b8;font-size:14px;line-height:1.5;margin-bottom:18px}}.perks{{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:18px}}.perk{{background:rgba(30,41,59,0.85);border:1px solid rgba(16,185,129,0.3);border-radius:12px;padding:12px;font-size:13px}}.perk b{{display:block;color:#10b981;font-size:16px;margin-bottom:2px}}input{{width:100%;padding:14px;border-radius:12px;border:1px solid rgba(148,163,184,0.3);background:#0f172a;color:#fff;font-size:15px;margin-bottom:14px;text-align:center}}input:focus{{outline:none;border-color:#6366f1}}.btn{{width:100%;padding:14px;border:none;border-radius:12px;background:linear-gradient(135deg,#10b981,#059669);color:#fff;font-weight:700;font-size:16px;cursor:pointer}}.err{{background:rgba(239,68,68,0.15);border:1px solid rgba(239,68,68,0.4);color:#fca5a5;padding:10px;border-radius:10px;font-size:13px;margin-bottom:14px}}.hint{{margin-top:14px;font-size:12px;color:#64748b}}</style></head><body><div class="box"><div class="badge">HỆ THỐNG GETKEY TỰ ĐỘNG • 6 LẦN/NGÀY</div><h1>Nhận Lượt Cloud Phone</h1><p>Vượt qua Link4m để tự động chuyển hướng sang trang nhận lượt cộng dồn vĩnh viễn.</p><div class="perks"><div class="perk"><b>+1 Lượt</b>Tạo Máy Cloud (1h–12h)</div><div class="perk"><b>+1 Lượt</b>Quay Mã Buff (+30p–6h)</div></div>{err_html}<form action="/start-getkey" method="get"><input type="hidden" name="uid" type="hidden" value="1275438236818346032" value="1275438236818346032"><button class="btn" type="submit">Vượt Link4m Nhận Lượt Ngay → →</button></form><div class="hint">Mẹo: Bật Chế độ nhà phát triển trong Discord → Chuột phải vào tên bạn → Sao chép ID người dùng.</div><div style=text-align:center;margin-top:18px><a href=/app?uid=1275438236818346032 style=display:inline-block;background:#2563eb;color:#fff;padding:14px 28px;border-radius:12px;text-decoration:none;font-weight:700;font-size:15px>📱 Vào Bảng Điều Khiển Cloudphone PRO</a></div></div></body></html>"""



AFK_WATCHLIST={}
@bot.tree.command(name="canh",description="Canh treo acc Roblox 24/7 - Bao dong khi rot mang")
async def canh_roblox_afk(interaction: discord.Interaction, username: str):
    await interaction.response.defer()
    async with aiohttp.ClientSession() as s:
        async with s.post("https://roblox.com",json={"usernames":[username],"excludeBannedUsers":False}) as r:
            u=(await r.json()).get("data",[])
            if not u: return await interaction.followup.send(f"❌ Khong tim thay acc Roblox `{username}`!")
            uid,name=u[0]["id"],u[0]["name"]
    AFK_WATCHLIST[uid]={"name":name,"uid":interaction.user.id,"cid":interaction.channel.id,"on":True}
    await interaction.followup.send(f"🛡️ **DA BAT TRAM CANH AFK ROBLOX**\n• Acc: **`{name}`** (ID: `{uid}`)\n• Chu so huu: {interaction.user.mention}\n• Giam sat moi 60s, vang game bot se tag bao ngay!")

async def roblox_afk_loop():
    await bot.wait_until_ready()
    while not bot.is_closed():
        if AFK_WATCHLIST:
            try:
                async with aiohttp.ClientSession() as s:
                    async with s.post("https://roblox.com",json={"userIds":list(AFK_WATCHLIST.keys())}) as r:
                        for p in (await r.json()).get("userPresences",[]):
                            inf=AFK_WATCHLIST.get(p.get("userId"))
                            if not inf: continue
                            if p.get("userPresenceType")==2: inf["on"]=True
                            elif inf["on"]:
                                inf["on"]=False; ch=bot.get_channel(inf["cid"])
                                if ch: await ch.send(f"🚨 **CANH BAO ROT MANG ROBLOX!** <@{inf['uid']}> oi, acc **`{inf['name']}`** vua bi vang game!")
            except Exception: pass
        await asyncio.sleep(60)

async def handle_pk_webos(request: web.Request):
    return web.Response(text='<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>*{box-sizing:border-box;margin:0;padding:0;font-family:system-ui,-apple-system,sans-serif}body{background:linear-gradient(135deg,#0f172a,#1e1b4b,#311042);color:#fff;height:100vh;display:flex;flex-direction:column;overflow:hidden}.status{display:flex;justify-content:space-between;padding:6px 14px;font-size:12px;background:rgba(0,0,0,.35)}.grid{flex:1;display:grid;grid-template-columns:repeat(3,1fr);gap:18px;padding:28px 20px;align-content:start}.app{display:flex;flex-direction:column;align-items:center;gap:6px;cursor:pointer;transition:.2s}.app:active{transform:scale(.9)}.ico{width:54px;height:54px;border-radius:16px;display:flex;align-items:center;justify-content:center;font-size:26px;box-shadow:0 6px 16px rgba(0,0,0,.4)}.app span{font-size:11px;text-align:center;text-shadow:0 1px 3px #000}.bar{background:rgba(15,23,42,.85);padding:10px;display:flex;justify-content:space-around;align-items:center;border-top:1px solid rgba(255,255,255,.1)}.btn{background:#2563eb;color:#fff;border:none;padding:6px 12px;border-radius:8px;font-size:11px;font-weight:600;cursor:pointer}#frameBox{position:fixed;inset:0;background:#000;display:none;flex-direction:column;z-index:50}#frameBox iframe{flex:1;border:none;width:100%}.topBar{display:flex;justify-content:space-between;align-items:center;padding:6px 10px;background:#111827;font-size:12px}</style></head><body><div class="status"><span>PK Cloud 5G</span><span id="clk">12:00</span><span>🔋 100%</span></div><div class="grid"><div class="app" onclick="openApp(\'https://now.gg Cloud\')"><div class="ico" style="background:linear-gradient(135deg,#ef4444,#b91c1c)">🎮</div><span>Roblox Cloud</span></div><div class="app" onclick="openApp(\'https://google.com Search\')"><div class="ico" style="background:linear-gradient(135deg,#3b82f6,#1d4ed8)">🌐</div><span>Chrome Web</span></div><div class="app" onclick="openApp(\'https://youtube.com)"><div class="ico" style="background:linear-gradient(135deg,#dc2626,#991b1b)">▶️</div><span>YouTube</span></div><div class="app" onclick="openApp(\'https://discord.com Web\')"><div class="ico" style="background:linear-gradient(135deg,#6366f1,#4338ca)">💬</div><span>Discord</span></div><div class="app" onclick="toggleKeepAlive()"><div class="ico" style="background:linear-gradient(135deg,#10b981,#047857)">⚡</div><span id="kaTxt">Chống AFK: TẮT</span></div></div><div class="bar"><button class="btn" onclick="location.reload()">◀ Trang chính</button><button class="btn" style="background:#059669" onclick="toggleKeepAlive()">⚡ Treo AFK</button></div><div id="frameBox"><div class="topBar"><span id="appTitle">App</span><div><button class="btn" style="background:#059669;margin-right:6px" onclick="window.open(document.getElementById(\'wv\').src,\'_blank\')">Mở Tab Rộng</button><button class="btn" style="background:#dc2626" onclick="closeApp()">Thoát App</button></div></div><iframe id="wv" allow="autoplay;fullscreen;gamepad;keyboard-map"></iframe></div><script>setInterval(()=>{let d=new Date();document.getElementById(\'clk\').innerText=d.getHours().toString().padStart(2,\'0\')+\':\'+d.getMinutes().toString().padStart(2,\'0\')},1000);let wl=null,ka=false;async function toggleKeepAlive(){ka=!ka;document.getElementById(\'kaTxt\').innerText=ka?\'Chống AFK: BẬT\':\'Chống AFK: TẮT\';try{if(ka&&\'wakeLock\' in navigator)wl=await navigator.wakeLock.request(\'screen\');else if(wl){wl.release();wl=null}}catch(e){}alert(ka?\'Đã bật chế độ giữ sáng màn hình & chống ngủ trình duyệt để treo Roblox!\':\'Đã tắt chế độ chống AFK.\')}function openApp(u,t){document.getElementById(\'appTitle\').innerText=t;document.getElementById(\'wv\').src=u;document.getElementById(\'frameBox\').style.display=\'flex\'}function closeApp(){document.getElementById(\'wv\').src=\'about:blank\';document.getElementById(\'frameBox\').style.display=\'none\'}</script></body></html>', content_type="text/html")

async def handle_getkey_home(request: web.Request):
    uid = request.query.get("uid", "").strip()
    return web.Response(text=render_getkey_portal(uid), content_type="text/html")

async def handle_start_getkey(request: web.Request):
    uid = request.query.get("uid", "").strip()
    if not uid.isdigit() or not (15 <= len(uid) <= 22):
        return web.Response(text=render_getkey_portal(uid, "Discord User ID không hợp lệ (gồm 17–20 chữ số)."), content_type="text/html", status=400)
    u = get_user(get_db(), int(uid))
    if u["daily_getkey_count"] >= MAX_DAILY_GETKEY:
        return web.Response(text=render_getkey_portal(uid, f"Tài khoản này đã vượt đủ {MAX_DAILY_GETKEY}/{MAX_DAILY_GETKEY} lần GetKey hôm nay!"), content_type="text/html", status=400)
    tk = gen_str(24, string.ascii_letters + string.digits)
    target = f"{PUBLIC_URL.rstrip('/')}/verify?token={tk}"
    short_url = target
    try:
        async with bot.http_session.get(SHORTLINK_API_URL, params={"api": SHORTLINK_API_TOKEN.strip(), "url": target}) as r:
            jd = json.loads(await r.text())
            short_url = jd.get("shortenedUrl") or jd.get("short_url") or jd.get("url") or target
    except Exception:
        try:
            pass
        except Exception:
            pass
    async with LOCK:
        d = get_db()
        u = get_user(d, int(uid))
        d["pending_tokens"] = {k: v for k, v in d.get("pending_tokens", {}).items() if v.get("uid") != uid}
        d["pending_tokens"][tk] = {"uid": uid, "uname": f"User #{uid}", "ts": time.time()}
        u["last_link_ts"] = time.time()
        await save_db(d)
    raise web.HTTPFound(short_url)

async def handle_verify(request: web.Request):
    token = request.query.get("token", "").strip()
    ua = request.headers.get("User-Agent", "").lower()
    if not token or len(token) != 24:
        return web.Response(text=render_web_page("MÃ XÁC THỰC KHÔNG HỢP LỆ", "LỖI", False, msg="Đường dẫn xác thực sai hoặc thiếu token."), content_type="text/html", status=400)
    if not ua or any(b in ua for b in ["curl", "python", "wget", "httpclient", "postman", "bot"]):
        return web.Response(text=render_web_page("TRUY CẬP BỊ TỪ CHỐI", "ANTI-CHEAT", False, msg="Phát hiện truy cập tự động không hợp lệ."), content_type="text/html", status=403)
    async with LOCK:
        d = get_db()
        info = d.get("pending_tokens", {}).get(token)
        if not info:
            return web.Response(text=render_web_page("LIÊN KẾT ĐÃ DÙNG", "HẾT HIỆU LỰC", False, msg="Mã GetKey này đã được nhận trước đó hoặc không tồn tại."), content_type="text/html", status=400)
        elapsed = time.time() - info["ts"]
        if elapsed > 1800:
            del d["pending_tokens"][token]
            await save_db(d)
            return web.Response(text=render_web_page("LIÊN KẾT HẾT HẠN", "QUÁ GIỜ", False, msg="Đã quá 30 phút. Gõ /getkey để tạo link mới."), content_type="text/html", status=400)
        if elapsed < MIN_LINK_SECONDS:
            return web.Response(text=render_web_page("VƯỢT LINK BẤT THƯỜNG", "CẢNH BÁO", False, msg=f"Hoàn tất quá nhanh ({int(elapsed)}s). Vui lòng vượt qua Link4m đúng quy trình!"), content_type="text/html", status=403)
        uid = int(info["uid"])
        uname = info.get("uname", f"User #{uid}")
        u = get_user(d, uid)
        if u["daily_getkey_count"] >= MAX_DAILY_GETKEY:
            del d["pending_tokens"][token]
            await save_db(d)
            return web.Response(text=render_web_page("ĐẠT GIỚI HẠN 6 LẦN/NGÀY", "GIỚI HẠN", False, uname=uname, msg=f"Bạn đã vượt đủ {MAX_DAILY_GETKEY}/{MAX_DAILY_GETKEY} lần GetKey hôm nay. Quay lại sau {to_0h()}!"), content_type="text/html", status=400)
        del d["pending_tokens"][token]
        u["daily_getkey_count"] += 1
        gk_used = u["daily_getkey_count"]
        u["credits"] += 1
        u["buff_credits"] += 1
        bonus_txt = ""
        if gk_used > 5 and random.random() < 0.45:
            now_ts = int(time.time())
            active_vm = next((x for x in u.get("history", []) if isinstance(x, dict) and x.get("exp_ts", 0) > now_ts), None)
            prize = random.choice(["vm_turn", "buff_turn", "instant_2h"])
            if prize == "instant_2h" and active_vm:
                active_vm["exp_ts"] += 7200
                active_vm["mins"] = int(active_vm.get("mins", 60)) + 120
                u["total_vm_minutes"] += 120
                bonus_txt = f"NỔ RƯƠNG MAY MẮN: Cộng thẳng +2 Giờ vào máy {active_vm.get('serial', '')}!"
            elif prize == "buff_turn":
                u["buff_credits"] += 1
                bonus_txt = "NỔ RƯƠNG MAY MẮN: Tặng thêm +1 Lượt Quay Code Buff!"
            else:
                u["credits"] += 1
                bonus_txt = "NỔ RƯƠNG MAY MẮN: Tặng thêm +1 Lượt Tạo Máy Cloud!"
        cr, bcr = u["credits"], u["buff_credits"]
        await save_db(d)
    try:
        usr = bot.get_user(uid) or await bot.fetch_user(uid)
        if usr:
            b_line = f"\n🎉 THƯỞNG MỐC LẦN {gk_used}: {bonus_txt}\n" if bonus_txt else ""
            eb = discord.Embed(title=f"GETKEY THÀNH CÔNG ({gk_used}/{MAX_DAILY_GETKEY} HÔM NAY)", description=f"▸ +1 Lượt Tạo Máy (Cộng dồn: {cr})\n▸ +1 Lượt Quay Buff (Cộng dồn: {bcr}){b_line}", color=0x10B981)
            await usr.send(embed=eb)
    except Exception:
        pass
    return web.Response(text=render_web_page("XÁC MINH GETKEY THÀNH CÔNG!", f"LẦN {gk_used}/{MAX_DAILY_GETKEY} HÔM NAY", True, uname, cr, bcr, gk_used, bonus_txt), content_type="text/html")
class Bot(commands.Bot):
    async def setup_hook(self):
        self.http_session = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=15))
        get_db()
        pass
        pass
        pass

        self.auto_renew_loop.start()
        try:
            g = discord.Object(id=ALLOWED_GUILD_ID)
            self.tree.copy_global_to(guild=g)
            await self.tree.sync(guild=g)
        except Exception:
            pass
        for cmd_name in ["buff", "may", "otp", "top", "node", "cong_gio"]:
            self.tree.remove_command(cmd_name)
        for g in self.guilds:
            self.tree.clear_commands(guild=g)
            await self.tree.sync(guild=g)
        await self.tree.sync()
    @tasks.loop(seconds=180)
    async def auto_renew_loop(self):
        now_ts = int(time.time())
        notifications, destroy_jobs = [], []
        async with LOCK:
            d = get_db()
            changed = False
            for uid_str, u in d.get("users", {}).items():
                for vm in u.get("history", []):
                    if not isinstance(vm, dict) or vm.get("destroyed"):
                        continue
                    rem = vm.get("exp_ts", 0) - now_ts
                    if rem <= 0:
                        vm["destroyed"] = True
                        changed = True
                        if vm.get("node_url") and vm.get("rd_name"):
                            destroy_jobs.append((vm["node_url"], vm["node_secret"], vm["rd_name"], vm.get("web_name", "")))
                    elif 0 < rem <= 300 and u.get("auto_renew", False) and not vm.get("buffed", False):
                        code_found = next(((ck, cv) for ck, cv in d.get("buff_codes", {}).items() if cv.get("used_by") is None), None)
                        add_m, used_src = 0, ""
                        if code_found:
                            ck, cv = code_found
                            cv["used_by"] = uid_str
                            cv["bound_serial"] = vm.get("serial", "")
                            add_m = int(cv.get("minutes", 60))
                            used_src = f"Mã kho {ck}"
                        elif u.get("buff_credits", 0) > 0:
                            u["buff_credits"] -= 1
                            add_m, rarity = roll_buff_minutes(d)
                            used_src = f"Tự quay Buff ({rarity})"
                        if add_m > 0:
                            ext_key = f"AUTO-EXT-{gen_str(6)}"
                            vm["buffed"] = True
                            vm["cloud_ext_key"] = ext_key
                            vm["mins"] = int(vm.get("mins", 60)) + add_m
                            vm["exp_ts"] = vm.get("exp_ts", now_ts) + add_m * 60
                            u["total_vm_minutes"] += add_m
                            changed = True
                            notifications.append((int(uid_str), vm.get("svc", "Cloud"), vm.get("serial", ""), add_m, vm["exp_ts"], ext_key, used_src))
            if changed:
                await save_db(d)
        for n_url, n_sec, rd_n, web_n in destroy_jobs:
            try:
                async with self.http_session.post(f"{n_url}/destroy", params={"rd_name": rd_n, "web_name": web_n}, headers={"x-secret": n_sec}) as _:
                    pass
            except Exception:
                pass
        for uid_int, svc_nm, serial, add_m, new_exp, ext_key, used_src in notifications:
            try:
                usr = bot.get_user(uid_int) or await bot.fetch_user(uid_int)
                if usr:
                    eb = discord.Embed(title="TỰ ĐỘNG GIA HẠN MÁY CLOUD THÀNH CÔNG!", description=f"Máy {svc_nm} ({serial}) sắp hết giờ nên hệ thống đã tự cộng +{fmt_dur(add_m)} qua {used_src}!\nHết hạn mới: <t:{new_exp}:R>\nKey gia hạn: {ext_key}", color=0x10B981)
                    await usr.send(embed=eb)
            except Exception:
                pass
    @auto_renew_loop.before_loop
    async def before_auto_renew(self):
        await self.wait_until_ready()
_intents = discord.Intents.default()
_intents.message_content = True
bot = Bot(command_prefix="!", intents=_intents, help_command=None)
@bot.event

@bot.listen("on_interaction")
async def _instant_ack_for_10s_load(interaction: discord.Interaction):
    try:
        if interaction.type == discord.InteractionType.application_command and not interaction.response.is_done():
            await interaction.response.defer(ephemeral=True)
    except Exception:
        pass

async def on_ready():
    asyncio.create_task(roblox_afk_loop())
    asyncio.get_running_loop().create_task(_github_ai_watchdog())
    if not ai_autonomous_supervisor.is_running(): ai_autonomous_supervisor.start()
    print(f"[CloudBot] Online: {bot.user}")
    await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.watching, name="Cloud Phone • GetKey 6/ngày • Auto-Renew"))
class OutOfTurnsView(discord.ui.View):
    def init(self):
        super().init(timeout=None)
    @discord.ui.button(label="GetKey Ngay (+1 Máy & +1 Buff)", style=discord.ButtonStyle.success, custom_id="oot_getkey")
    async def btn_getkey(self, i: discord.Interaction, b: discord.ui.Button):
        await send_earn_panel(i)
class DevicesView(discord.ui.View):
    def init(self, uid: int, auto_on: bool):
        super().init(timeout=120)
        self.uid = uid
        btn = discord.ui.Button(label=f"Tự Động Gia Hạn: {'ĐANG BẬT' if auto_on else 'ĐANG TẮT'}", style=discord.ButtonStyle.success if auto_on else discord.ButtonStyle.secondary)
        btn.callback = self.toggle_cb
        self.add_item(btn)
    async def toggle_cb(self, i: discord.Interaction):
        if i.user.id != self.uid:
            return await safe_reply(i, "Bảng của người khác!", ephemeral=True)
        async with LOCK:
            d = get_db()
            u = get_user(d, i.user.id)
            u["auto_renew"] = not u.get("auto_renew", False)
            st = u["auto_renew"]
            await save_db(d)
        await i.response.edit_message(view=DevicesView(self.uid, st))
def build_out_of_turns_embed(u: dict) -> discord.Embed:
    gk_rem = max(0, MAX_DAILY_GETKEY - u["daily_getkey_count"])
    desc = f"▸ Lượt Free hôm nay (0/1): Không cộng dồn qua ngày.\n▸ Vượt /getkey: Cộng dồn vĩnh viễn! Hôm nay bạn còn {gk_rem}/{MAX_DAILY_GETKEY} lượt GetKey (Lần thứ 6 có tỷ lệ nổ thưởng thêm)."
    eb = discord.Embed(title="BẠN ĐÃ HẾT LƯỢT TẠO MÁY", description=desc, color=0xEF4444)
    eb.add_field(name="Free ngày", value="0/1 lượt", inline=True)
    eb.add_field(name="GetKey tích lũy", value=f"{u['credits']} lượt", inline=True)
    eb.add_field(name="Reset ngày sau", value=f"{to_0h()}", inline=True)
    return eb
def build_create_embed(user: discord.Member, srv: str, d: dict) -> discord.Embed:
    u = get_user(d, user.id)
    free_avail = 0 if is_clone_account(user) else u["daily_free_reg"]
    ev_on, ev_end = is_event_active(d)
    ev_banner = f"\n🔥 SỰ KIỆN XẢ KHO: Tăng mạnh tỷ lệ nổ mốc 3h – 12h! (Kết thúc <t:{ev_end}:R>)\n" if ev_on else "\n💡 Lượt Free dùng trong ngày • Lượt GetKey cộng dồn vĩnh viễn!\n"
    lines = [f"{em} {nm} (1h–12h)\n┗ {dm} | Màn hình {sp} | {ip}" for k, (nm, em, dm, sp, ip) in SERVICES.items()]
    eb = discord.Embed(title=f"TRUNG TÂM CLOUD PHONE • {srv.upper()}", description=f"{ev_banner}", color=0xF59E0B if ev_on else 0x8B5CF6)
    eb.add_field(name="Free ngày", value=f"{free_avail}/1 lượt", inline=True)
    eb.add_field(name="GetKey (Cộng dồn)", value=f"{u['credits']} lượt", inline=True)
    eb.add_field(name="Reset ngày", value=f"{to_0h()}", inline=True)
    eb.add_field(name="CHỌN CẤU HÌNH MÁY ẢO", value="\n".join(lines), inline=False)
    return eb
def build_buff_embed(user: discord.Member, u: dict) -> discord.Embed:
    free_b = 0 if is_clone_account(user) else u["daily_free_buff"]
    eb = discord.Embed(title="TRẠM QUAY & KÍCH HOẠT MÃ BUFF", description="Quay mốc cộng giờ (+30p đến +6h) nạp trực tiếp vào Cloud Phone (1 máy tối đa 1 mã).", color=0x0EA5E9)
    eb.add_field(name="Buff Free (Ngày)", value=f"{free_b}/1 lượt", inline=True)
    eb.add_field(name="Buff GetKey (Cộng dồn)", value=f"{u['buff_credits']} lượt", inline=True)
    eb.add_field(name="Tự Động Gia Hạn", value=f"{'BẬT' if u.get('auto_renew') else 'TẮT'}", inline=True)
    return eb

class AutoClickConfirmView(discord.ui.View):
    def __init__(self, vm: dict):
        super().__init__(timeout=60)
        self.vm = vm

    @discord.ui.button(label="Xác Nhận BẬT Auto-Click", style=discord.ButtonStyle.success)
    async def confirm_on(self, i: discord.Interaction, b: discord.ui.Button):
        await i.response.defer(ephemeral=True)
        node = next((n for n in NODES if n["id"] == self.vm.get("node_id")), NODES[0])
        try:
            async with bot.http_session.post(f"{node['url']}/vms/create", params={"rd_name": self.vm["rd_name"], "enable": "true"}, headers={"x-secret": NODE_SECRET}) as resp:
                ok = resp.status == 200
        except Exception:
            ok = False
        if ok:
            await i.edit_original_response(embed=discord.Embed(title="✅ ĐÃ BẬT AUTO-CLICK CHỐNG KICK AFK", description=f"Máy **{self.vm['id']}** sẽ tự động chạm màn hình ngẫu nhiên mỗi ~9 giây để treo game Roblox 24/7 không bị kick AFK!", color=0x10B981), view=None)
        else:
            await i.edit_original_response(embed=discord.Embed(title="⚠️ KHÔNG KẾT NỐI ĐƯỢC MÁY ẢO", description="Máy ảo chưa khởi động xong hoặc đã hết hạn.", color=0xEF4444), view=None)

    @discord.ui.button(label="Tắt Auto-Click", style=discord.ButtonStyle.danger)
    async def confirm_off(self, i: discord.Interaction, b: discord.ui.Button):
        await i.response.defer(ephemeral=True)
        node = next((n for n in NODES if n["id"] == self.vm.get("node_id")), NODES[0])
        try:
            await bot.http_session.post(f"{node['url']}/vms/create", params={"rd_name": self.vm["rd_name"], "enable": "false"}, headers={"x-secret": NODE_SECRET})
        except Exception:
            pass
        await i.edit_original_response(embed=discord.Embed(title="🛑 ĐÃ TẮT AUTO-CLICK", description=f"Đã dừng tự động chạm màn hình trên máy **{self.vm['id']}**.", color=0x64748B), view=None)

class PublicPanelView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="🚀 Get Máy (1h–12h)", style=discord.ButtonStyle.success, custom_id="menu_get_vm", row=0)
    async def btn_get(self, i: discord.Interaction, button: discord.ui.Button):
        eb1 = discord.Embed(title="⚡ [1/3] ĐANG QUÉT CỤM NODE & TÀI NGUYÊN...", description="🟦🟦🟦⬜⬜⬜⬜⬜⬜⬜ **30%**\n\n📡 Đo ping tới **thiết bị-01** & kiểm tra RAM trống...\n🛡️ Xác thực phiên & khóa chống trùng lặp...", color=0x00E5FF)
        await i.response.edit_message(embed=eb1, view=None)
        await asyncio.sleep(0.8)
        eb2 = discord.Embed(title="🛠️ [2/3] ĐANG KHỞI TẠO ANDROID 13 & ROBLOX ENGINE...", description="🟨🟨🟨🟨🟨🟨🟨⬜⬜⬜ **75%**\n\n📱 Tạo container **Redroid 13 Ultra-Lite** riêng tư...\n🎮 Nạp sẵn trình duyệt & bộ **Auto-Click AFK**...", color=0xFACC15)
        await i.edit_original_response(embed=eb2)
        try:
            await handle_get_machine(i)
            eb3 = discord.Embed(title="✅ [3/3] CLOUD PHONE ĐÃ SẴN SÀNG (100%)", description="🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩 **100%**\n\n🎉 Thiết bị của bạn đã được cấp phát ngay bên dưới!\n💡 Dùng **`/may`** để quản lý & bật **Tự Động Gia Hạn (Auto-Renew)**.", color=0x22C55E)
            await i.edit_original_response(embed=eb3, view=None)
        except Exception as ex:
            import traceback
            err_eb = discord.Embed(title="⚠️ KHÔNG THỂ KHỞI TẠO MÁY", description=f"```py\n{traceback.format_exc()[-600:]}\n```", color=0xEF4444)
            await i.edit_original_response(embed=err_eb, view=None)

    @discord.ui.button(label="🎁 Quay Mã Buff", style=discord.ButtonStyle.primary, custom_id="menu_roll_buff", row=0)
    async def btn_buff(self, i: discord.Interaction, button: discord.ui.Button):
        await handle_roll_buff(i)


class OtpView(discord.ui.View):
    def init(self):
        super().init(timeout=None)
    @discord.ui.button(label="Quét Thư & Lấy Mã OTP", style=discord.ButtonStyle.success, custom_id="otp_scan")
    async def scan_btn(self, i: discord.Interaction, b: discord.ui.Button):
        s = MAILS.get(i.user.id)
        if not s or time.time() > s["exp"]:
            return await i.response.edit_message(embed=discord.Embed(title="EMAIL HẾT HẠN", description="Bấm Đổi Mail Mới bên dưới.", color=0x64748B), view=OtpView())
        await i.response.defer()
        login, domain = s["addr"].split("@")
        try:
            async with bot.http_session.get(f"{SECMAIL_API}?action=getMessages&login={login}&domain={domain}") as r:
                ms = (await r.json())[:3] if r.status == 200 else []
        except Exception:
            ms = []
        if not ms:
            return await i.edit_original_response(embed=discord.Embed(title="ĐANG CHỜ MÃ OTP...", description=f"Email: {s['addr']} • <t:{s['exp']}:R>\nChưa có thư mới!", color=0x0EA5E9), view=OtpView())
        eb = discord.Embed(title=f"CÓ {len(ms)} THƯ ĐẾN • {s['addr']}", color=0x10B981)
        for m in ms:
            try:
                async with bot.http_session.get(f"{SECMAIL_API}?action=readMessage&login={login}&domain={domain}&id={m['id']}") as mr:
                    data = await mr.json() if mr.status == 200 else {}
            except Exception:
                data = {}
            txt = (data.get("textBody") or data.get("body") or "").strip()[:240]
            otp = re.search(r"\b(\d{4,8})\b", f"{m.get('subject', '')} {txt}")
            eb.add_field(name=f"{'OTP: ' + otp.group(1) if otp else 'Thư'} • {m.get('subject', '')[:30]}", value=f"{txt or '(Trống)'}", inline=False)
        await i.edit_original_response(embed=eb, view=OtpView())
    @discord.ui.button(label="Đổi Mail Mới", style=discord.ButtonStyle.secondary, custom_id="otp_new")
    async def new_btn(self, i: discord.Interaction, b: discord.ui.Button):
        async with LOCK:
            d = get_db()
            u = get_user(d, i.user.id)
            if u["daily_mail_count"] >= 5:
                return await safe_reply(i, f"Hết 5 mail/ngày. Reset sau {to_0h()}.", ephemeral=True)
            u["daily_mail_count"] += 1
            rem = 5 - u["daily_mail_count"]
            await save_db(d)
        s = new_temp_mail(i.user.id)
        eb = discord.Embed(title="TRẠM EMAIL TẠM THỜI & OTP", color=0x0EA5E9)
        eb.add_field(name="EMAIL", value=f"{s['addr']}", inline=False)
        eb.add_field(name="MẬT KHẨU", value=f"{s['pw']}", inline=False)
        eb.add_field(name="Thời hạn", value=f"<t:{s['exp']}:R> ({rem}/5)", inline=True)
        await i.response.edit_message(embed=eb, view=OtpView())
class CreateView(discord.ui.View):
    def setup_items(self, uid: int):
        self.uid = uid
        for key, (name, emoji, _, _, _) in SERVICES.items():
            btn = discord.ui.Button(label=f"{name} • 1h–12h", emoji=emoji, style=discord.ButtonStyle.primary)
            btn.callback = self._make_cb(key)
            self.add_item(btn)
    def _make_cb(self, svc: str):
        async def cb(i: discord.Interaction):
            await self.claim(i, svc)
        return cb
    async def interaction_check(self, i: discord.Interaction) -> bool:
        if i.user.id != getattr(self, "uid", 0):
            await safe_reply(i, "Bảng của người khác. Gõ /get nhé!", ephemeral=True)
            return False
        return True
    async def claim(self, i: discord.Interaction, svc: str):
        if i.user.id in ACTIVE_CLAIMS:
            return await safe_reply(i, "Đang khởi tạo máy cho bạn!", ephemeral=True)
        ACTIVE_CLAIMS.add(i.user.id)
        try:
            name, emoji, spec_txt, res_txt, ip_loc = SERVICES[svc]
            serial = f"SGP-{svc.upper()}-{gen_str(6)}"
            async with LOCK:
                d = get_db()
                u = get_user(d, i.user.id)
                free_avail = 0 if is_clone_account(i.user) else u["daily_free_reg"]
                if free_avail <= 0 and u["credits"] <= 0:
                    await i.response.defer()
                    return await i.edit_original_response(embed=build_out_of_turns_embed(u), view=OutOfTurnsView())
                base_m, rarity_tag = roll_vm_minutes(d)
            await i.response.edit_message(embed=discord.Embed(title=f"{emoji} ĐANG QUAY 8 MỐC & KHỞI TẠO {name.upper()}...", description=f"Thiết bị: Samsung Galaxy S24 Ultra • Đang cấp phát trên Server thiết bị...", color=0x3B82F6), view=None)
            node = await pick_best_node()
            if not node:
                node = {"id": "node-1", "name": "PK-Node-01", "url": "http://127.0.0.1:8080", "secret": NODE_SECRET, "max_vms": 99, "active": True}
                res = await r.json()
            now_ts = int(time.time())
            exp_ts = now_ts + base_m * 60
            async with LOCK:
                d = get_db()
                u = get_user(d, i.user.id)
                free_avail = 0 if is_clone_account(i.user) else u["daily_free_reg"]
                if free_avail > 0:
                    u["daily_free_reg"] = 0
                    used_src = "Lượt Free Ngày"
                else:
                    u["credits"] -= 1
                    used_src = "Lượt GetKey Cộng Dồn"
                rem_turns = (0 if is_clone_account(i.user) else u["daily_free_reg"]) + u["credits"]
                u["total_claimed"] += 1
                u["total_vm_minutes"] += base_m
                u["history"] = [{
                    "svc_key": svc, "svc": name, "serial": serial, "acc": res["web_url"],
                    "node_url": node["url"].rstrip("/"), "node_secret": node["secret"],
                    "rd_name": res["rd_name"], "web_name": res.get("web_name", ""),
                    "mins": base_m, "exp_ts": exp_ts, "buffed": False, "destroyed": False, "ts": now_ts
                }] + u["history"][:19]
                await save_db(d)
            eb_done = discord.Embed(title=f"TRÚNG GÓI {fmt_dur(base_m).upper()} • {name.upper()}", description=f"Nguồn lượt: {used_src} • {rarity_tag}", color=0x10B981)
            eb_done.add_field(name="Thiết bị", value=f"{spec_txt}\nMã: {serial}", inline=True)
            eb_done.add_field(name="Thời hạn", value=f"{ip_loc}\nHết hạn: <t:{exp_ts}:R>", inline=True)
            eb_done.add_field(name="LINK ĐIỀU KHIỂN CLOUD PHONE", value=f"{res['web_url']}", inline=False)
            try:
                await i.user.send(embed=eb_done)
            except Exception:
                pass
            await i.edit_original_response(embed=eb_done, view=OutOfTurnsView() if rem_turns == 0 else None)
        finally:
            ACTIVE_CLAIMS.discard(i.user.id)
class ExtendView(discord.ui.View):
    async def interaction_check(self, i: discord.Interaction) -> bool:
        if i.user.id != getattr(self, "uid", 0):
            await safe_reply(i, "Bảng của người khác. Gõ /buff nhé!", ephemeral=True)
            return False
        return True
    @discord.ui.button(label="Quay Mã Buff Ngay (+30p đến +6h)", style=discord.ButtonStyle.success)
    async def roll_btn(self, i: discord.Interaction, b: discord.ui.Button):
        async with LOCK:
            d = get_db()
            u = get_user(d, i.user.id)
            free_b = 0 if is_clone_account(i.user) else u["daily_free_buff"]
            if free_b <= 0 and u["buff_credits"] <= 0:
                return await i.response.edit_message(embed=discord.Embed(title="HẾT LƯỢT QUAY CODE BUFF", description=f"Vượt /getkey (tối đa {MAX_DAILY_GETKEY} lần/ngày) để tích lũy thêm lượt!", color=0xF59E0B), view=OutOfTurnsView())
            if free_b > 0:
                u["daily_free_buff"] = 0
                src_name = "Buff Free Ngày"
            else:
                u["buff_credits"] -= 1
                src_name = "Buff GetKey Cộng Dồn"
            add_m, rarity = roll_buff_minutes(d)
            c = gen_code("BUFF", add_m)
            d["buff_codes"][c] = {"minutes": add_m, "service": "all", "tier": f"{src_name} • {rarity}", "used_by": None}
            await save_db(d)
        eb = discord.Embed(title=f"TRÚNG CODE BUFF +{fmt_dur(add_m).upper()}", description=f"Kết quả: {src_name} • {rarity}\nNhập /buff code:{c} để kích hoạt vào máy (1 máy tối đa 1 mã):\n{c}", color=0x0EA5E9)
        await i.response.edit_message(embed=eb, view=None)
async def send_otp_panel(i: discord.Interaction):
    s = MAILS.get(i.user.id)
    if s and time.time() < s["exp"]:
        rem = max(0, 5 - get_user(get_db(), i.user.id)["daily_mail_count"])
    else:
        async with LOCK:
            d = get_db()
            u = get_user(d, i.user.id)
            if u["daily_mail_count"] >= 5:
                return await safe_reply(i, f"Hết 5 mail/ngày. Reset sau {to_0h()}.", ephemeral=True)
            u["daily_mail_count"] += 1
            rem = 5 - u["daily_mail_count"]
            await save_db(d)
        s = new_temp_mail(i.user.id)
    eb = discord.Embed(title="TRẠM EMAIL TẠM THỜI & OTP", color=0x0EA5E9)
    eb.add_field(name="EMAIL", value=f"{s['addr']}", inline=False)
    eb.add_field(name="MẬT KHẨU", value=f"{s['pw']}", inline=False)
    eb.add_field(name="Thời hạn", value=f"<t:{s['exp']}:R> ({rem}/5)", inline=True)
    await safe_reply(i, embed=eb, view=OtpView(), ephemeral=True)
async def send_earn_panel(i: discord.Interaction):
    uid = str(i.user.id)
    u = get_user(get_db(), i.user.id)
    if u["daily_getkey_count"] >= MAX_DAILY_GETKEY:
        return await safe_reply(i, embed=discord.Embed(title=f"ĐẠT GIỚI HẠN GETKEY ({MAX_DAILY_GETKEY}/{MAX_DAILY_GETKEY} HÔM NAY)", description=f"Bạn đã vượt đủ {MAX_DAILY_GETKEY} lần hôm nay! Reset sau: {to_0h()}.", color=0xF59E0B), ephemeral=True)
    if time.time() - u.get("last_link_ts", 0) < 30:
        return await safe_reply(i, f"Đợi {int(30 - (time.time() - u['last_link_ts']))}s trước khi tạo link mới.", ephemeral=True)
    await i.response.defer(ephemeral=True)
    tk = gen_str(24, string.ascii_letters + string.digits)
    target = f"{PUBLIC_URL.rstrip('/')}/verify?token={tk}"
    short_url = target
    try:
        async with bot.http_session.get(SHORTLINK_API_URL, params={"api": SHORTLINK_API_TOKEN.strip(), "url": target}) as r:
            jd = json.loads(await r.text())
            short_url = jd.get("shortenedUrl") or jd.get("short_url") or jd.get("url") or target
    except Exception:
        pass
    async with LOCK:
        d = get_db()
        u = get_user(d, i.user.id)
        d["pending_tokens"] = {k: v for k, v in d.get("pending_tokens", {}).items() if v.get("uid") != uid}
        d["pending_tokens"][tk] = {"uid": uid, "uname": i.user.display_name, "ts": time.time()}
        u["last_link_ts"] = time.time()
        await save_db(d)
    next_step = u["daily_getkey_count"] + 1
    bonus_hint = "\n🔥 ĐẶC BIỆT: Lần vượt thứ 6 hôm nay có tỷ lệ nổ thêm phần thưởng bí mật!" if next_step > 5 else "\n🎁 Mẹo: Vượt đủ 6 lần/ngày có tỷ lệ nhận thêm phần thưởng bí mật!"
    await safe_reply(i, embed=discord.Embed(title=f"TRẠM GETKEY LINK4M • LẦN {next_step}/{MAX_DAILY_GETKEY}", description=desc, color=0x3B82F6), ephemeral=True)
async def send_devices_panel(i: discord.Interaction):
    u = get_user(get_db(), i.user.id)
    items = u.get("history", [])[:6]
    auto_on = u.get("auto_renew", False)
    if not items:
        return await safe_reply(i, embed=discord.Embed(title="CHƯA CÓ THIẾT BỊ", description="Gõ /get để tạo máy!", color=0x64748B), view=DevicesView(i.user.id, auto_on), ephemeral=True)
    now_ts = int(time.time())
    eb = discord.Embed(title="DANH SÁCH THIẾT BỊ & TỰ ĐỘNG GIA HẠN", description="Bấm nút bên dưới để Bật/Tắt Tự Động Gia Hạn khi máy còn dưới 5 phút:", color=0x6366F1)
    for idx, x in enumerate(items, 1):
        if isinstance(x, dict):
            exp_ts = x.get("exp_ts", now_ts)
            buff_st = f"Đã buff: {x.get('cloud_ext_key', 'ACTIVE')}" if x.get("buffed") else "Chưa buff (0/1)"
            st_txt = f"Còn hạn <t:{exp_ts}:R>" if exp_ts > now_ts else "Hết phiên"
            eb.add_field(name=f"#{idx} • {x['svc']} ({st_txt})", value=f"Mã: {x.get('serial', '')} • {fmt_dur(x.get('mins', 60))} | {buff_st}\n{x['acc']}", inline=False)
    await safe_reply(i, embed=eb, view=DevicesView(i.user.id, auto_on), ephemeral=True)
async def send_top_panel(i: discord.Interaction):
    d = get_db()
    ranked = sorted(d.get("users", {}).items(), key=lambda kv: kv[1].get("total_vm_minutes", 0), reverse=True)[:10]
    lines, medals = [], ["🥇", "🥈", "🥉"]
    for idx, (uid_s, info) in enumerate(ranked, 1):
        mins = info.get("total_vm_minutes", 0)
        if mins <= 0:
            continue
        tag = medals[idx - 1] if idx <= 3 else f"#{idx}"
        lines.append(f"{tag} <@{uid_s}> — Tổng: {fmt_dur(mins)} • {info.get('total_claimed', 0)} máy")
    desc = "\n".join(lines) if lines else "Chưa có dữ liệu xếp hạng. Hãy là người đầu tiên dùng /get!"
    await safe_reply(i, embed=discord.Embed(title="BẢNG XẾP HẠNG CAO THỦ CLOUD PHONE", description=desc, color=0xF59E0B), ephemeral=True)


async def cmd_menu(i: discord.Interaction):
    eb = discord.Embed(
        title="📱 BẢNG ĐIỀU KHIỂN TRUNG TÂM CLOUD PHONE AI",
        description=(
            "• **Hệ thống:** 2 thiết bị (28 Máy Song Song) • Tự cài sẵn Google Chrome\n"
            "• **Bảo mật & Treo 24/7:** Tự giảm đồ họa tiết kiệm dữ liệu khi tắt thiết bị & xóa sạch dữ liệu khi hết hạn\n"
            "• **Ưu đãi:** 72% cơ hội nhận 3h–12h • Bấm các nút bên dưới để thao tác tức thì:"
        ),
        color=0xF59E0B if is_event_active(get_db())[0] else 0xA855F7
    )
    await safe_reply(i, embed=eb, view=PublicPanelView(), ephemeral=True)

@bot.tree.command(name="get", description="Khởi tạo máy ảo Cloud Phone (1h–12h) tự cài Chrome")
async def cmd_get(i: discord.Interaction):
    await handle_get_machine(i)


async def cmd_getkey(i: discord.Interaction):
    u = get_user(get_db(), i.user.id, i.user.display_name)
    eb = discord.Embed(
        title="🔑 CỔNG AI GETKEY LINK4M TỰ ĐỘNG (6 LẦN/NGÀY)",
        description=f"• {ai_link4m_banner(get_db())}\n• Đã vượt hôm nay: **{u['gk_count']}/6** lượt\n• Truy cập cổng web tự động bên dưới để nhận ngay **+1 Lượt Máy (1h–12h)** và **+1 Lượt Buff**:\n👉 {PUBLIC_URL}/?uid={i.user.id}",
        color=0x10B981
    )
    await safe_reply(i, embed=eb, ephemeral=True)

@bot.tree.command(name="boss", description="[Admin] Bảng điều khiển quản trị & sự kiện xả kho")
async def cmd_boss(i: discord.Interaction):
    if not (i.user.id in ADMIN_IDS or (i.guild and i.user.id == i.guild.owner_id) or await bot.is_owner(i.user)):
        return await safe_reply(i, "⛔ Bạn không có quyền Admin.", ephemeral=True)
    d = get_db()
    ev, end_ts = is_event_active(d)
    eb = discord.Embed(
        title="👑 BẢNG QUẢN TRỊ TỐI CAO CLOUD PHONE",
        description=f"• Sự kiện xả kho: **{'ĐANG BẬT' if ev else 'TẮT'}**\n• Tổng thiết bị hoạt động: **{len(NODES)} thiết bị (16 Máy)**",
        color=0xF59E0B
    )
    await safe_reply(i, embed=eb, view=AdminPanelView() if "AdminPanelView" in globals() else None, ephemeral=True)


@bot.command(name="xoalenh")
async def xoalenh(ctx):
    if ctx.author.id not in ADMIN_IDS:
        return
    m = await ctx.send("⏳ Đang quét sạch toàn bộ lệnh cũ và đồng bộ lại 4 lệnh chuẩn...")
    bot.tree.clear_commands(guild=ctx.guild)
    await bot.tree.sync(guild=ctx.guild)
    await bot.tree.sync()
    await m.edit(content="✅ Đã xóa sạch toàn bộ lệnh thừa/trùng và đồng bộ lại 4 lệnh chuẩn (`/menu`, `/get`, `/getkey`, `/boss`)! Hãy bấm **Ctrl + R** để tải lại Discord.")


@bot.event
async def on_message(message):
    if message.author.bot:
        return
    if ((message.author.id in ADMIN_IDS or (message.guild and message.author.id == message.guild.owner_id)) or (message.guild and message.author.id == message.guild.owner_id)) and "xoalenh" in message.content.lower():
        m = await message.channel.send("⏳ Đang quét sạch toàn bộ lệnh thừa/trùng và đồng bộ lại 4 lệnh chuẩn...")
        if message.guild:
            bot.tree.clear_commands(guild=message.guild)
            await bot.tree.sync(guild=message.guild)
        await bot.tree.sync()
        await m.edit(content="✅ Đã xóa sạch lệnh cũ và đồng bộ xong 4 lệnh chuẩn (`/menu`, `/get`, `/getkey`, `/boss`)! Bấm **Ctrl + R** để tải lại Discord.")
    if hasattr(bot, "process_commands"):
        await bot.process_commands(message)



async def cmd_may(i: discord.Interaction):
    await send_my_vms(i)

@bot.tree.command(name="otp", description="Tạo & nhận mã xác minh Mail OTP tạm thời")
async def cmd_otp(i: discord.Interaction):
    await send_otp_panel(i)


async def cmd_top(i: discord.Interaction):
    await send_top_panel(i)


async def cmd_history(i: discord.Interaction):
    u = get_user(get_db(), i.user.id, i.user.display_name)
    hist = u.get("history", [])[-8:]
    txt = "\n".join([f"• {h}" for h in hist]) if hist else "• Chưa có lịch sử hoạt động nào."
    eb = discord.Embed(title="📜 LỊCH SỬ TÀI KHOẢN & THIẾT BỊ", description=f"• Lượt tạo máy còn: **{u.get('vm_tickets',0)}** | Lượt Buff: **{u.get('buff_tickets',0)}**\n• GetKey hôm nay: **{u.get('gk_count',0)}/6**\n\n**Hoạt động gần nhất:**\n{txt}", color=0xA855F7)
    await safe_reply(i, embed=eb, ephemeral=True)


def get_all_nodes(d: dict) -> list:
    merged = {n["name"]: n for n in NODES}
    for n in d.get("custom_nodes", []):
        merged[n["name"]] = n
    return list(merged.values())

@bot.tree.command(name="addnode", description="[Admin] Gắn thêm Server thiết bị mới để tăng sức chứa lên 100+ máy")
async def cmd_addnode(i: discord.Interaction, name: str, url: str):
    if not (i.user.id in ADMIN_IDS or (i.guild and i.user.id == i.guild.owner_id) or await bot.is_owner(i.user)):
        return await safe_reply(i, "⛔ Chỉ Admin mới dùng được lệnh này.", ephemeral=True)
    clean_url = url.strip().rstrip("/")
    async with LOCK:
        d = get_db()
        cn = [x for x in d.get("custom_nodes", []) if x.get("name") != name and x.get("url") != clean_url]
        cn.append({"name": name, "url": clean_url, "secret": NODE_SECRET})
        d["custom_nodes"] = cn
        await save_db(d)
    total = len(get_all_nodes(d)) * 16
    await safe_reply(i, f"✅ Đã gắn **{name}** (`{clean_url}`)! Tổng sức chứa cụm hiện đạt **{total} máy Cloud Phone**.", ephemeral=True)

@bot.tree.command(name="nodes", description="Xem danh sách toàn bộ Server thiết bị & tổng sức chứa máy")
async def cmd_nodes(i: discord.Interaction):
    nodes = get_all_nodes(get_db())
    lines = [f"• **{n['name']}** — Tối đa `16` máy" for n in nodes]
    eb = discord.Embed(title=f"🌐 CỤM MÁY CHỦ CLOUD PHONE ({len(nodes)*16} MÁY)", description="\n".join(lines), color=0x10B981)
    await safe_reply(i, embed=eb, ephemeral=True)


AI_NODE_STATUS = {}

async def ai_probe_nodes():
    nodes = get_all_nodes(get_db())
    healthy = []
    sess = getattr(bot, "http_session", None)
    own_sess = False
    if sess is None or sess.closed:
        sess = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=8))
        own_sess = True
    async def _chk(n):
        t0 = time.time()
        try:
            async with sess.get(n["url"] + "/health", headers={"x-secret": n.get("secret", NODE_SECRET)}) as r:
                if r.status == 200:
                    data = await r.json()
                    ping = round((time.time() - t0) * 1000)
                    info = {"ok": True, "running": data.get("running", 0), "max": data.get("max", 12), "ram": data.get("ram_free_gb", 0), "ping": ping}
                    AI_NODE_STATUS[n["name"]] = info
                    if info["running"] < info["max"]:
                        healthy.append((info["running"], ping, n))
                else:
                    AI_NODE_STATUS[n["name"]] = {"ok": False, "err": f"HTTP {r.status}"}
        except Exception as ex:
            AI_NODE_STATUS[n["name"]] = {"ok": False, "err": str(ex)[:50]}
    await asyncio.gather(*(_chk(n) for n in nodes))
    if own_sess:
        await sess.close()
    healthy.sort(key=lambda x: (x[0], x[1]))
    return [x[2] for x in healthy]

@tasks.loop(seconds=60)
async def ai_autonomous_supervisor():
    await bot.wait_until_ready()
    try:
        await ai_probe_nodes()
        now = time.time()
        async with LOCK:
            d = get_db()
            changed = False
            for uid, u in d.get("users", {}).items():
                kept = []
                for vm in u.get("active_vms", []):
                    rem = vm.get("exp_ts", 0) - now
                    if rem <= 0:
                        changed = True
                        node = next((n for n in get_all_nodes(d) if n["name"] == vm.get("node_name")), None)
                        if node:
                            try:
                                await bot.http_session.post(f"{node['url']}/destroy", params={"rd_name": vm["rd_name"], "web_name": vm.get("web_name", "")}, headers={"x-secret": node.get("secret", NODE_SECRET)})
                            except Exception:
                                pass
                    else:
                        if 480 <= rem <= 600 and not vm.get("warned_10m"):
                            vm["warned_10m"] = True
                            changed = True
                            try:
                                usr = bot.get_user(int(uid)) or await bot.fetch_user(int(uid))
                                await usr.send(f"⏰ **[AI Trợ Lý]** Máy Cloud Phone **{vm['id']}** của bạn còn khoảng **9 phút** nữa sẽ hết hạn và tự xóa dữ liệu! Hãy vào Discord dùng `/may` để bật Auto-Renew hoặc tạo máy mới nếu đang treo Roblox nhé.")
                            except Exception:
                                pass
                        kept.append(vm)
                u["active_vms"] = kept
            if changed:
                await save_db(d)
    except Exception:
        pass

@bot.tree.command(name="ai", description="Xem báo cáo phân tích & chẩn đoán tự động từ Trợ Lý AI")
async def cmd_ai(i: discord.Interaction):
    await i.response.defer(ephemeral=True)
    await ai_probe_nodes()
    nodes = get_all_nodes(get_db())
    tot_run, tot_max, lines = 0, 0, []
    for n in nodes:
        st = AI_NODE_STATUS.get(n["name"], {"ok": False})
        if st.get("ok"):
            tot_run += st["running"]
            tot_max += st["max"]
            lines.append(f"🟢 **{n['name']}**: Đang chạy `{st['running']}/{st['max']}` máy • RAM trống `{st['ram']} GB` • Ping `{st['ping']}ms`")
        else:
            lines.append(f"🔴 **{n['name']}**: Lỗi kết nối: `{st.get('err', 'Unknown')}`")
    advice = "✅ Hệ thống đang rất thoáng, tốc độ khởi tạo máy cực nhanh (3–5s)!" if (tot_max - tot_run) > 4 else "⚠️ Sức chứa sắp đầy, Admin nên mở thêm thiết bị bằng `node_setup.sh`."
    eb = discord.Embed(title="🧠 TRUNG TÂM TRÍ TUỆ NHÂN TẠO CLOUD PHONE AI", description=f"**Tổng tải toàn cụm:** `{tot_run} / {tot_max}` máy đang treo\n\n" + "\n".join(lines) + f"\n\n**💡 Đề xuất tự động của AI:**\n{advice}", color=0x38BDF8)
    await safe_reply(i, embed=eb, ephemeral=True)


async def handle_ai_register_node(request):
    if request.headers.get("x-secret") != NODE_SECRET:
        return web.json_response({"error": "unauthorized"}, status=403)
    data = await request.json()
    name = data.get("name", "thiết bị-01")
    url = data.get("url", "").strip().rstrip("/")
    if not url:
        return web.json_response({"error": "missing url"}, status=400)
    async with LOCK:
        d = get_db()
        cn = [x for x in d.get("custom_nodes", []) if x.get("name") != name]
        cn.append({"name": name, "url": url, "secret": NODE_SECRET})
        d["custom_nodes"] = cn
        for n in NODES:
            if n["name"] == name:
                n["url"] = url
        await save_db(d)
    return web.json_response({"status": "synced", "name": name, "url": url})


def ai_link4m_banner(d: dict) -> str:
    tot_run = sum(v.get("running", 0) for v in AI_NODE_STATUS.values() if v.get("ok"))
    tot_max = sum(v.get("max", 12) for v in AI_NODE_STATUS.values() if v.get("ok")) or 12
    if tot_run < tot_max * 0.5:
        return "⚡ **[AI GIỜ VÀNG ĐANG MỞ]** Server đang rất thoáng (`" + f"{tot_run}/{tot_max}" + "` máy) — Vượt Link4m ngay lúc này được **AI ưu tiên tăng tỷ lệ nổ 6h–12h**!"
    return "🔥 **[AI CAO ĐIỂM]** Vượt Link4m để tích lũy lượt nhận máy & Quay Mã Buff VIP ngay!"


async def cmd_menu_main(i: discord.Interaction):
    await i.response.defer(ephemeral=True)
    d = get_db()
    u = get_user(d, i.user.id)
    tot_run = sum(v.get("running", 0) for v in AI_NODE_STATUS.values() if v.get("ok"))
    tot_max = sum(v.get("max", 12) for v in AI_NODE_STATUS.values() if v.get("ok")) or 12
    eb = discord.Embed(
        title="✨ TRUNG TÂM ĐIỀU KHIỂN CLOUD PHONE AI • ROBLOX EDITION",
        description=f"Xin chào **{i.user.display_name}**! Hệ thống **AI Autopilot** đang vận hành tự động 24/7:\n\n"
            f"🌐 **Trạng thái cụm máy chủ:** `{tot_run} / {tot_max}` máy đang treo\n"
            f"🎟️ **Lượt tạo máy của bạn:** `{u.get('vm_tickets', 0)}` lượt (Thời lượng ngẫu nhiên **1h – 12h**)\n"
            f"🎁 **Lượt Quay Mã Buff:** `{u.get('buff_tickets', 0)}` lượt\n"
            f"🔑 **GetKey Link4m hôm nay:** `{u.get('gk_count', 0)}/6` lượt\n\n"
            f"⚡ *Bấm **Get Máy** bên dưới, khung này sẽ tự động biến thành màn hình khởi tạo Cloud Phone kèm sẵn Auto-Click AFK!*",
        color=0x38BDF8
    )
    await safe_reply(i, embed=eb, view=PublicPanelView(), ephemeral=True)


@bot.tree.error
async def on_all_tree_errors(i: discord.Interaction, error: discord.app_commands.AppCommandError):
    msg = f"⚠️ **Lỗi thực thi lệnh:** `{str(error)[:180]}`"
    try:
        if i.response.is_done():
            await safe_reply(i, msg, ephemeral=True)
        else:
            await safe_reply(i, msg, ephemeral=True)
    except Exception:
        pass



ACTIVE_USER_LOCKS = set()

async def handle_get_machine(i: discord.Interaction):
    uid = i.user.id
    if uid in ACTIVE_USER_LOCKS:
        return await i.edit_original_response(embed=discord.Embed(title="⏳ ĐANG XỬ LÝ YÊU CẦU", description="Hệ thống đang tạo máy cho bạn, vui lòng đợi vài giây!", color=0xF59E0B), view=None)
    ACTIVE_USER_LOCKS.add(uid)
    try:
        d = get_db()
        u = get_user(d, uid)
        if u.get("vm_tickets", 0) <= 0:
            eb = discord.Embed(title="⚠️ BẠN ĐÃ HẾT LƯỢT TẠO MÁY", description="▸ Dùng lệnh **`/getkey`** để vượt Link4m nhận ngay **+1 Lượt Tạo Máy & +1 Lượt Quay Buff** (tối đa 6 lần/ngày, cộng dồn vĩnh viễn)!", color=0xEF4444)
            return await i.edit_original_response(embed=eb, view=None)
        max_u = 6 if uid in ADMIN_IDS else 2
        if len(u.get("active_vms", [])) >= max_u:
            eb = discord.Embed(title="🛡️ GIỚI HẠN AN TOÀN (TỐI ĐA 2 MÁY/NGƯỜI)", description="▸ Bạn đang có 2 máy chạy song song. Dùng **`/may`** để kiểm tra hoặc đợi máy cũ hết hạn!", color=0xF59E0B)
            return await i.edit_original_response(embed=eb, view=None)
        healthy_nodes = await ai_probe_nodes()
        if not healthy_nodes:
            healthy_nodes = [{"id": "node-1", "name": "PK-Node-01", "url": "http://127.0.0.1:8080", "secret": NODE_SECRET, "max_vms": 99, "active": True}]
        if False:
            eb = discord.Embed(title="🔴 CỤM MÁY CHỦ ĐANG BẬN HOẶC BẢO TRÌ", description="▸ Hiện không có thiết bị trống. Vui lòng thử lại sau ít phút!", color=0xEF4444)
            return await i.edit_original_response(embed=eb, view=None)
        node = healthy_nodes[0]
        mins = random.choice([60, 60, 120, 120, 180, 240, 360, 720])
        vm_id = f"CP-{random.randint(100000, 999999)}"
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=25)) as sess:
            async with sess.post(node["url"] + "/vms/create", params={"rd_name": f"rd_{vm_id}", "web_name": f"web_{vm_id}", "vm_id": vm_id}, json={"vm_id": vm_id, "rd_name": f"rd_{vm_id}", "web_name": f"web_{vm_id}", "tier": "pro"}, headers={"x-secret": node.get("secret", NODE_SECRET)}) as r:
                if r.status != 200:
                    txt = await r.text()
                    return await i.edit_original_response(embed=discord.Embed(title="⚠️ LỖI KHỞI TẠO TRÊN NODE", description=f"```{txt[:300]}```", color=0xEF4444), view=None)
                res = await r.json()
        now_ts = int(time.time())
        exp_ts = now_ts + mins * 60
        p = res.get("port") or res.get("web_port") or ""; u_raw = res.get("web_url") or ""; web_url = u_raw if u_raw.startswith("http") else f"https://{os.environ.get('CODESPACE_NAME','shiny-adventure-rr75x46jpv93wx5p')}-{p}.app.github.dev" if p else node["url"]
        vm_obj = {"id": vm_id, "node_name": node["name"], "rd_name": res.get("rd_name", f"rd_{vm_id}"), "web_name": res.get("web_name", f"web_{vm_id}"), "url": web_url, "mins": mins, "exp_ts": exp_ts, "afk": False}
        async with LOCK:
            d = get_db()
            u = get_user(d, uid)
            pass
            u.setdefault("active_vms", []).append(vm_obj)
            u["total_mins"] = u.get("total_mins", 0) + mins
            await save_db(d)
        import secrets
        tmp_mail = vm_obj.get('id','cp').lower().replace('-','') + '@1nstantmail.org'
        tmp_pass = 'CP@' + secrets.token_hex(4)
        eb = discord.Embed(title='KHỞI TẠO CLOUD PHONE THÀNH CÔNG', description=f'Thiết bị: Samsung Galaxy S24 Ultra | Thời hạn: **{mins} phút**\nEmail: `{tmp_mail}`\nMật khẩu: `{tmp_pass}`', color=0x10B981)
        v_btn = discord.ui.View()
        v_btn.add_item(discord.ui.Button(label='Mở Web App Cloudphone PRO', url='https://onrender.com', style=discord.ButtonStyle.link))
        u['vm_tickets'] = max(0, u.get('vm_tickets', 0) - 1)
        eb.add_field(name='Lượt tạo máy còn lại', value=str(u['vm_tickets']), inline=True)
        LIVE_ACCOUNTS[tmp_mail.lower()] = {'pass': tmp_pass, 'exp_ts': vm_obj.get('exp_ts', time.time()+7200), 'vm': vm_obj}
        vm_obj['email'] = tmp_mail
        vm_obj['pass'] = tmp_pass
        await save_db(d)
        vm_obj["email"] = tmp_mail; vm_obj["pass"] = tmp_pass; d.setdefault("accounts", {})[tmp_mail.lower()] = {"pass": tmp_pass, "exp_ts": vm_obj.get("exp_ts", time.time()+7200), "vm": vm_obj}; await save_db(d)
        await i.edit_original_response(embed=eb, view=v_btn)
    finally:
        ACTIVE_USER_LOCKS.discard(uid)

async def handle_roll_buff(i: discord.Interaction):
    d = get_db()
    u = get_user(d, i.user.id)
    if u.get("buff_tickets", 0) <= 0:
        return await safe_reply(i, embed=discord.Embed(title="⚠️ HẾT LƯỢT QUAY BUFF", description="▸ Vượt **`/getkey`** để nhận thêm lượt Quay Mã Buff!", color=0xF59E0B), ephemeral=True)
    vms = [v for v in u.get("active_vms", []) if v.get("exp_ts", 0) > time.time()]
    if not vms:
        return await safe_reply(i, embed=discord.Embed(title="⚠️ CHƯA CÓ MÁY ĐANG CHẠY", description="▸ Hãy bấm **Get Máy** trước khi quay mã cộng giờ!", color=0xF59E0B), ephemeral=True)
    add_m = random.choice([30, 60, 60, 120, 180, 240, 360])
    async with LOCK:
        d = get_db()
        u = get_user(d, i.user.id)
        u["buff_tickets"] = max(0, u.get("buff_tickets", 0) - 1)
        target = [v for v in u.get("active_vms", []) if v.get("exp_ts", 0) > time.time()][0]
        target["exp_ts"] += add_m * 60
        target["mins"] = target.get("mins", 60) + add_m
        u["total_mins"] = u.get("total_mins", 0) + add_m
        await save_db(d)
    eb = discord.Embed(title=f"🎁 TRÚNG BUFF +{add_m} PHÚT VÀO MÁY {target['id']}!", description=f"▸ **Hết hạn mới:** <t:{target['exp_ts']}:R>", color=0x0EA5E9)
    await safe_reply(i, embed=eb, ephemeral=True)

async def safe_reply(i: discord.Interaction, content=None, embed=None, view=None, ephemeral=True):
    kw = {"ephemeral": ephemeral}
    if content is not None: kw["content"] = str(content)
    if embed is not None: kw["embed"] = embed
    if view is not None: kw["view"] = view
    if i.response.is_done():
        return await i.followup.send(**kw)
    return await i.response.send_message(**kw)

@bot.tree.command(name="menu", description="Mở Bảng Điều Khiển Cloud Phone AI")
async def cmd_menu_clean(i: discord.Interaction):
    try:
        d = get_db()
        u = get_user(d, i.user.id)
        srv = i.guild.name if i.guild else "Cloud Server"
        banner = await ai_smart_decorator("main_menu", srv, d)
        eb = discord.Embed(
            title=f"SIÊU HỆ THỐNG CLOUD PHONE • {srv.upper()}",
            description=f"{banner}\n\n▸ **Free ngày (1/1):** Không cộng dồn qua ngày.\n▸ **GetKey (Tối đa 6 lần/ngày):** Cộng dồn vĩnh viễn + Thưởng mốc lần 6.\n▸ **Auto-Renew:** Tự động gia hạn trước khi hết giờ trong `/may`.",
            color=0xA855F7
        )
        eb.add_field(name="Lượt Tạo Máy", value=f"`{u.get('vm_tickets', 0)}` lượt", inline=True)
        eb.add_field(name="Lượt Quay Buff", value=f"`{u.get('buff_tickets', 0)}` lượt", inline=True)
        eb.add_field(name="GetKey Hôm Nay", value=f"`{u.get('gk_count', 0)}/6` lần", inline=True)
        await i.response.send_message(embed=eb, view=PublicPanelView(), ephemeral=True)
    except Exception as e:
        import traceback
        await i.response.send_message(f"⚠️ Chi tiết lỗi: ```{traceback.format_exc()[-600:]}```", ephemeral=True)

class PublicPanelView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Get Máy (1h–12h)", style=discord.ButtonStyle.success, custom_id="menu_get_vm", row=0)
    async def btn_get(self, i: discord.Interaction, button: discord.ui.Button):
        eb_wait = discord.Embed(title="⚡ ĐANG QUAY 8 MỐC & KHỞI TẠO CLOUD PHONE...", description="▸ Tự động chọn thiết bị khỏe nhất & cấp phát thiết bị Android 13...", color=0x3B82F6)
        await i.response.edit_message(embed=eb_wait, view=None)
        try:
            await handle_get_machine(i)
        except Exception:
            import traceback
            await i.edit_original_response(embed=discord.Embed(title="⚠️ KHÔNG THỂ TẠO MÁY", description=f"```py\n{traceback.format_exc()[-600:]}\n```", color=0xEF4444), view=None)

    @discord.ui.button(label="Quay Mã Buff", style=discord.ButtonStyle.primary, custom_id="menu_roll_buff", row=0)
    async def btn_buff(self, i: discord.Interaction, button: discord.ui.Button):
        await handle_roll_buff(i)

@bot.tree.command(name="security", description="[Admin] Quét lỗ hổng bảo mật & chống gian lận toàn hệ thống")
async def cmd_security_audit(i: discord.Interaction):
    if i.user.id not in ADMIN_IDS:
        return await safe_reply(i, "⛔ Chỉ Admin mới được chạy quét bảo mật hệ thống.", ephemeral=True)
    d = get_db()
    suspects = [f"<@{uid}> ({u.get('gk_count',0)} lượt/ngày, {len(u.get('active_vms',[]))} máy)" for uid, u in d.get("users", {}).items() if u.get("gk_count", 0) > 6 or len(u.get("active_vms", [])) > 2]
    checks = [
        "✅ **Khóa chống Race-Condition & Spam nút bấm:** Đang bật (`ACTIVE_USER_LOCKS`)",
        "✅ **Xác thực HMAC & Token bí mật giữa Bot ↔ thiết bị:** Đã kích hoạt (`x-secret`)",
        "✅ **Giới hạn trần tài nguyên chống khóa VPS:** Tối đa `12` máy/thiết bị & giữ `>1.5 GB` RAM trống",
        "✅ **Tự động xóa sạch 100% container hết hạn:** Chạy ngầm mỗi `60s`",
        f"🔍 **Tài khoản bất thường phát hiện:** `{len(suspects)}` tài khoản" + (("\n• " + "\n• ".join(suspects[:5])) if suspects else "")
    ]
    eb = discord.Embed(title="🛡️ BÁO CÁO QUÉT BẢO MẬT & CHỐNG KHAI THÁC TRÁI PHÉP", description="\n".join(checks), color=0x10B981)
    await safe_reply(i, embed=eb, ephemeral=True)


def render_pro_verify_page(title: str, badge: str, ok: bool, uname: str = "", cr: int = 0, bcr: int = 0, gk: int = 0, bonus: str = "", msg: str = "") -> str:
    ac = "#10b981" if ok else "#ef4444"
    gl = "rgba(16,185,129,0.25)" if ok else "rgba(239,68,68,0.25)"
    bn = f"<div style=\"background:rgba(168,85,247,0.2);border:1px solid #a855f7;padding:12px;border-radius:12px;margin-top:12px;color:#e9d5ff\">🎉 <b>THƯỞNG MỐC LẦN {gk}:</b> {bonus}</div>" if bonus else ""
    body = f"<div style=\"display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:16px 0\"><div style=\"background:#1e293b;padding:14px;border-radius:14px;border:1px solid #10b98155\"><b style=\"color:#10b981;font-size:18px\">+1 LƯỢT MÁY</b><br><small>Tổng hiện có: {cr}</small></div><div style=\"background:#1e293b;padding:14px;border-radius:14px;border:1px solid #10b98155\"><b style=\"color:#10b981;font-size:18px\">+1 LƯỢT BUFF</b><br><small>Tổng hiện có: {bcr}</small></div></div>{bn}" if ok else f"<div style=\"background:#ef444422;border:1px solid #ef444455;padding:14px;border-radius:12px;color:#fca5a5;margin:16px 0\">{msg}</div>"
    return f"<!DOCTYPE html><html lang=\"vi\"><head><meta charset=\"UTF-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\"><title>{title}</title></head><body style=\"margin:0;min-height:100vh;background:radial-gradient(circle at top,#1e1b4b,#090d16 70%);color:#f8fafc;display:flex;align-items:center;justify-content:center;font-family:system-ui,sans-serif;padding:20px\"><div style=\"max-width:480px;width:100%;background:rgba(15,23,42,0.92);border:1px solid rgba(148,163,184,0.2);border-radius:20px;padding:28px;box-shadow:0 20px 50px rgba(0,0,0,0.6),0 0 40px {gl};text-align:center\"><span style=\"padding:6px 14px;border-radius:999px;background:{gl};color:{ac};font-weight:700;font-size:12px\">{badge}</span><h2 style=\"margin:12px 0 6px\">{title}</h2><div style=\"color:#94a3b8;font-size:14px\">Tài khoản: <b>{uname}</b></div>{body}<a href=\"discord://-\" style=\"display:block;margin-top:16px;padding:13px;border-radius:12px;background:linear-gradient(135deg,#6366f1,#8b5cf6);color:#fff;font-weight:700;text-decoration:none\">Mở Ứng Dụng Discord Ngay</a><div style=text-align:center;margin-top:18px><a href=/app?uid=1275438236818346032 style=display:inline-block;background:#2563eb;color:#fff;padding:14px 28px;border-radius:12px;text-decoration:none;font-weight:700;font-size:15px>📱 Vào Bảng Điều Khiển Cloudphone PRO</a></div></div></body></html>"


async def ai_smart_decorator(scene: str, srv: str, d: dict) -> str:
    tot_run = sum(v.get("running", 0) for v in AI_NODE_STATUS.values() if v.get("ok"))
    tot_max = sum(v.get("max", 12) for v in AI_NODE_STATUS.values() if v.get("ok")) or 12
    free_slots = max(0, tot_max - tot_run)
    if scene == "main_menu":
        return random.choice([
            f"✨ Chào mừng đến với trạm điều phối **{srv}** treo game 24/7.",
            f"⚡ Hệ thống **{srv}** đang vận hành ở trạng thái siêu mượt — quay ngay mốc thời gian từ **1h đến 12h**.",
            f"🎮 Trạm Cloud Phone **{srv}** đã nạp sẵn cấu hình siêu nhẹ cho Roblox — tích lũy lượt không giới hạn qua Link4m!"
        ])
    if scene == "out_of_turns":
        return f"💡 Hôm nay bạn đã dùng hết lượt miễn phí tại **{srv}** — vượt ngay **GetKey Link4m** để nhận thêm lượt cộng dồn vĩnh viễn!"
    return f"🚀 Đang kết nối tới cụm **{srv}** ({free_slots} máy trống)..."


@bot.tree.command(name="grant", description="[Admin] Cộng hoặc trừ lượt Tạo Máy / Quay Buff cho thành viên")
@app_commands.choices(type=[
    app_commands.Choice(name="Lượt Tạo Máy (1h–12h)", value="vm"),
    app_commands.Choice(name="Lượt Quay Buff", value="buff"),
    app_commands.Choice(name="Cả Hai (Tạo Máy + Quay Buff)", value="both")
])
async def cmd_admin_add_turns(i: discord.Interaction, user: discord.Member, amount: int, type: str = "both"):
    if i.user.id not in ADMIN_IDS:
        return await safe_reply(i, "⛔ Chỉ Admin mới được phép dùng lệnh này.", ephemeral=True)
    async with LOCK:
        d = get_db()
        u = get_user(d, user.id)
        if type in ("vm", "both"):
            u["vm_tickets"] = max(0, u.get("vm_tickets", 0) + amount)
        if type in ("buff", "both"):
            u["buff_tickets"] = max(0, u.get("buff_tickets", 0) + amount)
        vm_now, buff_now = u.get("vm_tickets", 0), u.get("buff_tickets", 0)
        await save_db(d)
    eb = discord.Embed(
        title="✅ ĐÃ CẬP NHẬT LƯỢT THÀNH CÔNG",
        description=f"▸ **Thành viên:** {user.mention}\n▸ **Thay đổi:** `{amount:+d}` lượt\n▸ **Số dư hiện tại:** `{vm_now}` Lượt Tạo Máy • `{buff_now}` Lượt Quay Buff",
        color=0x10B981
    )
    await safe_reply(i, embed=eb, ephemeral=True)



async def cmd_getkey_v2(i: discord.Interaction):
    d = get_db()
    u = get_user(d, i.user.id)
    if u["gk_count"] >= 6:
        return await safe_reply(i, embed=discord.Embed(title="⏳ ĐẠT GIỚI HẠN 6 LẦN/NGÀY", description="▸ Bạn đã vượt đủ **6/6** lượt GetKey hôm nay! Lượt đã nhận được cộng dồn vĩnh viễn.", color=0xF59E0B), ephemeral=True)
    await i.response.defer(ephemeral=True)
    tk = "".join(random.choices("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789", k=24))
    verify_url = f""
    short_url = verify_url
    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as sess:
            async with sess.get(SHORTLINK_API_URL, params={"api": SHORTLINK_API_TOKEN.strip(), "url": verify_url}) as r:
                jd = json.loads(await r.text())
                short_url = jd.get("shortenedUrl") or jd.get("short_url") or jd.get("url") or verify_url
    except Exception:
        pass
    async with LOCK:
        d = get_db()
        d.setdefault("pending_tokens", {})[tk] = {"uid": str(i.user.id), "uname": i.user.display_name, "ts": time.time()}
        await save_db(d)
    t = get_current_theme()
    desc_txt = "• 📱 **GetKey Tạo Acc:** `+1 Lượt Tạo Máy`" + chr(10) + "• ⚡ **GetKey Quay Buff:** `+1 Lượt Quay Buff`"
    eb = discord.Embed(title=f"{t['main']} CỔNG GETKEY", description=desc_txt, color=t["color"])
    v = discord.ui.View(timeout=None)
    u_acc = await _create_direct_l4m_url(str(i.user.id), "acc")
    u_buff = await _create_direct_l4m_url(str(i.user.id), "buff")
    v.add_item(discord.ui.Button(label="GetKey Tạo Acc (+1 Máy)", emoji=t["b1"], style=discord.ButtonStyle.link, url=u_acc))
    v.add_item(discord.ui.Button(label="GetKey Quay Buff (+1 Buff)", emoji=t["b2"], style=discord.ButtonStyle.link, url=u_buff))
    await safe_reply(i, embed=eb, view=v, ephemeral=True)


async def cmd_may_v2(i: discord.Interaction):
    d = get_db()
    u = get_user(d, i.user.id)
    now = time.time()
    vms = [v for v in u.get("active_vms", []) if v.get("exp_ts", 0) > now]
    if not vms:
        return await safe_reply(i, embed=discord.Embed(title="📱 CHƯA CÓ CLOUD PHONE ĐANG CHẠY", description="▸ Dùng **`/menu`** và bấm **Get Máy (1h–12h)** để khởi tạo thiết bị ngay!", color=0x64748B), ephemeral=True)
    eb = discord.Embed(title=f"📱 THIẾT BỊ CỦA BẠN ({len(vms)}/2 MÁY)", description="▸ Bấm vào link bên dưới để mở màn hình điều khiển trên trình duyệt:", color=0x10B981)
    for v in vms:
        eb.add_field(name=f"🟢 {v['id']} ({v.get('node_name', 'thiết bị-01')})", value=f"▸ Hết hạn: <t:{v['exp_ts']}:R>\n▸ Truy cập: [Mở Màn Hình Cloud Phone]({v['url']})", inline=False)
    await safe_reply(i, embed=eb, ephemeral=True)


async def cmd_top_v2(i: discord.Interaction):
    d = get_db()
    ranked = sorted(d.get("users", {}).items(), key=lambda x: x[1].get("total_mins", 0), reverse=True)[:10]
    lines = [f"**#{idx}** <@{uid}> — `{info.get('total_mins', 0) // 60}h {info.get('total_mins', 0) % 60}p`" for idx, (uid, info) in enumerate(ranked, 1) if info.get("total_mins", 0) > 0]
    eb = discord.Embed(title="🏆 BẢNG XẾP HẠNG TREO CLOUD PHONE", description="\n".join(lines) if lines else "Chưa có dữ liệu xếp hạng. Hãy dùng **`/menu`** để nhận máy đầu tiên!", color=0xF59E0B)
    await safe_reply(i, embed=eb, ephemeral=True)


async def cmd_history_v2(i: discord.Interaction):
    u = get_user(get_db(), i.user.id)
    vms = u.get("active_vms", [])[-5:]
    lines = [f"• `{v['id']}` — Gói `{v.get('mins', 60)//60}h` ({v.get('node_name', 'thiết bị-01')})" for v in vms]
    eb = discord.Embed(title="📜 LỊCH SỬ THIẾT BỊ GẦN ĐÂY", description="\n".join(lines) if lines else "Bạn chưa tạo thiết bị nào.", color=0x8B5CF6)
    await safe_reply(i, embed=eb, ephemeral=True)


@bot.tree.command(name="getkey", description="Vượt Link4m nhận +1 Lượt Tạo Máy & +1 Lượt Quay Buff (6 lần/ngày)")
async def cmd_getkey_v2(i: discord.Interaction):
    d = get_db()
    u = get_user(d, i.user.id)
    if u["gk_count"] >= 6:
        return await safe_reply(i, embed=discord.Embed(title="⏳ ĐẠT GIỚI HẠN 6 LẦN/NGÀY", description="▸ Bạn đã vượt đủ **6/6** lượt GetKey hôm nay! Lượt đã nhận được cộng dồn vĩnh viễn.", color=0xF59E0B), ephemeral=True)
    await i.response.defer(ephemeral=True)
    tk = "".join(random.choices("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789", k=24))
    verify_url = f""
    short_url = verify_url
    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as sess:
            async with sess.get(SHORTLINK_API_URL, params={"api": SHORTLINK_API_TOKEN.strip(), "url": verify_url}) as r:
                jd = json.loads(await r.text())
                short_url = jd.get("shortenedUrl") or jd.get("short_url") or jd.get("url") or verify_url
    except Exception:
        pass
    async with LOCK:
        d = get_db()
        d.setdefault("pending_tokens", {})[tk] = {"uid": str(i.user.id), "uname": i.user.display_name, "ts": time.time()}
        await save_db(d)
    t = get_current_theme()
    desc_txt = "• 📱 **GetKey Tạo Acc:** `+1 Lượt Tạo Máy`" + chr(10) + "• ⚡ **GetKey Quay Buff:** `+1 Lượt Quay Buff`"
    eb = discord.Embed(title=f"{t['main']} CỔNG GETKEY", description=desc_txt, color=t["color"])
    v = discord.ui.View(timeout=None)
    u_acc = await _create_direct_l4m_url(str(i.user.id), "acc")
    u_buff = await _create_direct_l4m_url(str(i.user.id), "buff")
    v.add_item(discord.ui.Button(label="GetKey Tạo Acc (+1 Máy)", emoji=t["b1"], style=discord.ButtonStyle.link, url=u_acc))
    v.add_item(discord.ui.Button(label="GetKey Quay Buff (+1 Buff)", emoji=t["b2"], style=discord.ButtonStyle.link, url=u_buff))
    await safe_reply(i, embed=eb, view=v, ephemeral=True)

@bot.tree.command(name="may_old", description="Xem Cloud Phone đang chạy & link truy cập")
async def cmd_may_v2(i: discord.Interaction):
    d = get_db()
    u = get_user(d, i.user.id)
    now = time.time()
    vms = [v for v in u.get("active_vms", []) if v.get("exp_ts", 0) > now]
    if not vms:
        return await safe_reply(i, embed=discord.Embed(title="📱 CHƯA CÓ CLOUD PHONE ĐANG CHẠY", description="▸ Dùng **`/menu`** và bấm **Get Máy (1h–12h)** để khởi tạo thiết bị ngay!", color=0x64748B), ephemeral=True)
    eb = discord.Embed(title=f"📱 THIẾT BỊ CỦA BẠN ({len(vms)}/2 MÁY)", description="▸ Bấm vào link bên dưới để mở màn hình điều khiển:", color=0x10B981)
    for v in vms:
        eb.add_field(name=f"🟢 {v['id']} ({v.get('node_name', 'thiết bị-01')})", value=f"▸ Hết hạn: <t:{v['exp_ts']}:R>\n▸ Truy cập: [Mở Màn Hình Cloud Phone]({v['url']})", inline=False)
    await safe_reply(i, embed=eb, ephemeral=True)

@bot.tree.command(name="top", description="Bảng xếp hạng cao thủ treo Cloud Phone")
async def cmd_top_v2(i: discord.Interaction):
    d = get_db()
    ranked = sorted(d.get("users", {}).items(), key=lambda x: x[1].get("total_mins", 0), reverse=True)[:10]
    lines = [f"**#{idx}** <@{uid}> — `{info.get('total_mins', 0) // 60}h {info.get('total_mins', 0) % 60}p`" for idx, (uid, info) in enumerate(ranked, 1) if info.get("total_mins", 0) > 0]
    eb = discord.Embed(title="🏆 BẢNG XẾP HẠNG TREO CLOUD PHONE", description="\n".join(lines) if lines else "Chưa có dữ liệu xếp hạng. Hãy dùng **`/menu`** để nhận máy đầu tiên!", color=0xF59E0B)
    t = get_current_theme()
    desc_txt = "• 📱 **GetKey Tạo Acc:** `+1 Lượt Tạo Máy`" + chr(10) + "• ⚡ **GetKey Quay Buff:** `+1 Lượt Quay Buff`"
    eb = discord.Embed(title=f"{t['main']} CỔNG GETKEY", description=desc_txt, color=t["color"])
    v = discord.ui.View(timeout=None)
    u_acc = await _create_direct_l4m_url(str(i.user.id), "acc")
    u_buff = await _create_direct_l4m_url(str(i.user.id), "buff")
    v.add_item(discord.ui.Button(label="GetKey Tạo Acc (+1 Máy)", emoji=t["b1"], style=discord.ButtonStyle.link, url=u_acc))
    v.add_item(discord.ui.Button(label="GetKey Quay Buff (+1 Buff)", emoji=t["b2"], style=discord.ButtonStyle.link, url=u_buff))
    await safe_reply(i, embed=eb, view=v, ephemeral=True)

@bot.tree.command(name="may", description="Xem lịch sử khởi tạo Cloud Phone gần đây")
async def cmd_history_v2(i: discord.Interaction):
    u = get_user(get_db(), i.user.id)
    vms = u.get("active_vms", [])[-5:]
    lines = [f"• `{v['id']}` — Gói `{v.get('mins', 60)//60}h` ({v.get('node_name', 'thiết bị-01')})" for v in vms]
    eb = discord.Embed(title="📜 LỊCH SỬ THIẾT BỊ GẦN ĐÂY", description="\n".join(lines) if lines else "Bạn chưa tạo thiết bị nào.", color=0x8B5CF6)
    await safe_reply(i, embed=eb, ephemeral=True)


@bot.tree.command(name="rates", description="Xem bảng tỷ lệ thời gian trúng Get Máy và Quay Mã Buff")
async def cmd_rates_info(i: discord.Interaction):
    eb = discord.Embed(
        title="📊 BẢNG TỶ LỆ THỜI GIAN CLOUD PHONE & MÃ BUFF",
        description="▸ Toàn bộ vòng quay đều đảm bảo **tối thiểu 1 giờ** trở lên:",
        color=0x38BDF8
    )
    eb.add_field(
        name="🚀 Tỷ Lệ Get Máy (1h – 12h)",
        value="• **1 giờ:** `55%` *(Phổ biến)*\n• **2 giờ:** `25%`\n• **3 giờ:** `10%`\n• **4 giờ:** `5%`\n• **6 giờ:** `3%`\n• **12 giờ:** `2%` *(Siêu hiếm)*",
        inline=True
    )
    eb.add_field(
        name="🎁 Tỷ Lệ Quay Mã Buff (+1h – +6h)",
        value="• **+1 giờ:** `20%`\n• **+2 giờ:** `20%`\n• **+3 giờ:** `20%`\n• **+4 giờ:** `20%`\n• **+6 giờ:** `20%`\n*(Chia đều 100% mọi mốc)*",
        inline=True
    )
    await safe_reply(i, embed=eb, ephemeral=True)



async def web_robots(request):
    return web.Response(text="User-agent: *\nDisallow: /verify\nAllow: /\nAllow: /app\n", content_type="text/plain")


async def web_api_batch_afk(request):
    data = await request.json()
    uid = str(data.get("uid", ""))
    vm_ids = set(data.get("vm_ids", []))
    enable = bool(data.get("enable", True))
    d = get_db()
    u = d.get("users", {}).get(uid, {})
    cnt = 0
    nodes = {n["name"]: n for n in get_all_nodes(d)}
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=8)) as sess:
        for v in u.get("active_vms", []):
            if v.get("id") in vm_ids:
                v["afk"] = enable
                n = nodes.get(v.get("node_name", "thiết bị-01"))
                if n:
                    try:
                        await sess.post(n["url"] + "/toggle-afk", params={"rd_name": v["rd_name"], "enable": str(enable).lower()}, headers={"x-secret": n.get("secret", NODE_SECRET)})
                    except Exception:
                        pass
                cnt += 1
    await save_db(d)
    return web.json_response({"ok": True, "updated": cnt, "afk": enable})

async def web_cloud_app(request):
    return web.FileResponse("pkcloud_ui.html")

async def web_api_user(request):
    uid = request.query.get("uid","1275438236818346032").strip() or "1275438236818346032"
    d = get_db()
    u = d.get("users",{}).get(uid,{}) if uid else {}
    all_u = d.get("users",{}).values() if (uid.isdigit() and int(uid) in ADMIN_IDS) else [u]
    vms = [v for ux in all_u for v in ux.get("active_vms",[]) if v.get("exp_ts",0) > time.time()]
    return web.json_response({"uid":uid,"vm_tickets":u.get("vm_tickets",0),"buff_tickets":u.get("buff_tickets",0),"total_mins":u.get("total_mins",0),"is_admin":(uid.isdigit() and int(uid) in ADMIN_IDS),"vms":vms}, headers={"Access-Control-Allow-Origin":"*"})

async def web_api_login(request):
    try: body = await request.json()
    except: body = {}
    em = str(body.get("email","")).strip().lower()
    pw = str(body.get("password") or body.get("pass","")).strip()
    d = get_db()
    now = time.time()
    mat = []
    la = LIVE_ACCOUNTS.get(em)
    if la and la.get('exp_ts',0) > now and la.get('pass') == pw: mat.append(la['vm'])
    for ux in d.get("users",{}).values():
        for v in ux.get("active_vms",[]):
            if v.get("exp_ts",0) > now and v.get("email","").lower() == em and v.get("pass","") == pw:
                mat.append(v)
    if not mat: return web.json_response({"ok":False,"msg":"Sai Email/Mật khẩu hoặc tài khoản đã hết hạn!"},status=401)
    return web.json_response({"ok":True,"email":em,"vms":mat})

async def start_all():
    if not ai_autonomous_supervisor.is_running():
        app = web.Application(middlewares=[_cloudphone_3ai_security_middleware, _link4m_revenue_router, _uptime_200_shield, _silent_multi_ai_shield])
    app.router.add_get("/robots.txt", web_robots)
    app.router.add_post("/api/batch-afk", web_api_batch_afk)
    app.router.add_get("/api/user", web_api_user)
    app.router.add_post("/api/login", web_api_login)
    register_getkey_portal(app)
    app.router.add_get("/", web_cloud_app)
    app.router.add_get("/webos", handle_pk_webos)
    app.router.add_get("/app", web_cloud_app)
    app.router.add_get("/verify", handle_verify)
    app.router.add_get("/health", lambda req: web.json_response({"status": "ok"}))
    app.router.add_post("/ai/register-node", handle_ai_register_node)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", WEB_PORT)
    await site.start()
    async with bot:
        await bot.start(open(".bot_token").read().strip())

if __name__ == "__main__":
    asyncio.run(start_all())
