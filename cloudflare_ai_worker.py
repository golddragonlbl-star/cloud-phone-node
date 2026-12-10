import os, asyncio, aiohttp

CF_MODELS = {
    "coder": "@cf/qwen/qwen2.5-coder-32b-instruct",
    "logic": "@cf/meta/llama-3.3-70b-instruct-fp8-fast",
    "reasoning": "@cf/deepseek-ai/deepseek-r1-distill-qwen-32b",
    "fast": "@cf/meta/llama-3.1-8b-instruct-fast",
    "ui": "@cf/google/gemma-3-12b-it",
    "nano_guard": "@cf/meta/llama-3.2-3b-instruct",
    "auditor": "@cf/mistral/mistral-7b-instruct-v0.2",
    "regex_ops": "@cf/qwen/qwen2.5-7b-instruct-fast",
}

CF_UTILITY_MODELS = {
    "embedder": "@cf/baai/bge-m3",
    "classifier": "@cf/huggingface/distilbert-sst-2-int8",
}

def _load_env_val(key: str, default: str = "") -> str:
    val = os.environ.get(key, "")
    if val:
        return val
    if os.path.exists(".env"):
        for line in open(".env", encoding="utf-8", errors="ignore"):
            line = line.strip()
            if line.startswith(key + "="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return default

async def ask_cloudflare_role(role: str, prompt: str, system_msg: str = "") -> str:
    acc_id = _load_env_val("CF_ACCOUNT_ID", "9a5019394e4bd182f94ee7c96acdbed9")
    token = _load_env_val("CF_API_TOKEN", "")
    if not acc_id or not token:
        return ""
    primary = CF_MODELS.get(role, CF_MODELS["coder"])
    fallback_order = [primary] + [m for m in CF_MODELS.values() if m != primary]
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    sys_txt = system_msg or "Bạn là chuyên gia AI vận hành ngầm cho PK Cloud. Trả lời ngắn gọn, chính xác."

    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=25)) as s:
        for model in fallback_order:
            url = f"https://cloudflare.com{acc_id}/ai/run/{model}"
            payload = {
                "messages": [
                    {"role": "system", "content": sys_txt},
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": 2048
            }
            try:
                async with s.post(url, headers=headers, json=payload) as r:
                    if r.status == 200:
                        data = await r.json()
                        ans = (data.get("result") or {}).get("response", "").strip()
                        if ans:
                            return ans
            except Exception:
                continue
    return ""

async def ask_qwen_coder(prompt: str, model: str = "") -> str:
    return await ask_cloudflare_role(
        "coder",
        prompt,
        "Bạn là chuyên gia Python cấp cao cho PK Cloud. Chỉ trả về code Python hợp lệ, không giải thích dài dòng."
    )

async def get_text_embedding(text: str) -> list:
    acc_id = _load_env_val("CF_ACCOUNT_ID", "9a5019394e4bd182f94ee7c96acdbed9")
    token = _load_env_val("CF_API_TOKEN", "")
    if not acc_id or not token:
        return []
    url = f"https://cloudflare.com{acc_id}/ai/run/{CF_UTILITY_MODELS['embedder']}"
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=15)) as s:
            async with s.post(url, headers=headers, json={"text": [text[:1000]]}) as r:
                if r.status == 200:
                    data = await r.json()
                    vecs = (data.get("result") or {}).get("data", [])
                    return vecs[0] if vecs else []
    except Exception:
        pass
    return []

async def run_cf_council(topic: str) -> dict:
    tasks = {
        role: ask_cloudflare_role(role, f"Vai trò [{role.upper()}], đánh giá ngắn gọn (1 câu) trạng thái: {topic}")
        for role in CF_MODELS
    }
    results = await asyncio.gather(*tasks.values(), return_exceptions=True)
    return {k: (v if isinstance(v, str) else "") for k, v in zip(tasks.keys(), results)}
