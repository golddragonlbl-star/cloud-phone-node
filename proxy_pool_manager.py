import os, subprocess, threading, time

PROXY_FILE = "/workspaces/cloud-phone-node/proxies.txt"
_IDX_LOCK = threading.Lock()
_CUR_IDX = 0

def parse_proxy(raw: str):
    raw = raw.strip()
    if not raw or raw.startswith("#"): return None
    proto = "socks5"
    if "://" in raw: proto, raw = raw.split("://", 1)
    user = pwd = host = port = ""
    if "@" in raw:
        auth, addr = raw.rsplit("@", 1)
        if ":" in auth: user, pwd = auth.split(":", 1)
        host, port = addr.split(":", 1)
    else:
        parts = raw.split(":")
        if len(parts) == 2: host, port = parts
        elif len(parts) == 4: host, port, user, pwd = parts
    if not host or not port: return None
    return {"proto": proto.lower(), "host": host, "port": port, "user": user, "pwd": pwd}

def get_next_proxy():
    global _CUR_IDX
    if not os.path.exists(PROXY_FILE): return None
    lines = [l.strip() for l in open(PROXY_FILE, encoding="utf-8") if l.strip() and not l.strip().startswith("#")]
    if not lines: return None
    with _IDX_LOCK:
        picked = lines[_CUR_IDX % len(lines)]
        _CUR_IDX += 1
    return parse_proxy(picked)

def apply_proxy_to_container_bg(cid: str, proxy: dict):
    if not proxy: return
    def _worker():
        for _ in range(12):
            time.sleep(2)
            chk = subprocess.run(["docker", "exec", cid, "getprop", "sys.boot_completed"], capture_output=True, text=True)
            if chk.stdout.strip() == "1": break
        if proxy["proto"].startswith("http"):
            subprocess.run(["docker", "exec", cid, "settings", "put", "global", "http_proxy", f"{proxy['host']}:{proxy['port']}"], capture_output=True)
        else:
            subprocess.run(["docker", "exec", cid, "settings", "put", "global", "http_proxy", ":0"], capture_output=True)
            subprocess.run(["docker", "exec", cid, "setprop", "net.socks5.host", proxy["host"]], capture_output=True)
            subprocess.run(["docker", "exec", cid, "setprop", "net.socks5.port", proxy["port"]], capture_output=True)
    threading.Thread(target=_worker, daemon=True).start()
