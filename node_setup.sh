#!/bin/bash
sudo modprobe zram 2>/dev/null
(sudo swapoff /swapfile 2>/dev/null; sudo rm -f /swapfile; sudo fallocate -l 6G /swapfile && sudo chmod 600 /swapfile && sudo mkswap /swapfile && sudo swapon /swapfile) 2>/dev/null
pip install -q fastapi uvicorn psutil
curl -sL https://github.com -o cloudflared && chmod +x cloudflared
docker pull redroid/redroid:13.0.0-latest
fuser -k 8080/tcp 2>/dev/null
nohup uvicorn redroid_agent:app --host 0.0.0.0 --port 8080 --log-level error > /dev/null 2>&1 &
nohup ./cloudflared tunnel --url http://localhost:8080 > cf_node.log 2>&1 &
sleep 5
echo "=== COPY LINK BEN DUOI DE DAN VAO /addnode TREN DISCORD ==="
grep -o 'https://[a-zA-Z0-9.-]*\.trycloudflare\.com' cf_node.log | head -n 1
