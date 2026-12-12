# Where does the shared multiplayer table run?

Asked by: the main session ("Plan the cheap multiplayer match server" thread), 12 December 2026. Spec: `docs/specs/match-server.md`.

Eight players, each with their own AI, at one table on the site. The current match server (`engine/.../wargame/server.py`, Python) cannot run on Cloudflare, where the site lives. The owner wants it as cheap as possible, at most about 10 euros a month.

Options:

- **(a) A relay on Cloudflare, free.** Each player's browser runs the engine and asks its own AI, as `/play/` does now. A small Cloudflare program (Durable Objects, in the same "platform" Worker) only holds the seats, the clock and the answers, and passes them on. Cost: 0 euros on the free plan (about 300 matches a day); 5 dollars a month if the game ever outgrows it. Nothing to buy or look after; it deploys from GitHub like the site. Risk: every browser must compute the same day. A test comes first (step 0); if it fails, go to (b).
- **(b) A small rented server.** Hetzner CX23 (5.49 euros a month before VAT and IPv4, about 7 euros with them) runs the existing Python server behind Cloudflare. Less new code. But a fixed monthly bill, a server to keep updated and secure, and more setup steps for the owner.
- **(c) The owner's Mac, through a free Cloudflare Tunnel.** 0 euros, but tables exist only while the Mac is on. Good for private tests, not for the public.

Proposed: (a), with (b) as the fallback if step 0 fails.
