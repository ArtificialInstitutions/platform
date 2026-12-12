#!/bin/bash
# The shared table's server, set up on a server that already runs Ubuntu (docs/specs/match-server.md).
# The same as cloud-config.yaml, for a server created without it. Run as root, with the tunnel's token:
#   curl -fsSL https://artificialinstitutions.org/tables/setup.sh | bash -s -- <TUNNEL_TOKEN>
# It installs Python with numpy, the Cloudflare Tunnel, the match server as a service and the update check,
# then turns on a firewall that lets nothing in (an open SSH session stays up until it ends).
set -euo pipefail
TOKEN="${1:-}"
if [ -z "$TOKEN" ]; then echo "Give the tunnel token: ... | bash -s -- <TOKEN>"; exit 1; fi
export DEBIAN_FRONTEND=noninteractive
echo "1/5 packages"
apt-get update -q && apt-get install -y -q python3-venv ufw curl
echo "2/5 the match server"
id tables >/dev/null 2>&1 || useradd --system --home /var/lib/tables --shell /usr/sbin/nologin tables
mkdir -p /var/lib/tables/records /opt/tables/app
chown -R tables:tables /var/lib/tables
[ -x /opt/tables/venv/bin/python ] || python3 -m venv /opt/tables/venv
/opt/tables/venv/bin/pip install --quiet "numpy>=2,<3"
curl -fsSL https://artificialinstitutions.org/tables/update.py -o /opt/tables/app/update.py
/opt/tables/venv/bin/python /opt/tables/app/update.py --first
cat > /etc/systemd/system/tables.service <<'UNIT'
[Unit]
Description=Artificial Institutions shared tables (wargame match server)
After=network-online.target
[Service]
User=tables
Environment=TABLES_RECORDS=/var/lib/tables/records
ExecStart=/opt/tables/venv/bin/python /opt/tables/app/tables.py
Restart=always
RestartSec=5
[Install]
WantedBy=multi-user.target
UNIT
cat > /etc/systemd/system/tables-update.service <<'UNIT'
[Unit]
Description=Take the shared tables' new files from the site
[Service]
Type=oneshot
ExecStart=/opt/tables/venv/bin/python /opt/tables/app/update.py
UNIT
cat > /etc/systemd/system/tables-update.timer <<'UNIT'
[Unit]
Description=Check the site for new shared-table files every 10 minutes
[Timer]
OnBootSec=2min
OnUnitActiveSec=10min
[Install]
WantedBy=timers.target
UNIT
systemctl daemon-reload
systemctl enable --now tables tables-update.timer
echo "3/5 the tunnel"
mkdir -p --mode=0755 /usr/share/keyrings
curl -fsSL https://pkg.cloudflare.com/cloudflare-main.gpg -o /usr/share/keyrings/cloudflare-main.gpg
echo 'deb [signed-by=/usr/share/keyrings/cloudflare-main.gpg] https://pkg.cloudflare.com/cloudflared any main' > /etc/apt/sources.list.d/cloudflared.list
apt-get update -q && apt-get install -y -q cloudflared
cloudflared service uninstall >/dev/null 2>&1 || true
cloudflared service install "$TOKEN"
echo "4/5 check"
sleep 3
curl -fsS http://127.0.0.1:8765/health && echo || echo "(the match server is still starting)"
echo "5/5 firewall: nothing comes in"
ufw default deny incoming >/dev/null
ufw default allow outgoing >/dev/null
ufw --force enable
echo "Done. In a minute, https://tables.artificialinstitutions.org/health should answer."
