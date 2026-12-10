import ast, os, re

b = open("bot.py", encoding="utf-8").read()

# 1. Tìm xem trong backups/ có bản nào chưa bị lỗi function render(vs) tràn ra ngoài không
restored_from_bak = False
if os.path.exists("backups"):
    for bak in sorted(os.listdir("backups"), reverse=True):
        if bak.startswith("bot.py."):
            cand = open(os.path.join("backups", bak), encoding="utf-8").read()
            if "async def web_cloud_app" in cand and "{{{{" not in cand:
                m_bak = re.search(r'(async def web_cloud_app\(.*?\n)(?=\n(?:async def |def |app\.router))', cand, flags=re.S)
                m_cur = re.search(r'(async def web_cloud_app\(.*?\n)(?=\n(?:async def |def |app\.router))', b, flags=re.S)
                if m_bak and m_cur:
                    new_b = b[:m_cur.start()] + m_bak.group(1) + b[m_cur.end():]
                    ast.parse(new_b)
                    open("bot.py", "w", encoding="utf-8").write(new_b)
                    print("RESTORED_EXACT_UI_FROM_BACKUP:", bak)
                    restored_from_bak = True
                    break

# 2. Nếu chưa có backup cũ hơn, xuất lại chuẩn giao diện HTML/JS của PK cloud đúng như 2 ảnh mẫu (dùng chuỗi thường, không f-string để không bao giờ lỗi ngoặc nhọn)
if not restored_from_bak:
    clean_func = '''async def web_cloud_app(request):
    html = """<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>PK cloud • Điện thoại đám mây Android</title>
<style>
*{box-sizing:border-box;font-family:system-ui,-apple-system,sans-serif}
body{margin:0;min-height:100vh;background:radial-gradient(circle at top,#0f172a,#050811);color:#f8fafc;overflow-x:hidden}
.hid{display:none!important}
.badge-season{position:fixed;left:16px;bottom:16px;background:rgba(15,23,42,.85);border:1px solid rgba(56,189,248,.35);padding:7px 14px;border-radius:999px;font-size:12px;color:#cbd5e1;z-index:50}
#logBox{min-height:100vh;display:flex;align-items:center;justify-content:center;padding:20px}
.login-card{width:100%;max-width:410px;background:rgba(15,23,42,.72);backdrop-filter:blur(16px);border:1px solid rgba(56,189,248,.22);border-radius:24px;padding:34px 28px;box-shadow:0 20px 50px rgba(0,0,0,.6)}
.logo-sq{width:54px;height:54px;margin:0 auto 12px;border-radius:16px;background:linear-gradient(135deg,#38bdf8,#6366f1);display:flex;align-items:center;justify-content:center;font-size:26px}
.login-card h1{margin:0;text-align:center;font-size:24px;color:#38bdf8}
.login-card p{margin:6px 0 22px;text-align:center;font-size:13px;color:#94a3b8}
.lbl{display:block;font-size:12px;color:#cbd5e1;margin-bottom:6px;font-weight:600}
.inp{width:100%;padding:12px 14px;border-radius:12px;border:1px solid #1e293b;background:#090d1a;color:#fff;font-size:14px;margin-bottom:16px;outline:none}
.inp:focus{border-color:#38bdf8}
.btn-login{width:100%;padding:13px;border:none;border-radius:12px;background:linear-gradient(90deg,#38bdf8,#6366f1);color:#fff;font-weight:700;font-size:14px;cursor:pointer}
.topbar{height:58px;padding:0 20px;display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid rgba(255,255,255,.06);background:rgba(9,13,26,.85)}
.top-btns button{background:#111827;border:1px solid #1f2937;color:#e2e8f0;padding:8px 14px;border-radius:10px;font-size:12px;cursor:pointer;margin-left:8px}
.workspace{display:grid;grid-template-columns:280px 1fr 270px;gap:20px;max-width:1360px;margin:18px auto;padding:0 20px;align-items:start}
@media(max-width:960px){.workspace{grid-template-columns:1fr}}
.panel{background:rgba(15,23,42,.75);border:1px solid rgba(255,255,255,.07);border-radius:20px;padding:18px}
.pill-live{display:inline-flex;align-items:center;gap:6px;background:rgba(16,185,129,.15);color:#34d399;padding:4px 10px;border-radius:999px;font-size:12px;font-weight:600;margin:8px 0 14px}
.spec-row{display:flex;justify-content:space-between;padding:9px 0;border-bottom:1px solid rgba(255,255,255,.05);font-size:13px}
.spec-row span:first-child{color:#64748b}.spec-row span:last-child{font-weight:600;color:#e2e8f0}
.act-btn{width:100%;padding:11px;border-radius:12px;border:1px solid #1e293b;background:#0b1120;color:#e2e8f0;font-size:13px;font-weight:600;cursor:pointer;margin-top:10px;text-align:center}
.act-btn.pri{background:linear-gradient(90deg,#38bdf8,#6366f1);border:none;color:#fff}
.phone-frame{width:330px;height:660px;margin:0 auto;border-radius:38px;border:8px solid #1e293b;background:#060a14;box-shadow:0 25px 60px rgba(0,0,0,.75);display:flex;flex-direction:column;align-items:center;justify-content:center;position:relative;overflow:hidden}
.ctrl-grp{font-size:11px;color:#64748b;font-weight:700;letter-spacing:.05em;margin:12px 0 8px}
.ctrl-btn{width:100%;padding:10px 12px;border-radius:11px;border:1px solid transparent;background:rgba(255,255,255,.03);color:#cbd5e1;font-size:13px;text-align:left;cursor:pointer;margin-bottom:6px}
.ctrl-btn.active,.ctrl-btn:hover{background:rgba(56,189,248,.14);border-color:rgba(56,189,248,.35);color:#fff}
</style>
</head>
<body>
<div id="logBox">
  <div class="login-card">
    <div class="logo-sq">📱</div>
    <h1>PK cloud</h1>
    <p>Điện thoại đám mây Android – chạy 24/7</p>
    <label class="lbl">Email</label>
    <input id="inEm" class="inp" placeholder="cp...@1nstantmail.org">
    <label class="lbl">Mật khẩu</label>
    <input id="inPw" class="inp" type="password" placeholder="••••••••••••">
    <button class="btn-login" onclick="doLogin()">Đăng nhập thiết bị</button>
    <div id="em" style="color:#f87171;font-size:12px;text-align:center;margin-top:10px"></div>
  </div>
</div>

<div id="appBox" class="hid">
  <div class="topbar">
    <div style="display:flex;align-items:center;gap:10px;font-weight:700;color:#38bdf8"><span style="background:#1d4ed8;padding:4px 8px;border-radius:8px;color:#fff">📱</span> PK cloud</div>
    <div class="top-btns">
      <button onclick="refreshState()">↻ Làm mới trạng thái</button>
      <button onclick="logout()">↪ Đăng xuất</button>
    </div>
  </div>
  <div class="workspace">
    <div class="panel">
      <div id="devName" style="font-size:16px;font-weight:700">Samsung Galaxy S24 Ultra</div>
      <div class="pill-live">● Đang hoạt động 24/7</div>
      <div class="spec-row"><span>Mã máy</span><span id="devId">-</span></div>
      <div class="spec-row"><span>Hệ điều hành</span><span>Android 13</span></div>
      <div class="spec-row"><span>RAM</span><span>12 GB</span></div>
      <div class="spec-row"><span>CPU</span><span>8 nhân</span></div>
      <div class="spec-row"><span>Khu vực</span><span>VN</span></div>
      <button class="act-btn pri" onclick="refreshState()">↻ Khởi động lại máy</button>
      <button class="act-btn" onclick="window.open(location.href,'_blank')">↗ Mở trong tab riêng</button>
      <button class="act-btn" onclick="navigator.clipboard.writeText(location.href)">❐ Sao chép link máy</button>
    </div>
    <div>
      <div class="phone-frame" id="screenBox">
        <div class="logo-sq">📱</div>
        <div style="font-size:18px;font-weight:700;color:#38bdf8">PK cloud</div>
        <div id="connTxt" style="font-size:12px;color:#94a3b8;margin-top:6px">Đang kết nối thiết bị Android...</div>
        <div style="width:140px;height:3px;background:#1e293b;border-radius:9px;margin-top:12px;overflow:hidden"><div style="width:65%;height:100%;background:#38bdf8"></div></div>
      </div>
    </div>
    <div class="panel">
      <div class="ctrl-grp" style="margin-top:0">MÀN HÌNH</div>
      <button class="ctrl-btn active">▯ Chuẩn (Dọc)</button>
      <button class="ctrl-btn">▭ Ngang (Chơi game)</button>
      <button class="ctrl-btn" onclick="document.getElementById('screenBox').requestFullscreen?.()">⛶ Toàn màn hình</button>
      <div class="ctrl-grp">PHÍM CỨNG</div>
      <button class="ctrl-btn">⏻ Nguồn (Power)</button>
      <button class="ctrl-btn">🔊 Tăng âm lượng</button>
      <button class="ctrl-btn">🔉 Giảm âm lượng</button>
      <div class="ctrl-grp">ĐIỀU HƯỚNG</div>
      <button class="ctrl-btn">▢ Đa nhiệm (Recents)</button>
      <button class="ctrl-btn">○ Màn hình chính (Home)</button>
      <button class="ctrl-btn">‹ Quay lại (Back)</button>
      <button class="ctrl-btn" onclick="refreshState()">↻ Tải lại kết nối</button>
    </div>
  </div>
</div>

<div class="badge-season">❄️ Winter Gala • Giáng Sinh</div>

<script>
async function auth(em, pw, save) {
  try {
    const r = await fetch("/api/cloud/login", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({email: em, password: pw})
    });
    const d = await r.json();
    if (d && d.ok) {
      if (save) { localStorage.setItem("cp_em", em); localStorage.setItem("cp_pw", pw); }
      document.getElementById("logBox").classList.add("hid");
      document.getElementById("appBox").classList.remove("hid");
      const v = (d.vms && d.vms[0]) || {};
      if (v.id) document.getElementById("devId").innerText = v.id;
      if (v.name) document.getElementById("devName").innerText = v.name;
    } else {
      document.getElementById("em").innerText = (d && d.msg) || "Sai email hoặc mật khẩu!";
    }
  } catch (e) {
    document.getElementById("em").innerText = "Lỗi kết nối máy chủ!";
  }
}
function doLogin() {
  auth(document.getElementById("inEm").value.trim(), document.getElementById("inPw").value.trim(), true);
}
function logout() {
  localStorage.removeItem("cp_em"); localStorage.removeItem("cp_pw");
  document.getElementById("logBox").classList.remove("hid");
  document.getElementById("appBox").classList.add("hid");
}
function refreshState() {
  const se = localStorage.getItem("cp_em"), sp = localStorage.getItem("cp_pw");
  if (se && sp) auth(se, sp, false);
}
const se = localStorage.getItem("cp_em"), sp = localStorage.getItem("cp_pw");
if (se && sp) { document.getElementById("inEm").value = se; document.getElementById("inPw").value = sp; auth(se, sp, false); }


"""
return web.Response(text=html, content_type="text/html")
'''
m_cur = re.search(r'(async def web_cloud_app(.*?\n)(?=\n(?:async def |def |app.router))', b, flags=re.S)
if m_cur:
new_b = b[:m_cur.start()] + clean_func + b[m_cur.end():]
ast.parse(new_b)
open("bot.py", "w", encoding="utf-8").write(new_b)
print("REBUILT_EXACT_PKCLOUD_UI_OK")
