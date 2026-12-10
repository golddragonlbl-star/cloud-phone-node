import glob, json, os, subprocess, time
BOARD = ".sys_core/ai_task_board.json"
ROLES = {
    "ai_autonomous_architect.py": "Tong Tu Lenh: Dieu phoi & giam sat nhip tim",
    "ai_qa_and_fixer_mesh.py": "Ban Kiem Thu QA & Sua Loi Tu Dong",
    "ai_immortal_overlord.py": "Ban Cap Cuu: Giu cong 8080 & 10000",
    "ai_secretary.py": "Ban Giao Dien & Chong Day O Dia"
}
while True:
    ais = sorted(set(glob.glob(".sys_core/ai_*.py") + glob.glob("ai_*.py")))
    b = {"updated_at": time.strftime("%H:%M:%S"), "total_ais": len(ais), "assignments": {}}
    for i, p in enumerate(ais, 1):
        n = os.path.basename(p)
        if n == "ai_swarm_dispatcher.py": continue
        if subprocess.run(["pgrep", "-f", p], capture_output=True).returncode != 0:
            subprocess.Popen(f"nohup python3 {p} >/dev/null 2>&1 &", shell=True)
        b["assignments"][n] = {"task": ROLES.get(n, f"Ban Chuyen Trach {i}: Ho tro nen"), "status": "RUNNING"}
    json.dump(b, open(BOARD, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    time.sleep(5)
