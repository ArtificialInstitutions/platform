# The shared table's server: setting it up

The public multiplayer wargame (spec `docs/specs/match-server.md`, decision 2026-12-12-match-server-rented) runs on one small rented server: a Hetzner Cloud CX23 in Germany, reached through a Cloudflare Tunnel at `https://tables.artificialinstitutions.org`. About 7.30 euros a month with VAT, billed by the hour.

Nobody logs in to the server. Everything is set up by `cloud-config.yaml`, pasted once when the server is created. After that the server takes new files from the site by itself (`update.py`, every 10 minutes, only when no table is open or running), so a merge to `main` reaches it with no step.

## The files

| File | What it does |
| --- | --- |
| `cloud-config.yaml` | Pasted into Hetzner's "Cloud config" field: installs Python with numpy, the tunnel, a firewall that lets nothing in, the service `tables` and the update check. |
| `tables.py` | Starts the match server in its public mode (quick and private tables, limits) on 127.0.0.1:8765. Records in `/var/lib/tables/records`. |
| `collect.py` | Run daily by `.github/workflows/tables-records.yml`: fetches finished matches, keeps those that replay, cleans the model server's address, and stores them on the `open-data` branch (`server-records/`). With `--home`, the same for matches played in a browser (`home-records/`). |
| `publish.py` | Run after `collect.py`: builds the dataset from both folders (`research/wargame/export.py`), adds `stats.json` (the counts on `/research/`) and one zip, and uploads it to the Hugging Face dataset named in `launch/open-data.json` (decision 2026-12-12-open-data-on-hugging-face). Needs the repository secret `HF_TOKEN`; without it nothing is sent. |
| `update.py` | Fetches `https://artificialinstitutions.org/tables/server.json` (made by `launch/site/build.mjs`) and restarts the server when it changed and nothing is running. |

## The owner's steps

Do them in this order. The tunnel's token is a secret: keep it in a password manager, never in the repository or a chat.

**A. The tunnel (Cloudflare)**

1. Open https://dash.cloudflare.com and pick the account **Artificial Institutions**.
2. In the left menu: **Networking** → **Tunnels** → **Create a tunnel**.
3. Name: `tables` → **Create Tunnel**.
4. On the install page, choose **Debian** and **64-bit**. Copy the long code that comes after `cloudflared service install` in the command shown. That code is the token. Do not run the command anywhere.
5. Leave this page open (or come back to it later: the tunnel waits).
6. In the tunnel, open the **Routes** tab → **Add route** → **Published application**.
7. Subdomain: `tables`. Domain: `artificialinstitutions.org`. Service URL: `http://localhost:8765`. → **Add route**.

**B. The server (Hetzner)**

1. Open https://console.hetzner.com and sign up (e-mail, payment method; Hetzner may ask for an ID check).
2. **Create project** (or **+ New project**): name it `Artificial Institutions` and open it.
3. In the left menu: **Servers** → **Add server**.
4. **Type**: Shared vCPU, **x86**, **CX23**.
5. **Location**: **Nuremberg** (any German or Finnish location works).
6. **Image**: **Ubuntu 24.04**.
7. **Networking**: keep **IPv4** and **IPv6** both ticked.
8. **SSH keys**: skip. (Hetzner e-mails a root password; it is never needed.)
9. **Cloud config**: open `engine/deploy/tables/cloud-config.yaml` on GitHub, press **Copy raw file**, paste it in the box. Near the end, replace `PASTE_YOUR_TUNNEL_TOKEN_HERE` with the token from step A4.
10. **Name**: `tables-1`.
11. **CREATE & BUY NOW**.
12. Once: open https://accounts.hetzner.com/account/dpa, tick the kinds of data (online identifiers; users of the website) and **I agree to the agreement** (the data processing agreement, needed for the privacy rules).

**B, the other way: a server made without the cloud config**

If the server already exists (Hetzner's new Console may not show the Cloud config box), set it up from a Mac's Terminal:

1. Hetzner Console → the server's page: copy its IPv4 address. The root password is in Hetzner's e-mail about the new server (or **Actions** → **Reset root password**).
2. On the Mac: open **Terminal** and type `ssh root@<the address>`, Enter. Answer `yes`, then type the password (nothing shows while typing), Enter.
3. Paste this, with the token from A4 in place of `TOKEN`, then Enter:
   `curl -fsSL https://artificialinstitutions.org/tables/setup.sh | bash -s -- TOKEN`
4. It ends with `Done.` Type `exit`.

**C. Check (5 minutes later)**

1. Cloudflare → **Networking** → **Tunnels**: `tables` shows **Healthy**.
2. Open https://tables.artificialinstitutions.org/health. It shows `{"running": 0, "open": 0}`.
3. Open https://artificialinstitutions.org/play/. Under the orders, the line **Shared table instead** now shows.

## The open record on Hugging Face (once)

1. Make a free account at https://huggingface.co/join and an organization for the project: https://huggingface.co/artificial-institutions (done 2026-12-12). The dataset is `artificial-institutions/escalation`, as in `launch/open-data.json`; the nightly run creates it.
2. On Hugging Face: your picture (top right) → **Settings** → **Access Tokens** → **Create new token** → **Write** tab → name it `github-open-data` → **Create token** → copy it.
3. On GitHub: the repository → **Settings** → **Secrets and variables** → **Actions** → **New repository secret** → Name `HF_TOKEN`, Secret: paste → **Add secret**.

The next nightly run (03:17 UTC) creates the dataset and uploads it, once there is at least one finished match. To run it at once: the repository → **Actions** → **Shared-table records into the open data** → **Run workflow**.

## Afterwards

- **Usage:** Hetzner Console → the project → **Servers** → `tables-1` (its page shows the processor and traffic graphs).
- **Stop paying:** Hetzner Console → `tables-1` → **Delete**. The records already in the open data stay there.
- **If something is wrong:** the server's own screen opens from its page in the Hetzner Console (the console button), with the root password from Hetzner's e-mail. The service's messages: `journalctl -u tables -n 100`.
- **The tunnel token leaked:** Cloudflare → **Networking** → **Tunnels** → `tables` → **Overview** tab → **Tunnel token** card → tick **Also disconnect existing replicas** → **Rotate token** → **Rotate token** again, copy the new token. Then create a new server with it (B above) and delete the old one.

## Data processing

Hetzner and Cloudflare carry the traffic for the project. Hetzner's data processing agreement is concluded once at https://accounts.hetzner.com/account/dpa: tick the data kinds (for this project: online identifiers, such as internet addresses and the AI's answers; data subjects: users of the website) and **I agree to the agreement**. Cloudflare's is part of its self-serve terms. See the privacy page, "Matches at a shared table".
