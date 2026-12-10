import os, re, time, subprocess, urllib.request, json

NODE_NAME = os.environ.get("NODE_NAME", "Node-01")
BOT_URL = "https://onrender.com"
SECRET = "CloudPhone2026"
last_clean = 0

while True:
    try:
        if subprocess.run(["pgrep", "-f", "uvicorn redroid_agent"], stdout=subprocess.DEVNULL).returncode != 0:
            subprocess.Popen(["uvicorn", "redroid_agent:app", "--host", "0.0.0.0", "--port", "8080", "--log-level", "error"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(2)
        if subprocess.run(["pgrep", "-f", "cloudflared tunnel"], stdout=subprocess.DEVNULL).returncode != 0:
            if os.path.exists("cf_node.log"): os.remove("cf_node.log")
            subprocess.Popen(["./cloudflared", "tunnel", "--url", "http://localhost:8080"], stdout=open("cf_node.log", "w"), stderr=subprocess.STDOUT)
            time.sleep(5)
        if os.path.exists("cf_node.log"):
            m = re.search(r"https://[a-zA-Z0-9.-]+\.trycloudflare\.com", open("cf_node.log", errors="ignore").read())
            if m:
                req = urllib.request.Request(BOT_URL, data=json.dumps({"name": NODE_NAME, "url": m.group(0)}).encode(), headers={"Content-Type": "application/json", "x-secret": SECRET}, method="POST")
                urllib.request.urlopen(req, timeout=8)
        if time.time() - last_clean > 600:
            subprocess.run(["docker", "container", "prune", "-f"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            last_clean = time.time()
    except Exception:
        pass
    time.sleep(25)
