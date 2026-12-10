import ast

ag = open("redroid_agent.py", encoding="utf-8").read()
if "proxy_pool_manager" not in ag:
    ag = "from proxy_pool_manager import assign_proxy_for_vm, apply_proxy_to_container, release_proxy\n" + ag
    # Tự động gắn Proxy ngay sau khi container được khởi chạy bằng docker run
    ag = ag.replace(
        'subprocess.check_output(cmd',
        '_px = assign_proxy_for_vm(name if "name" in locals() else "vm")\n        out = subprocess.check_output(cmd'
    )
    ag = ag.replace(
        'return {"ok": True',
        'if "_px" in locals() and _px: apply_proxy_to_container(name if "name" in locals() else out.decode().strip(), _px)\n        return {"ok": True, "proxy_assigned": bool(locals().get("_px"))}'
    )
    ast.parse(ag)
    open("redroid_agent.py", "w", encoding="utf-8").write(ag)
print("PER_VM_SOCKS5_PROXY_ENGINE_READY")
