#!/bin/bash
pkill -f "uvicorn redroid_agent" 2>/dev/null
pkill -f "cloudflared tunnel" 2>/dev/null
sleep 1
sudo modprobe zram 2>/dev/null
(sudo swapoff /swapfile 2>/dev/null; sudo rm -f /swapfile; sudo fallocate -l 6G /swapfile && sudo chmod 600 /swapfile && sudo mkswap /swapfile && sudo swapon /swapfile) 2>/dev/null
pip install -q fastapi uvicorn psutil
[ ! -f cloudflared ] && curl -sL https://github.com -o cloudflared && chmod +x cloudflared
docker pull redroid/redroid:13.0.0-latest
nohup uvicorn redroid_agent:app --host 0.0.0.0 --port 8080 --log-level error > agent.log 2>&1 &
rm -f cf_node.log
nohup ./cloudflared tunnel --url http://localhost:8080 > cf_node.log 2>&1 &
for i in {1..15}; do
  sleep 1
  LINK=$(grep -o 'https://[a-zA-Z0-9.-]*\.trycloudflare\.com' cf_node.log | head -n 1)
  if [ -n "$LINK" ]; then break; fi
done
echo "=== HEALTH CHECK ==="
curl -s -H "x-secret: CloudPhone2026" http://localhost:8080/health && echo ""
echo "=== COPY LINK BEN DUOI DE DAN VAO /addnode TREN DISCORD ==="
echo "$LINK"
