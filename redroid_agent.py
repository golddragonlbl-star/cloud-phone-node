import os, random, subprocess, time
from fastapi import FastAPI, Request
app = FastAPI()
VMS = {}

@app.get("/health")
def health(): return {"ok": True}

@app.post("/vms/create")
@app.post("/autoclick")
async def create(req: Request):
    d = await req.json()
    vid = d.get("vm_id","CP-"+str(random.randint(100000,999999)))
    rd_name = "rd_" + vid.replace("-","_")
    port = random.randint(16100, 16900)
    subprocess.run(["docker","run","-d","--name",rd_name,"--device","/dev/kvm","-p",f"{port}:6080","-e","EMULATOR_DEVICE=Nexus 5","-e","WEB_VNC=true","-e","EMULATOR_ADDITIONAL_ARGS=-no-boot-anim -gpu swiftshader_indirect -memory 2048","budtmo/docker-android:emulator_11.0"],check=True)
    host = os.getenv("CODESPACE_NAME","shiny-adventure-rr75x46jpv93wx5p")
    subprocess.Popen(["gh","codespace","ports","visibility",f"{port}:public","-c",host])
    web_url = f"https://{host}-{port}.app.github.dev/vnc.html?autoconnect=true&resize=scale"
    VMS[rd_name] = time.time() + int(d.get("minutes",60))*60
    return {"rd_name":rd_name,"port":port,"web_url":web_url,"url":web_url}
