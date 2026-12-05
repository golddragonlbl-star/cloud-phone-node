import os, random, subprocess, time, threading
from fastapi import FastAPI, Request, HTTPException
app = FastAPI()
VMS = {}
MAX_VMS = 3

def cleanup_loop():
    while True:
        time.sleep(20)
        now = time.time()
        for k, exp in list(VMS.items()):
            if exp <= now:
                subprocess.run(["docker","rm","-f",k])
                VMS.pop(k, None)

threading.Thread(target=cleanup_loop, daemon=True).start()

@app.get("/health")
def health(): return {"ok": True, "active": len(VMS), "max": MAX_VMS}

@app.post("/vms/create")
@app.post("/autoclick")
async def create(req: Request):
    if len(VMS) >= MAX_VMS:
        raise HTTPException(status_code=530, detail="Node da day 3/3 may chay song song, vui long cho may het han!")
    d = await req.json()
    vid = d.get("vm_id","CP-"+str(random.randint(100000,999999)))
    rd_name = "rd_" + vid.replace("-","_")
    port = random.randint(16100, 16900)
    subprocess.run(["docker","run","-d","--name",rd_name,"--device","/dev/kvm","-p",f"{port}:6080","-e","EMULATOR_DEVICE=Samsung Galaxy S6","-e","WEB_VNC=true","budtmo/docker-android:emulator_11.0"],check=True)
    host = os.getenv("CODESPACE_NAME","shiny-adventure-rr75x46jpv93wx5p")
    subprocess.Popen(["bash","-c",f"sleep 4 && gh codespace ports visibility {port}:public -c {host}"]); _unused=(["gh","codespace","ports","visibility",f"{port}:public","-c",host])
    web_url = f"https://{host}-{port}.app.github.dev/vnc.html?autoconnect=true&resize=scale"
    VMS[rd_name] = time.time() + int(d.get("minutes",60))*60
    return {"rd_name":rd_name,"port":port,"web_url":web_url,"url":web_url}
