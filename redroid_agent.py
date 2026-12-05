import os, random, subprocess, time, threading, re, secrets
from fastapi import FastAPI, Request, HTTPException
app = FastAPI()
VMS = {}
MAX_VMS = 3
API_KEY = "ef402a9596817c4bcb7b1cbae43a9f34b91867130674dab2"

def cleanup_loop():
    while True:
        time.sleep(20)
        now = time.time()
        for k, info in list(VMS.items()):
            if info["exp"] <= now:
                subprocess.run(["docker", "rm", "-f", k], stderr=subprocess.DEVNULL)
                if info.get("cf"): info["cf"].terminate()
                VMS.pop(k, None)

threading.Thread(target=cleanup_loop, daemon=True).start()

@app.get("/health")
def health(): return {"ok": True, "active": len(VMS), "max": MAX_VMS, "secured": True}

@app.post("/vms/create")
@app.post("/autoclick")
async def create(req: Request):
    if req.headers.get("X-API-Key") != API_KEY:
        raise HTTPException(status_code=403, detail="Unauthorized: Sai ma khoa API_SECRET_KEY!")
    if len(VMS) >= MAX_VMS:
        raise HTTPException(status_code=530, detail="Node da day 3/3 may chay song song!")
    d = await req.json()
    vid = d.get("vm_id", "CP-" + str(random.randint(100000, 999999)))
    rd_name = "rd_" + vid.replace("-", "_")
    port = random.randint(16100, 16900)
    vnc_pass = secrets.token_urlsafe(10)
    subprocess.run([
        "docker", "run", "-d", "--name", rd_name, "--privileged", "--device", "/dev/kvm",
        "-p", f"{port}:8006", "-v", "/tmp/iso/android.iso:/boot.iso",
        "-e", "RAM_SIZE=2G", "-e", "CPU_CORES=2", "-e", "DISK_SIZE=6G",
        "-e", "VGA=std", "-e", f"PASSWORD={vnc_pass}", "qemux/qemu"
    ], check=True)
    cf = subprocess.Popen(["./cloudflared", "tunnel", "--url", f"http://localhost:{port}"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    web_url = ""
    deadline = time.time() + 15
    while time.time() < deadline:
        line = cf.stdout.readline()
        m = re.search(r"https://[a-z0-9-]+\.trycloudflare\.com", line)
        if m:
            web_url = m.group(0)
            break
    if not web_url:
        host = os.getenv("CODESPACE_NAME", "shiny-adventure-rr75x46jpv93wx5p")
        web_url = f"https://{host}-{port}.app.github.dev/"
    sep = "&" if "?" in web_url else "?"
    full_url = f"{web_url}{sep}password={vnc_pass}"
    VMS[rd_name] = {"exp": time.time() + int(d.get("minutes", 60)) * 60, "cf": cf}
    return {"rd_name": rd_name, "port": port, "web_url": full_url, "url": full_url}
