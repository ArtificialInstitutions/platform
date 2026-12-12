# The shared multiplayer table runs on a small rented server

- Date: 2026-12-12
- Decided by: the owner, decision card in the "Plan the cheap multiplayer match server" thread

The public multiplayer wargame (eight players, each with their own AI) runs on one small rented server: a Hetzner Cloud CX23 in Germany, about 7.30 euros a month with VAT, reached through a free Cloudflare Tunnel at `tables.artificialinstitutions.org`. It runs the existing Python match server, which computes every day. Players' browsers ask their own AI and send only the raw answer. Spec: `docs/specs/match-server.md`.

Options not taken: a free relay on Cloudflare with every browser computing the match (0 euros, but new code and a test that all browsers compute the same day), and the owner's Mac through a tunnel (only while the Mac is on).

Why: the owner chose it over the free relay on the decision card. It keeps the server that already exists and is tested, inside the budget of about 10 euros a month.
