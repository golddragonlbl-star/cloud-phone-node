from fastapi import FastAPI, Header, HTTPException
import subprocess, psutil, random, string, time, re, os, threading

app = FastAPI()
SECRET = "CloudPhone2026"
MAX_VMS = 4
CHROME_APK = "/tmp/chrome.apk"

def gen_id(n=6):
    return "".join(random.choices(string.ascii_lowercase + string.digits, k=n))

def running_vms():
    r = subprocess.run(["docker", "ps", "--filter", "name=rd_", "--format", "{{.Names}}"], capture_output=True, text=True)
    return [x.strip() for x in r.stdout.splitlines() if x.strip()]

def setup_vm_background(rd_name: str):
    if not os.path.exists(CHROME_APK):
        subprocess.run([
            "curl", "-L", "-s",
            "https://github.com",
            "-o", CHROME_APK
        ], timeout=120)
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
        ["cmd", "netpolicy", "set", "restrict-background", "true"]
    ]
    for c in cmds:
        subprocess.run(["docker", "exec", rd_name, "adb", "shell", *c], stderr=subprocess.DEVNULL)
    if os.path.exists(CHROME_APK) and os.path.getsize(CHROME_APK) > 5000000:
        subprocess.run(["docker", "cp", CHROME_APK, f"{rd_name}:/tmp/chrome.apk"], stderr=subprocess.DEVNULL)
        subprocess.run(["docker", "exec", rd_name, "adb", "install", "-r", "/tmp/chrome.apk"], stderr=subprocess.DEVNULL)

def auto_guardian_loop():
    while True:
        time.sleep(30)
        try:
            mem = psutil.virtual_memory()
            vms = running_vms()
            if mem.percent > 82 and vms:
                subprocess.run(["sh", "-c", "sync; echo 3 > /proc/sys/vm/drop_caches"], stderr=subprocess.DEVNULL)
                for vm in vms:
                    subprocess.run(["docker", "exec", vm, "adb", "shell", "am", "kill-all"], stderr=subprocess.DEVNULL)
                    subprocess.run(["docker", "exec", vm, "adb", "shell", "pm", "trim-caches", "256M"], stderr=subprocess.DEVNULL)
        except Exception:
            pass

threading.Thread(target=auto_guardian_loop, daemon=True).start()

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
    ram_map = {"standard": "1800m", "pro": "2300m", "vip": "2800m"}
    cpu_map = {"standard": "0.6", "pro": "0.8", "vip": "1.0"}
    cid = gen_id()
    rd_name = f"rd_{cid}"
    port = random.randint(16080, 16999)
    kvm_args = ["--device", "/dev/kvm"] if os.path.exists("/dev/kvm") else []
    r1 = subprocess.run([
        "docker", "run", "-d", "--privileged", "--restart", "unless-stopped",
        "--shm-size=1g", *kvm_args, "--name", rd_name,
        "--memory", ram_map.get(tier, "1800m"), "--cpus", cpu_map.get(tier, "0.6"),
        "-p", f"{port}:6080",
        "-e", "EMULATOR_DEVICE=Nexus 5", "-e", "WEB_VNC=true",
        "budtmo/docker-android:emulator_9.0"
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
    subprocess.run(["docker", "rm", "-f", "-v", rd_name], stderr=subprocess.DEVNULL)
    if web_name.isdigit():
        subprocess.run(["kill", "-9", web_name], stderr=subprocess.DEVNULL)
    subprocess.run(["docker", "volume", "prune", "-f"], stderr=subprocess.DEVNULL)
    return {"deleted": rd_name, "wiped": True}
