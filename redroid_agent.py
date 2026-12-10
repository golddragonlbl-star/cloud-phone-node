import os, time, traceback
VMS = globals().get("VMS", {})
from proxy_pool_manager import get_next_proxy, apply_proxy_to_container_bg
import os, random, subprocess, time, threading, re, socket, shutil
from fastapi import FastAPI, Request, HTTPException

app = FastAPI()
VMS = {}
MAX_VMS = 999
NODE_SECRET = "CloudPhone2026"
ISO_PATH = "/workspaces/cloud-phone-node/android.iso"
VIRUS_SIGS = ["xmrig", "kinsing", "kdevtmpfsi", "minerd", "cpuminer", "masscan", "zgrab", "mirai", "tsunami", "ddos", "exploit"]
APK_MALWARE = ["trojan", "spyware", "keylogger", "rat.", "miner", "adware", "hacktool", "stealer", "payload"]
BLOCKED_COUNT = 0


IDLE_LIMIT_SEC = 600

def apply_cpu_mode(rd_name, is_idle):
    try:
        if is_idle:
            subprocess.run(["docker", "update", "--cpus=0.35", "--cpu-shares=256", rd_name], stderr=subprocess.DEVNULL)
        else:
            subprocess.run(["docker", "update", "--cpus=2.0", "--cpu-shares=1024", rd_name], stderr=subprocess.DEVNULL)
    except Exception:
        pass

def get_mem_usage():
    try:
        with open("/proc/meminfo") as f:
            info = dict((l.split(":")[0], int(l.split(":")[1].strip().split()[0])) for l in f if ":" in l)
        return round((1 - info.get("MemAvailable", 1) / info.get("MemTotal", 1)) * 100, 1)
    except Exception:
        return 0.0

def ai_antivirus_scan():
    global BLOCKED_COUNT
    killed = []
    for line in subprocess.getoutput("ps -eo pid,comm,args --no-headers").splitlines():
        if any(sig in line.lower() for sig in VIRUS_SIGS):
            parts = line.strip().split()
            if parts and parts[0].isdigit() and int(parts[0]) != os.getpid():
                try:
                    os.kill(int(parts[0]), 9)
                    killed.append(f"HostPID:{parts[0]}")
                    BLOCKED_COUNT += 1
                except Exception:
                    pass
    for d in ["/dev/shm", "/var/tmp"]:
        if os.path.isdir(d):
            for fn in os.listdir(d):
                if any(sig in fn.lower() for sig in VIRUS_SIGS):
                    fp = os.path.join(d, fn)
                    try:
                        shutil.rmtree(fp, ignore_errors=True) if os.path.isdir(fp) else os.remove(fp)
                        killed.append(f"File:{fn}")
                        BLOCKED_COUNT += 1
                    except Exception:
                        pass
    for rd in list(VMS.keys()):
        for line in subprocess.getoutput(f"docker exec {rd} adb shell pm list packages -3 2>/dev/null").splitlines():
            pkg = line.replace("package:", "").strip()
            if pkg and any(kw in pkg.lower() for kw in APK_MALWARE):
                subprocess.run(["docker", "exec", rd, "adb", "uninstall", pkg], stderr=subprocess.DEVNULL)
                killed.append(f"{rd}:{pkg}")
                BLOCKED_COUNT += 1
    return killed

def ai_watchdog_loop():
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
                continue
            if now - info.get("last_touch", now) >= IDLE_LIMIT_SEC and not info.get("idle_opt", False):
                apply_cpu_mode(k, True)
                info["idle_opt"] = True
                subprocess.run(["sync"], stderr=subprocess.DEVNULL)
                try:
                    with open("/proc/sys/vm/drop_caches", "w") as f: f.write("3\n")
                except Exception: pass
        for cname in subprocess.getoutput("docker ps -a --filter name=rd_ --format {{.Names}}").splitlines():
            cname = cname.strip()
            if cname and cname not in VMS:
                subprocess.run(["docker", "rm", "-f", cname], stderr=subprocess.DEVNULL)
        ai_antivirus_scan()
        if get_mem_usage() > 78.0:
            subprocess.run(["sync"], stderr=subprocess.DEVNULL)
            try:
                with open("/proc/sys/vm/drop_caches", "w") as f: f.write("3\n")
            except Exception:
                pass

threading.Thread(target=ai_watchdog_loop, daemon=True).start()

def wait_port_fast(port, timeout=2):
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=2):
                return True
        except OSError:
            time.sleep(0.4)
    return False

@app.get("/")
@app.get("/health")
def health():
    return {
        "ok": True, "active": len(VMS), "max": "UNLIMITED",
        "ram_percent": get_mem_usage(), "iso_ready": os.path.exists(ISO_PATH),
        "ai_watchdog": "ACTIVE", "ai_antivirus": "ACTIVE", "threats_blocked": BLOCKED_COUNT
    }


def genymotion_create_instance(name="PKCloud-S24"):
    import os, requests
    tk=os.environ.get("GENYMOTION_API_TOKEN","").strip()
    if not tk: return {"ok":False,"detail":"Thieu GENYMOTION_API_TOKEN"}
    h={"x-api-token":tk,"Content-Type":"application/json","Accept":"application/json"}
    try:
        r=requests.get("https://geny.io",headers=h,timeout=15)
        if r.status_code>=400: return {"ok":False,"detail":f"Genymotion API ({r.status_code}): {r.text[:160]}"}
        data=r.json(); items=data if isinstance(data,list) else data.get("results",data.get("items",[]))
        if not items: return {"ok":False,"detail":"Tai khoan Genymotion chua duoc duyet dung thu hoac chua co thiet bi"}
        t=next((x for x in items if "samsung" in str(x).lower() or "galaxy" in str(x).lower()),items[0])
        r2=requests.post("https://api.geny.io/cloud/v1/instances",headers=h,json={"recipe_uuid":t["uuid"],"name":name,"max_run_duration":3600},timeout=20)
        if r2.status_code>=400: return {"ok":False,"detail":f"Tao may ({r2.status_code}): {r2.text[:160]}"}
        res=r2.json(); uid=res.get("uuid") or res.get("id") or "gm-ok"
        return {"ok":True,"instance_uuid":uid,"device":t.get("name","Genymotion Cloud")}
    except Exception as ex: return {"ok":False,"detail":f"Genymotion Err: {str(ex)[:160]}"}

@app.post("/action/{vm_id}")
async def vm_action(vm_id: str, req: Request):
    try: d = await req.json()
    except Exception: d = {}
    act = d.get("action", "")
    rd_name = "rd_" + vm_id.replace("-", "_")
    if rd_name in VMS:
        VMS[rd_name]["last_touch"] = time.time()
        if VMS[rd_name].get("idle_opt", False):
            apply_cpu_mode(rd_name, False)
            VMS[rd_name]["idle_opt"] = False
    if act == "touch":
        return {"ok": True, "mode": "ACTIVE", "msg": "AI: Phat hien nguoi choi dang tuong tac (100% CPU)"}
    if act == "scan_virus":
        threats = ai_antivirus_scan()
        if threats:
            return {"ok": True, "msg": f"AI da tieu diet {len(threats)} ma doc: {', '.join(threats)}"}
        return {"ok": True, "msg": f"AI Quet Virus: An toan 100% (Da chan: {BLOCKED_COUNT})"}
    if act == "boost":
        subprocess.run(["docker", "container", "prune", "-f"], stderr=subprocess.DEVNULL)
        subprocess.run(["sync"], stderr=subprocess.DEVNULL)
        try:
            with open("/proc/sys/vm/drop_caches", "w") as f: f.write("3\n")
        except Exception: pass
        return {"ok": True, "msg": f"AI da don RAM! RAM hien tai: {get_mem_usage()}%"}
    key_map = {"back": "KEYCODE_BACK", "home": "KEYCODE_HOME", "recents": "KEYCODE_APP_SWITCH", "vol_up": "KEYCODE_VOLUME_UP", "vol_down": "KEYCODE_VOLUME_DOWN", "wake": "KEYCODE_WAKEUP"}
    if act in key_map:
        subprocess.Popen(["docker", "exec", rd_name, "adb", "shell", "input", "keyevent", key_map[act]], stderr=subprocess.DEVNULL)
        return {"ok": True, "msg": f"Da gui lenh {act}"}
    return {"ok": True, "msg": "Da thuc thi"}
    
@app.post("/provision")
async def create_provision_safe(req: Request):
    try:
        if os.environ.get("GENYMOTION_API_TOKEN", "").strip():
            gm = genymotion_create_instance(f"PKCloud-{int(time.time())}")
            if not gm.get("ok"):
                raise HTTPException(status_code=500, detail=gm.get("detail", "Lỗi Genymotion SaaS"))
            vid = gm["instance_uuid"]
            VMS[vid] = {"exp": time.time() + 3600, "device": gm.get("device")}
            return {"ok": True, "vm_id": vid, "id": vid, "rd_name": vid, "web_url": f"https://geny.io{vid}"}
        raise HTTPException(status_code=500, detail="Chua tim thay GENYMOTION_API_TOKEN tren Render!")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Node Err: {type(e).__name__}: {str(e)[:150]}")


@app.post("/vms/create")
async def vms_create_gm(req: Request):
    if os.environ.get("GENYMOTION_API_TOKEN","").strip():
        gm=genymotion_create_instance()
        if not gm.get("ok"): raise HTTPException(500, gm.get("detail","Err"))
        v=gm["instance_uuid"]
        return {"ok":True,"vm_id":v,"id":v,"rd_name":v,"web_url":f"https://geny.io{v}"}
    raise HTTPException(500,"Thieu GENYMOTION_API_TOKEN")
