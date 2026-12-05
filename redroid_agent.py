import os, random, subprocess, time, threading, re, socket
from fastapi import FastAPI, Request, HTTPException

app = FastAPI()
VMS = {}
MAX_VMS = 3
NODE_SECRET = "CloudPhone2026"
ISO_PATH = "/workspaces/cloud-phone-node/android.iso"

def cleanup_loop():
    while True:
        time.sleep(15)
        now = time.time()
        for k, info in list(VMS.items()):
            if info["exp"] <= now:
                subprocess.run(["docker", "rm", "-f", k], stderr=subprocess.DEVNULL)
                if info.get("cf"):
                    try: info["cf"].terminate()
                    except Exception: pass
                VMS.pop(k, None)

threading.Thread(target=cleanup_loop, daemon=True).start()

def wait_port_fast(port, timeout=20):
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=1):
                return True
        except OSError:
            time.sleep(0.4)
    return False

@app.get("/")
@app.get("/health")
def health():
    return {
        "ok": True,
        "active": len(VMS),
        "max": MAX_VMS,
        "iso_ready": os.path.exists(ISO_PATH),
        "secured": True
    }

@app.post("/provision")
@app.post("/vms/create")
async def create(req: Request):
    sec = req.headers.get("x-secret") or req.headers.get("X-API-Key") or ""
    if NODE_SECRET and sec != NODE_SECRET:
        raise HTTPException(status_code=403, detail="Unauthorized: Sai ma khoa!")
    if not os.path.exists(ISO_PATH) or os.path.getsize(ISO_PATH) < 500_000_000:
        raise HTTPException(status_code=500, detail="Thieu file he dieu hanh android.iso!")
    if len(VMS) >= MAX_VMS:
        raise HTTPException(status_code=530, detail="Node da day 3/3 may chay song song!")
    try:
        d = await req.json()
    except Exception:
        d = {}

    vid = req.query_params.get("vm_id") or d.get("vm_id") or ("CP-" + str(random.randint(100000, 999999)))
    rd_name = "rd_" + vid.replace("-", "_")
    subprocess.run(["docker", "rm", "-f", rd_name], stderr=subprocess.DEVNULL)

    port = random.randint(16100, 16900)
    subprocess.run([
        "docker", "run", "-d", "--name", rd_name,
        "--privileged", "--device", "/dev/kvm",
        "-p", f"127.0.0.1:{port}:8006",
        "-v", f"{ISO_PATH}:/boot.iso:ro",
        "-e", "RAM_SIZE=2G",
        "-e", "CPU_CORES=2",
        "-e", "DISK_SIZE=6G",
        "-e", "VGA=std",
        "qemux/qemu"
    ], check=True)

    if not wait_port_fast(port, timeout=20):
        subprocess.run(["docker", "rm", "-f", rd_name], stderr=subprocess.DEVNULL)
        raise HTTPException(status_code=500, detail="May ao khong mo duoc cong 8006!")

    cf = subprocess.Popen(
        ["./cloudflared", "tunnel", "--no-autoupdate", "--protocol", "http2", "--url", f"http://127.0.0.1:{port}"],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
    )
    web_url = ""
    deadline = time.time() + 15
    while time.time() < deadline:
        line = cf.stdout.readline()
        if not line:
            break
        m = re.search(r"https://[a-z0-9-]+\.trycloudflare\.com", line)
        if m:
            web_url = m.group(0)
            break

    if not web_url:
        subprocess.run(["docker", "rm", "-f", rd_name], stderr=subprocess.DEVNULL)
        try: cf.terminate()
        except Exception: pass
        raise HTTPException(status_code=500, detail="Khong tao duoc duong ham Cloudflare Tunnel!")

    VMS[rd_name] = {
        "exp": time.time() + int(d.get("minutes", 60)) * 60,
        "cf": cf,
        "port": port
    }
    return {
        "ok": True,
        "vm_id": vid,
        "id": vid,
        "rd_name": rd_name,
        "port": port,
        "web_url": web_url,
        "url": web_url
    }
