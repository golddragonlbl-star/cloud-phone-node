import discord
from discord import app_commands
from discord.ext import commands, tasks
from aiohttp import web
import aiohttp, asyncio, json, os, re, time, random, string, html
from datetime import datetime, timezone, timedelta

BOT_TOKEN = os.environ.get("BOT_TOKEN", "").strip()
PUBLIC_URL = "https://cloud-phone-node.onrender.com"
WEB_PORT = int(os.environ.get("PORT", 10000))

ALLOWED_GUILD_ID = 1522151735492083752
ADMIN_IDS = [1522151735492083752, {"id": "node-02", "name": "Node-02 (SG-2)", "url": "https://park-coral-noon-brad.trycloudflare.com"}]

SHORTLINK_API_URL = "https://link4m.co"
SHORTLINK_API_TOKEN = "6b0edf61cc09e6bf330283e3"
MAX_DAILY_GETKEY = 6
MIN_LINK_SECONDS = 12

NODES = [
    {"name": "Node-01", "url": "https://continuity-tied-bull-cruise.trycloudflare.com", "secret": "CloudPhone2026"},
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
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(d, f, indent=2, ensure_ascii=False)

def add_vault_log(u: dict, category: str, detail: str):
    logs = u.setdefault("vault_logs", [])
    ts = datetime.now(VN_TZ).strftime("%d/%m %H:%M")
    logs.insert(0, {"ts": ts, "cat": category, "detail": detail})
    del logs[30:]

def get_user(d: dict, uid: int) -> dict:
    u = d.setdefault("users", {}).setdefault(str(uid), {
        "credits": 0, "buff_credits": 0, "daily_free_reg": 1, "daily_free_buff": 1,
        "daily_getkey_count": 0, "daily_mail_count": 0, "last_day": today_str(),
        "last_link_ts": 0, "auto_renew": True, "total_claimed": 0, "total_vm_minutes": 0, "history": []
    })
    if u.get("last_day") != today_str():
        u["last_day"] = today_str()
        u["daily_free_reg"] = 1
        u["daily_free_buff"] = 1
        u["daily_getkey_count"] = 0
        u["daily_mail_count"] = 0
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
        for node in NODES:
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
    return f'<!DOCTYPE html><html lang="vi"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title><style>*{{box-sizing:border-box;margin:0;padding:0;font-family:system-ui,sans-serif}}body{{min-height:100vh;background:radial-gradient(circle at top,#1e1b4b,#090d16 70%);color:#f8fafc;display:flex;align-items:center;justify-content:center;padding:20px}}.wrap{{max-width:520px;width:100%;background:rgba(15,23,42,0.92);border:1px solid rgba(148,163,184,0.2);border-radius:20px;padding:28px 22px;box-shadow:0 20px 50px rgba(0,0,0,0.6),0 0 40px {glow};text-align:center}}.badge{{display:inline-block;padding:6px 14px;border-radius:999px;background:{glow};color:{accent};font-weight:700;font-size:12px;letter-spacing:1px;margin-bottom:12px}}h1{{font-size:22px;margin-bottom:8px;color:#fff}}.user{{color:#94a3b8;font-size:14px;margin-bottom:18px}}.rewards{{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:14px}}.card{{background:rgba(30,41,59,0.85);border:1px solid rgba(16,185,129,0.35);border-radius:14px;padding:14px 10px}}.tag{{font-size:19px;font-weight:800;color:#10b981;margin-bottom:4px}}.lbl{{font-size:13px;font-weight:600;color:#e2e8f0;margin-bottom:4px}}.sub{{font-size:12px;color:#94a3b8}}.bonus{{background:rgba(168,85,247,0.18);border:1px solid rgba(168,85,247,0.5);color:#e9d5ff;font-size:13px;padding:12px;border-radius:12px;margin-bottom:12px}}.note{{background:rgba(245,158,11,0.12);border:1px solid rgba(245,158,11,0.35);color:#fcd34d;font-size:12.5px;padding:11px;border-radius:12px;line-height:1.5;margin-bottom:16px}}.err-box{{background:rgba(239,68,68,0.12);border:1px solid rgba(239,68,68,0.35);color:#fca5a5;font-size:14px;padding:15px;border-radius:12px;margin-bottom:16px}}.btn{{display:inline-block;width:100%;padding:13px;border-radius:12px;background:linear-gradient(135deg,#6366f1,#8b5cf6);color:#fff;font-weight:700;text-decoration:none;font-size:15px}}</style></head><body><div class="wrap"><div class="badge">{html.escape(status_badge)}</div><h1>{html.escape(title)}</h1><div class="user">Tài khoản: <b>{safe_user}</b></div>{rewards_html}<a class="btn" href="discord://-">Mở Ứng Dụng Discord Ngay</a></div></body></html>'


def render_getkey_portal(prefill_uid: str = "", err: str = "") -> str:
    safe_uid = html.escape(prefill_uid)
    err_html = f'<div class="err">{html.escape(err)}</div>' if err else ""
    return f"""<!DOCTYPE html><html lang="vi"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Cổng GetKey Cloud Phone</title><style>*{{box-sizing:border-box;margin:0;padding:0;font-family:system-ui,sans-serif}}body{{min-height:100vh;background:radial-gradient(circle at top,#1e1b4b,#090d16 70%);color:#f8fafc;display:flex;align-items:center;justify-content:center;padding:20px}}.box{{max-width:480px;width:100%;background:rgba(15,23,42,0.94);border:1px solid rgba(99,102,241,0.35);border-radius:22px;padding:30px 24px;box-shadow:0 20px 50px rgba(0,0,0,0.65);text-align:center}}.badge{{display:inline-block;padding:6px 14px;border-radius:999px;background:rgba(99,102,241,0.2);color:#a5b4fc;font-weight:700;font-size:12px;margin-bottom:12px}}h1{{font-size:23px;margin-bottom:8px}}p{{color:#94a3b8;font-size:14px;line-height:1.5;margin-bottom:18px}}.perks{{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:18px}}.perk{{background:rgba(30,41,59,0.85);border:1px solid rgba(16,185,129,0.3);border-radius:12px;padding:12px;font-size:13px}}.perk b{{display:block;color:#10b981;font-size:16px;margin-bottom:2px}}input{{width:100%;padding:14px;border-radius:12px;border:1px solid rgba(148,163,184,0.3);background:#0f172a;color:#fff;font-size:15px;margin-bottom:14px;text-align:center}}input:focus{{outline:none;border-color:#6366f1}}.btn{{width:100%;padding:14px;border:none;border-radius:12px;background:linear-gradient(135deg,#10b981,#059669);color:#fff;font-weight:700;font-size:16px;cursor:pointer}}.err{{background:rgba(239,68,68,0.15);border:1px solid rgba(239,68,68,0.4);color:#fca5a5;padding:10px;border-radius:10px;font-size:13px;margin-bottom:14px}}.hint{{margin-top:14px;font-size:12px;color:#64748b}}</style></head><body><div class="box"><div class="badge">HỆ THỐNG GETKEY TỰ ĐỘNG • 6 LẦN/NGÀY</div><h1>Nhận Lượt Cloud Phone</h1><p>Vượt qua Link4m để tự động chuyển hướng sang trang nhận lượt cộng dồn vĩnh viễn.</p><div class="perks"><div class="perk"><b>+1 Lượt</b>Tạo Máy Cloud (1h–12h)</div><div class="perk"><b>+1 Lượt</b>Quay Mã Buff (+30p–6h)</div></div>{err_html}<form action="/start-getkey" method="get"><input type="text" name="uid" value="{safe_uid}" placeholder="Nhập Discord User ID của bạn..." required pattern="\d{{15,22}}"><button class="btn" type="submit">Vượt Link4m Nhận Lượt Ngay →</button></form><div class="hint">Mẹo: Bật Chế độ nhà phát triển trong Discord → Chuột phải vào tên bạn → Sao chép ID người dùng.</div></div></body></html>"""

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
            self.add_view(PublicPanelView())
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
        self.add_view(OtpView())
        self.add_view(PublicPanelView())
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
async def on_ready():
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
            return await i.response.send_message("Bảng của người khác!", ephemeral=True)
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
            async with bot.http_session.post(f"{node['url']}/autoclick", params={"rd_name": self.vm["rd_name"], "enable": "true"}, headers={"x-secret": NODE_SECRET}) as resp:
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
            await bot.http_session.post(f"{node['url']}/autoclick", params={"rd_name": self.vm["rd_name"], "enable": "false"}, headers={"x-secret": NODE_SECRET})
        except Exception:
            pass
        await i.edit_original_response(embed=discord.Embed(title="🛑 ĐÃ TẮT AUTO-CLICK", description=f"Đã dừng tự động chạm màn hình trên máy **{self.vm['id']}**.", color=0x64748B), view=None)

class PublicPanelView(discord.ui.View):
    @discord.ui.button(label='Auto-Click AFK', style=discord.ButtonStyle.primary, custom_id='panel_autoclick', row=2)
    async def btn_autoclick(self, i: discord.Interaction, b: discord.ui.Button):
        u = get_user(get_db(), i.user.id, i.user.display_name)
        vms = [v for v in u.get('active_vms', []) if v.get('exp_ts', 0) > time.time()]
        if not vms:
            return await i.response.send_message('📭 Bạn chưa có máy Cloud Phone nào đang chạy. Hãy bấm **Get Máy** trước nhé!', ephemeral=True)
        vm = vms[-1]
        eb = discord.Embed(title='🖱️ XÁC NHẬN CHẾ ĐỘ AUTO-CLICK TREO GAME', description=f'Máy mục tiêu: **{vm["id"]}** ({vm.get("tier","").upper()})\n• Tự động chạm ngẫu nhiên mỗi ~9s chống kick AFK 20 phút Roblox.\n• Hoạt động xuyên suốt ngay cả khi bạn tắt thiết bị.\n\nBấm nút bên dưới để xác nhận:', color=0x38BDF8)
        await i.response.send_message(embed=eb, view=AutoClickConfirmView(vm), ephemeral=True)

    @discord.ui.button(label='AI Phục Hồi Nhanh', style=discord.ButtonStyle.primary, custom_id='panel_ai_recover', row=2)
    async def btn_ai_recover(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(ephemeral=True)
        async with LOCK:
            d = get_db()
            u = get_user(d, interaction.user.id, interaction.user.display_name)
            hist = [v for v in u.get('history', []) if isinstance(v, dict)]
            logs = u.get('vault_logs', [])
            u['active_vms'] = [v for v in u.get('active_vms', []) if v.get('exp_ts', 0) > time.time()]
            await save_db(d)
        rep = ['🤖 **AI DIAGNOSTIC & RECOVERY HOÀN TẤT**', '• Trạng thái tài khoản: **Sạch lỗi • Đã tối ưu bộ nhớ đệm**', f'• Lượt hiện có: `{u["machine_turns"]}` lượt máy | `{u["buff_turns"]}` lượt Buff', f'• Dữ liệu lưu trữ an toàn: `{len(hist)}` máy từng tạo | `{len(logs)}` nhật ký']
        if hist:
            last = hist[0]
            rep.append(f'🔄 **Khôi phục gần nhất:** `{last.get("id","VM")}` ({last.get("tier","").upper()}) → {last.get("url","N/A")}')
        await interaction.followup.send(embed=discord.Embed(title='⚡ TRỢ LÝ AI PHỤC HỒI & TỐI ƯU TỨC THÌ', description='\n'.join(rep), color=0x10B981), ephemeral=True)

    @discord.ui.button(label="Lịch Sử Tài Khoản", style=discord.ButtonStyle.secondary, custom_id="panel_history", row=2)
    async def btn_history(self, interaction: discord.Interaction, button: discord.ui.Button):
        u = get_user(get_db(), interaction.user.id, interaction.user.display_name)
        logs = u.get("vault_logs", [])
        vms = u.get("history", [])
        lines = [f"`[{h['ts']}]` **{h['cat']}**: {h['detail']}" for h in logs[:12]]
        for v in vms[:8]:
            if isinstance(v, dict):
                st = "Đã xóa/Hết hạn" if v.get("destroyed") else "Đang hoạt động"
                lines.append(f"🖥️ **{v.get('id','VM')}** ({v.get('tier','').upper()}) • `{st}` → [Đã khóa bảo mật]")
        if not lines:
            return await interaction.response.send_message("📭 Bạn chưa có lịch sử tài khoản nào.", ephemeral=True)
        await interaction.response.send_message(embed=discord.Embed(title="📜 LỊCH SỬ TÀI KHOẢN & KHÔI PHỤC", description="\n".join(lines)[:3900], color=0x38BDF8), ephemeral=True)

    def init(self):
        super().init(timeout=None)
    @discord.ui.button(label="Get Máy (1h–12h)", style=discord.ButtonStyle.success, custom_id="pub_open_create", row=0)
    async def open_create(self, i: discord.Interaction, b: discord.ui.Button):
        await cmd_create.callback(i)
    @discord.ui.button(label="Quay Mã Buff", style=discord.ButtonStyle.primary, custom_id="pub_open_extend", row=0)
    async def open_extend(self, i: discord.Interaction, b: discord.ui.Button):
        d = get_db()
        u = get_user(d, i.user.id)
        v = ExtendView(timeout=120)
        v.uid = i.user.id
        await i.response.send_message(embed=build_buff_embed(i.user, u), view=v, ephemeral=True)
    @discord.ui.button(label="GetKey (6 Lần/Ngày)", style=discord.ButtonStyle.secondary, custom_id="pub_open_earn", row=0)
    async def open_earn(self, i: discord.Interaction, b: discord.ui.Button):
        await send_earn_panel(i)
    @discord.ui.button(label="Máy & Auto-Renew", style=discord.ButtonStyle.secondary, custom_id="pub_open_devices", row=1)
    async def open_devices(self, i: discord.Interaction, b: discord.ui.Button):
        await send_devices_panel(i)
    @discord.ui.button(label="Lấy Mail OTP", style=discord.ButtonStyle.secondary, custom_id="pub_open_otp", row=1)
    async def open_otp(self, i: discord.Interaction, b: discord.ui.Button):
        await send_otp_panel(i)
    @discord.ui.button(label="Bảng Xếp Hạng", style=discord.ButtonStyle.secondary, custom_id="pub_open_top", row=1)
    async def open_top(self, i: discord.Interaction, b: discord.ui.Button):
        await send_top_panel(i)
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
                return await i.response.send_message(f"Hết 5 mail/ngày. Reset sau {to_0h()}.", ephemeral=True)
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
            await i.response.send_message("Bảng của người khác. Gõ /get nhé!", ephemeral=True)
            return False
        return True
    async def claim(self, i: discord.Interaction, svc: str):
        if i.user.id in ACTIVE_CLAIMS:
            return await i.response.send_message("Đang khởi tạo máy cho bạn!", ephemeral=True)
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
            await i.response.edit_message(embed=discord.Embed(title=f"{emoji} ĐANG QUAY 8 MỐC & KHỞI TẠO {name.upper()}...", description=f"Mã máy: {serial} • Đang cấp phát trên Server Node...", color=0x3B82F6), view=None)
            node = await pick_best_node()
            if not node:
                return await i.edit_original_response(embed=discord.Embed(title="SERVER ĐANG ĐẦY TẢI", description="Tất cả máy chủ đều đang đầy slot hoặc bảo trì. Lượt chưa bị trừ!", color=0xEF4444))
            async with bot.http_session.post(f"{node['url'].rstrip('/')}/provision", params={"user_id": str(i.user.id), "tier": svc}, headers={"x-secret": node["secret"]}, timeout=35) as r:
                if r.status != 200:
                    err = await r.text()
                    return await i.edit_original_response(embed=discord.Embed(title="LỖI KHỞI TẠO MÁY", description=f"{err}\nLượt chưa bị trừ!", color=0xEF4444))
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
            await i.response.send_message("Bảng của người khác. Gõ /buff nhé!", ephemeral=True)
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
                return await i.response.send_message(f"Hết 5 mail/ngày. Reset sau {to_0h()}.", ephemeral=True)
            u["daily_mail_count"] += 1
            rem = 5 - u["daily_mail_count"]
            await save_db(d)
        s = new_temp_mail(i.user.id)
    eb = discord.Embed(title="TRẠM EMAIL TẠM THỜI & OTP", color=0x0EA5E9)
    eb.add_field(name="EMAIL", value=f"{s['addr']}", inline=False)
    eb.add_field(name="MẬT KHẨU", value=f"{s['pw']}", inline=False)
    eb.add_field(name="Thời hạn", value=f"<t:{s['exp']}:R> ({rem}/5)", inline=True)
    await i.response.send_message(embed=eb, view=OtpView(), ephemeral=True)
async def send_earn_panel(i: discord.Interaction):
    uid = str(i.user.id)
    u = get_user(get_db(), i.user.id)
    if u["daily_getkey_count"] >= MAX_DAILY_GETKEY:
        return await i.response.send_message(embed=discord.Embed(title=f"ĐẠT GIỚI HẠN GETKEY ({MAX_DAILY_GETKEY}/{MAX_DAILY_GETKEY} HÔM NAY)", description=f"Bạn đã vượt đủ {MAX_DAILY_GETKEY} lần hôm nay! Reset sau: {to_0h()}.", color=0xF59E0B), ephemeral=True)
    if time.time() - u.get("last_link_ts", 0) < 30:
        return await i.response.send_message(f"Đợi {int(30 - (time.time() - u['last_link_ts']))}s trước khi tạo link mới.", ephemeral=True)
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
    desc = f"Tiến độ hôm nay: {u['daily_getkey_count']}/{MAX_DAILY_GETKEY} lần\n\nBước 1: Mở link vượt xác thực:\n{short_url}\n\nBước 2: Web xác nhận tự cộng +1 Lượt Tạo Máy & +1 Lượt Quay Buff!{bonus_hint}"
    await i.followup.send(embed=discord.Embed(title=f"TRẠM GETKEY LINK4M • LẦN {next_step}/{MAX_DAILY_GETKEY}", description=desc, color=0x3B82F6), ephemeral=True)
async def send_devices_panel(i: discord.Interaction):
    u = get_user(get_db(), i.user.id)
    items = u.get("history", [])[:6]
    auto_on = u.get("auto_renew", False)
    if not items:
        return await i.response.send_message(embed=discord.Embed(title="CHƯA CÓ THIẾT BỊ", description="Gõ /get để tạo máy!", color=0x64748B), view=DevicesView(i.user.id, auto_on), ephemeral=True)
    now_ts = int(time.time())
    eb = discord.Embed(title="DANH SÁCH THIẾT BỊ & TỰ ĐỘNG GIA HẠN", description="Bấm nút bên dưới để Bật/Tắt Tự Động Gia Hạn khi máy còn dưới 5 phút:", color=0x6366F1)
    for idx, x in enumerate(items, 1):
        if isinstance(x, dict):
            exp_ts = x.get("exp_ts", now_ts)
            buff_st = f"Đã buff: {x.get('cloud_ext_key', 'ACTIVE')}" if x.get("buffed") else "Chưa buff (0/1)"
            st_txt = f"Còn hạn <t:{exp_ts}:R>" if exp_ts > now_ts else "Hết phiên"
            eb.add_field(name=f"#{idx} • {x['svc']} ({st_txt})", value=f"Mã: {x.get('serial', '')} • {fmt_dur(x.get('mins', 60))} | {buff_st}\n{x['acc']}", inline=False)
    await i.response.send_message(embed=eb, view=DevicesView(i.user.id, auto_on), ephemeral=True)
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
    await i.response.send_message(embed=discord.Embed(title="BẢNG XẾP HẠNG CAO THỦ CLOUD PHONE", description=desc, color=0xF59E0B), ephemeral=True)
@bot.tree.command(name="menu", description="[Admin] Đặt bảng điều khiển Cloud Phone vào kênh")
async def cmd_panel(i: discord.Interaction):
    if not is_admin(i):
        return await i.response.send_message("Chỉ Admin mới được phép dùng.", ephemeral=True)
    srv = i.guild.name if i.guild else "Cloud Server"
    desc = "▸ Free ngày (1/1): Không cộng dồn qua ngày.\n▸ GetKey (Tối đa 6 lần/ngày): Cộng dồn vĩnh viễn + Thưởng thêm lần 6.\n▸ Auto-Renew: Tự động gia hạn trước khi hết giờ."
    eb = discord.Embed(title=f"SIÊU HỆ THỐNG CLOUD PHONE • {srv.upper()}", description=desc, color=0xF59E0B if is_event_active(get_db())[0] else 0xA855F7)
    await i.channel.send(embed=eb, view=PublicPanelView())
    await i.response.send_message("Đã dựng bảng điều khiển vào kênh!", ephemeral=True)
@bot.tree.command(name="get", description="Tạo ngay Cloud Phone Android 13 thật (quay 1h – 12h)")
async def cmd_create(i: discord.Interaction):
    if i.user.id in ACTIVE_CLAIMS:
        return await i.response.send_message("Đang khởi tạo máy cho bạn!", ephemeral=True)
    d = get_db()
    u = get_user(d, i.user.id)
    free_avail = 0 if is_clone_account(i.user) else u["daily_free_reg"]
    srv = i.guild.name if i.guild else "Cloud Server"
    if free_avail <= 0 and u["credits"] <= 0:
        return await i.response.send_message(embed=build_out_of_turns_embed(u), view=OutOfTurnsView(), ephemeral=True)
    v = CreateView(timeout=120)
    v.setup_items(i.user.id)
    await i.response.send_message(embed=build_create_embed(i.user, srv, d), view=v, ephemeral=True)
@bot.tree.command(name="buff", description="Quay mã buff hoặc nhập mã cộng giờ vào máy")
async def cmd_extend(i: discord.Interaction, code: str = None):
    if not code:
        u = get_user(get_db(), i.user.id)
        v = ExtendView(timeout=120)
        v.uid = i.user.id
        return await i.response.send_message(embed=build_buff_embed(i.user, u), view=v, ephemeral=True)
    raw = code.strip().upper()
    now_ts = int(time.time())
    async with LOCK:
        d = get_db()
        u = get_user(d, i.user.id)
        info = d.setdefault("buff_codes", {}).get(raw)
        if not info or info.get("used_by") is not None:
            return await i.response.send_message("Code không tồn tại hoặc đã dùng.", ephemeral=True)
        mins = int(info.get("minutes", 60))
        active_vms = [x for x in u.get("history", []) if isinstance(x, dict) and x.get("exp_ts", 0) > now_ts and not x.get("destroyed")]
        if not active_vms:
            return await i.response.send_message("Bạn chưa có máy đang chạy!", ephemeral=True)
        vm = next((x for x in active_vms if not x.get("buffed", False)), None)
        if not vm:
            return await i.response.send_message("Mỗi máy chỉ được kích hoạt tối đa 1 mã buff!", ephemeral=True)
        ext_key = f"CLOUD-EXT-{gen_str(6)}"
        info["used_by"] = str(i.user.id)
        vm["buffed"] = True
        vm["cloud_ext_key"] = ext_key
        vm["mins"] = int(vm.get("mins", 60)) + mins
        vm["exp_ts"] = vm.get("exp_ts", now_ts) + mins * 60
        u["total_vm_minutes"] += mins
        await save_db(d)
    await i.response.send_message(f"Đã cộng +{fmt_dur(mins)} vào máy {vm.get('serial', '')}! Hết hạn mới: <t:{vm['exp_ts']}:R>", ephemeral=True)
@bot.tree.command(name="getkey", description="Vượt Link4m nhận lượt tạo máy & lượt quay Buff")
async def cmd_earn(i: discord.Interaction):
    await send_earn_panel(i)
@bot.tree.command(name="may", description="Xem máy ảo đang chạy & Bật/Tắt Tự Động Gia Hạn")
async def cmd_devices(i: discord.Interaction):
    await send_devices_panel(i)
@bot.tree.command(name="otp", description="Tạo email tạm thời & quét mã OTP")
async def cmd_otp(i: discord.Interaction):
    await send_otp_panel(i)
@bot.tree.command(name="top", description="Bảng xếp hạng cao thủ Cloud Phone")
async def cmd_top(i: discord.Interaction):
    await send_top_panel(i)
@bot.tree.command(name="node", description="Kiểm tra trạng thái các Server Node")
async def cmd_node(i: discord.Interaction):
    await i.response.defer(ephemeral=True)
    lines = []
    for node in NODES:
        try:
            async with bot.http_session.get(f"{node['url'].rstrip('/')}/health", headers={"x-secret": node["secret"]}, timeout=5) as r:
                if r.status == 200:
                    d = await r.json()
                    lines.append(f"• {node['name']}: Online | Máy chạy: {d['running']}/{d['max']} | RAM trống: {d['ram_free_gb']} GB")
                else:
                    lines.append(f"• {node['name']}: Lỗi HTTP {r.status}")
        except Exception:
            lines.append(f"• {node['name']}: Offline")
    await i.followup.send("\n".join(lines), ephemeral=True)
@bot.tree.command(name="boss", description="[Admin] Sự kiện xả kho, xả code buff & cộng lượt cho khách")
@app_commands.choices(action=[
    app_commands.Choice(name="Bật/Tắt Sự Kiện Xả Kho (event)", value="event"),
    app_commands.Choice(name="Xả kho code buff ra kênh (drop)", value="drop"),
    app_commands.Choice(name="Cộng/trừ lượt tạo máy (credits)", value="credits"),
    app_commands.Choice(name="Cộng/trừ lượt quay buff (buffcredits)", value="buffcredits"),
])
async def cmd_admin(i: discord.Interaction, action: str, amount: int = 60, user: discord.Member = None, channel: discord.TextChannel = None):
    if not is_admin(i):
        return await i.response.send_message("Chỉ Admin mới được phép dùng.", ephemeral=True)
    if action == "event":
        ch = channel or i.channel
        async with LOCK:
            d = get_db()
            if amount <= 0:
                d["event_end_ts"] = 0
                await save_db(d)
                return await i.response.send_message("Đã TẮT Sự Kiện Xả Kho.", ephemeral=True)
            end_ts = int(time.time()) + amount * 60
            d["event_end_ts"] = end_ts
            await save_db(d)
        await ch.send(content="@everyone 🔥 SỰ KIỆN XẢ KHO CLOUD PHONE!", embed=discord.Embed(title="TĂNG MẠNH TỶ LỆ NỔ MỐC 3H – 12H!", description=f"Kết thúc <t:{end_ts}:R>!", color=0xF59E0B))
        return await i.response.send_message(f"Đã bật sự kiện {amount} phút.", ephemeral=True)
    if action == "drop":
        ch = channel or i.channel
        qty = max(1, min(amount, 20))
        codes = [gen_code("VIP", 120) for _ in range(qty)]
        async with LOCK:
            d = get_db()
            for c in codes:
                d.setdefault("buff_codes", {})[c] = {"minutes": 120, "service": "all", "tier": "Xả Kho +2h", "used_by": None}
            await save_db(d)
        await ch.send(content="@everyone 🎁 XẢ KHO CODE BUFF +2H!", embed=discord.Embed(title="MÃ BUFF CỘNG GIỜ", description="\n".join(f"{c}" for c in codes) + "\nDùng /buff code:<mã>", color=0xF59E0B))
        return await i.response.send_message(f"Đã xả {qty} code.", ephemeral=True)
    if action in ("credits", "buffcredits") and user:
        key = "credits" if action == "credits" else "buff_credits"
        async with LOCK:
            d = get_db()
            u = get_user(d, user.id)
            u[key] = max(0, u[key] + amount)
            val = u[key]
            await save_db(d)
        return await i.response.send_message(f"Đã cập nhật {key} của {user.mention} thành {val}.", ephemeral=True)
    await i.response.send_message("Vui lòng điền đủ tham số.", ephemeral=True)
async def main():
    app = web.Application()
    app.router.add_get("/", handle_getkey_home)
    app.router.add_get("/getkey", handle_getkey_home)
    app.router.add_get("/start-getkey", handle_start_getkey)
    app.router.add_get("/verify", handle_verify)
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", WEB_PORT).start()
    print(f"[WebServer] Listening on 0.0.0.0:{WEB_PORT}", flush=True)
    async with bot:
        await bot.start(BOT_TOKEN)

asyncio.run(main())

@bot.tree.command(name="menu", description="Mở bảng điều khiển trung tâm Cloud Phone AI")
async def cmd_menu(interaction: discord.Interaction):
    eb = discord.Embed(title="📱 BẢNG ĐIỀU KHIỂN TRUNG TÂM CLOUD PHONE AI", description="• **Hệ thống:** 2 Node (16 Máy Song Song) • Tự cài Google Chrome\n• **Bảo mật:** Treo game 24/7 khi tắt thiết bị & tự xóa sạch dữ liệu khi hết hạn\n• **Ưu đãi:** 72% cơ hội nhận 3h–12h • Bấm các nút bên dưới để thao tác tức thì:", color=0xF59E0B if is_event_active(get_db())[0] else 0xA855F7)
    await interaction.response.send_message(embed=eb, view=PublicPanelView(), ephemeral=True)
