import ast, os, re, json

def commander_heal():
    # 1. AI Code Auditor: Sửa sạch lỗi dấu \" và thụt lề tại bot.py
    lines = open("bot.py", encoding="utf-8").readlines()
    for i, line in enumerate(lines):
        if 'node = {' in line and 'node-1' in line:
            indent = len(lines[i-1]) - len(lines[i-1].lstrip()) if i > 0 else 4
            lines[i] = " " * (indent + 4) + 'node = {"id": "node-1", "name": "PK-Node-01", "url": "http://127.0.0.1:10000", "secret": NODE_SECRET, "max_vms": 99, "active": True}\n'
    code = "".join(lines)
    open("bot.py", "w", encoding="utf-8").write(code)
    ast.parse(code)

    # 2. AI Cluster Director: Đồng bộ thông số node vào cloud_db.json
    if os.path.exists("cloud_db.json"):
        d = json.load(open("cloud_db.json", encoding="utf-8"))
        d["nodes"] = [{"id": "node-1", "name": "PK-Node-01", "url": "http://127.0.0.1:10000", "max_vms": 99, "active": True}]
        json.dump(d, open("cloud_db.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)

if __name__ == "__main__":
    commander_heal()
    print("AI_COMMANDER_HEALED_AND_ONLINE")
