from fastapi import FastAPI, Header, HTTPException
import subprocess, re, psutil, random, string, time, re, os, threading

app = FastAPI()
SECRET = "CloudPhone2026"
MAX_VMS = 12
CHROME_APK = "/tmp/chrome.apk"
AFK_STATE = {}

def gen_id(n=6):
    return "".join(random.choices(string.ascii_lowercase + string.digits, k=n))

def running_vms():
    r = subprocess.run(["docker", "ps", "--filter", "name=rd_", "--format", "{{.Names}}"], capture_output=True, text=True)
    return [x.strip() for x in r.stdout.splitlines() if x.strip()]

def has_active_viewer(rd_name: str) -> bool:
    r = subprocess.run(["docker", "exec", rd_name, "sh", "-c", "netstat -tn 2>/dev/null | grep :6080 | grep -q ESTABLISHED"], stderr=subprocess.DEVNULL)
    return r.returncode == 0

def setup_vm_background(rd_name: str):
    if not os.path.exists(CHROME_APK):
        subprocess.run([
            "curl", "-L", "-s",
            "https://github.com",
            "-o", CHROME_APK
        ], timeout=80)
    for _ in range(45):
        time.sleep(2)
        chk = subprocess.run(["docker", "exec", rd_name, "adb", "shell", "getprop", "sys.boot_completed"], capture_output=True, text=True)
        if chk.stdout.strip() == "1":
            break
    cmds = [
        ["svc", "power", "stayon", "true"],
        ["settings", "put", "system", "screen_off_timeout", "2147483647"],
        ["settings", "put", "global", "window_animation_scale", "0"],
        ["settings", "put", "global", "transition_animation_scale", "0"],
        ["settings", "put", "global", "animator_duration_scale", "0"],
        ["cmd", "netpolicy", "set", "restrict-background", "true"], ["wm", "size", "360x640"], ["wm", "density", "120"]
    ]
    for c in cmds:
        subprocess.run(["docker", "exec", rd_name, "adb", "shell", *c], stderr=subprocess.DEVNULL)
    if os.path.exists(CHROME_APK) and os.path.getsize(CHROME_APK) > 5000000:
        subprocess.run(["docker", "cp", CHROME_APK, f"{rd_name}:/tmp/chrome.apk"], stderr=subprocess.DEVNULL)
        subprocess.run(["docker", "exec", rd_name, "adb", "install", "-r", "/tmp/chrome.apk"], stderr=subprocess.DEVNULL)

def auto_guardian_loop():
    while True:
        time.sleep(15)
        try:
            vms = running_vms()
            active_set = set(vms)
            for k in list(AFK_STATE.keys()):
                if k not in active_set:
                    AFK_STATE.pop(k, None)
            for vm in vms:
                viewing = has_active_viewer(vm)
                prev_afk = AFK_STATE.get(vm, False)
                if not viewing and not prev_afk:
                    subprocess.run(["docker", "exec", vm, "adb", "shell", "wm", "size", "240x426"], stderr=subprocess.DEVNULL)
                    subprocess.run(["docker", "exec", vm, "adb", "shell", "wm", "density", "80"], stderr=subprocess.DEVNULL)
                    AFK_STATE[vm] = True
                elif viewing and prev_afk:
                    subprocess.run(["docker", "exec", vm, "adb", "shell", "wm", "size", "360x640"], stderr=subprocess.DEVNULL)
                    subprocess.run(["docker", "exec", vm, "adb", "shell", "wm", "density", "120"], stderr=subprocess.DEVNULL)
                    AFK_STATE[vm] = False
            mem = psutil.virtual_memory()
            if mem.percent > 85 and vms:
                subprocess.run(["sh", "-c", "sync; echo 3 > /proc/sys/vm/drop_caches"], stderr=subprocess.DEVNULL)
                for vm in vms:
                    subprocess.run(["docker", "exec", vm, "adb", "shell", "pm", "trim-caches", "128M"], stderr=subprocess.DEVNULL)
        except Exception:
            pass

threading.Thread(target=auto_guardian_loop, daemon=True).start()


AUTOCLICK_VMS = set()

def autoclick_loop():
    while True:
        time.sleep(9)
        vms = set(running_vms())
        for vm in list(AUTOCLICK_VMS):
            if vm not in vms:
                AUTOCLICK_VMS.discard(vm)
                continue
            x = (180 if AFK_STATE.get(vm) else 270) + random.randint(-15, 15)
            y = (320 if AFK_STATE.get(vm) else 480) + random.randint(-15, 15)
            subprocess.run(["docker", "exec", vm, "adb", "shell", "input", "tap", str(x), str(y)], stderr=subprocess.DEVNULL)

threading.Thread(target=autoclick_loop, daemon=True).start()

@app.post("/autoclick")
def toggle_autoclick(rd_name: str, enable: bool = True, x_secret: str = Header(None)):
    if x_secret != SECRET:
        raise HTTPException(403, "Invalid secret")
    if enable:
        AUTOCLICK_VMS.add(rd_name)
    else:
        AUTOCLICK_VMS.discard(rd_name)
    if host: subprocess.Popen(["gh","codespace","ports","visibility",f"{port}:public","-c",host],stderr=subprocess.DEVNULL)
    return {"rd_name": rd_name, "autoclick": enable}

@app.get("/health")
def health(x_secret: str = Header(None)):
    if x_secret != SECRET:
        raise HTTPException(403, "Invalid secret")
    return {"status": "ok", "running": len(running_vms()), "max": MAX_VMS, "ram_free_gb": round(psutil.virtual_memory().available / (1024**3), 2)}

@app.post("/provision")
def provision(user_id: str, tier: str = "standard", x_secret: str = Header(None)):
    if x_secret != SECRET:
        raise HTTPException(403, "Invalid secret")
    if len(running_vms()) >= MAX_VMS:
        raise HTTPException(503, "Node full")
    ram_map = {"standard": "800m", "pro": "800m", "vip": "1200m"}
    cpu_map = {"standard": "0.18", "pro": "0.22", "vip": "0.25"}
    cid = gen_id()
    rd_name = f"rd_{cid}"
    port = random.randint(12080, 16999)
    kvm_args = ["--device", "/dev/kvm"] if os.path.exists("/dev/kvm") else []
    r1 = subprocess.run([
        "docker", "run", "-d", "--privileged", "--restart", "unless-stopped",
        "--shm-size=1g", *kvm_args, "--name", rd_name,
        "--memory", ram_map.get(tier, "800m"), "--cpus", cpu_map.get(tier, "0.3"),
        "-p", f"{port}:6080",
        "-e", "EMULATOR_DEVICE=Nexus 5", "-e", "WEB_VNC=true",
        "redroid/redroid:13.0.0-latest"
    ], capture_output=True, text=True)
    if r1.returncode != 0:
        raise HTTPException(500, f"Docker err: {r1.stderr[:200]}")
    threading.Thread(target=setup_vm_background, args=(rd_name,), daemon=True).start()
    log_f = f"/tmp/cf_{cid}.log"
    p = subprocess.Popen(["./cloudflared", "tunnel", "--url", f"http://localhost:{port}"], stdout=open(log_f, "w"), stderr=subprocess.STDOUT)
    web_url = ""
    for _ in range(16):
        time.sleep(0.5)
        txt = open(log_f, errors="ignore").read()
        m = re.search(r"https://[a-zA-Z0-9.-]+\.trycloudflare\.com", txt)
        if m:
            web_url = m.group(0)
            break
    if not web_url:
        host = os.environ.get("CODESPACE_NAME", "")
        web_url = f"https://{host}-{port}.app.github.dev" if host else f"http://localhost:{port}"
    return {"rd_name": rd_name, "web_name": str(p.pid), "web_url": web_url, "port": port}

@app.post("/destroy")
def destroy(rd_name: str, web_name: str = "", x_secret: str = Header(None)):
    if x_secret != SECRET:
        raise HTTPException(403, "Invalid secret")
    AFK_STATE.pop(rd_name, None)
    subprocess.run(["docker", "rm", "-f", "-v", rd_name], stderr=subprocess.DEVNULL)
    if web_name.isdigit():
        subprocess.run(["kill", "-9", web_name], stderr=subprocess.DEVNULL)
    subprocess.run(["docker", "volume", "prune", "-f"], stderr=subprocess.DEVNULL)
    return {"deleted": rd_name, "wiped": True}
