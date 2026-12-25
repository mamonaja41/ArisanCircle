# DoraHacks submission draft — Stellar Hacks: Full Orbit

Deadline: 29 Dec 2026, 20:00 UTC (30 Dec 2026, 03:00 WIB).
Submit at: https://dorahacks.io/hackathon/stellar-hacks-full-orbit
(account + submit = Manz's own steps; do not submit without his approval)

## Project name
ArisanCircle — Community Rotating Savings on Stellar

## One-liner
Arisan (ROSCA) groups save together but trust one organizer's notebook;
ArisanCircle puts every contribution and payout on Stellar so the ledger
is the notebook anyone can audit.

## Description (paste-ready)
Arisan is a rotating savings circle used by millions in Indonesia and
hundreds of millions worldwide (tontine, susu, chit fund, hui): members
contribute a fixed amount each round and take turns receiving the pot.
Its weak point is trust — one organizer holds the cash and the records.

ArisanCircle runs the full circle on Stellar. Each contribution is a real
payment to the circle escrow account with a memo hash binding it to
circle + round + member. Payouts are blocked until every member has
contributed; double contributions and double payouts are rejected.
Anyone can verify the complete history from the escrow account ID on a
public explorer.

Verified on testnet: a full 3-member cycle, 9 contributions + 3 payouts
= 12 real transactions, escrow
GCW6ZLE2W336QNH7F2NP4JA2SCFM5S5DDWXYC65YWOISVQWQICYYQ6YA.
Example payout tx:
3775031002324cdeae67f7b42fa38a81878cfe9c97e7732f459c53e6da9085a1

Visual demo: docs/index.html in the repo (GitHub Pages-ready) replays all 12 verified transactions with explorer links.

Run it: pip install -r requirements.txt && python demo_testnet.py
(creates Friendbot-funded testnet accounts, runs all rounds, prints
every tx hash). Tests: python -m pytest tests/ -q (6 passing).

Honest status: escrow is a regular account with rules enforced in app
logic; next step is a Soroban contract enforcing rotation on-chain,
plus Freighter UI and USDC contributions via anchors.

## Fields checklist
- [ ] Public repo URL (GitHub/GitLab/Bitbucket) — needs Manz's account to publish
- [x] README with what/who/how-to-run
- [x] Runs on Stellar testnet + tx hashes (testnet_run.json)
- [x] Run instructions, one demo command, no secrets
- [x] Visual demo page docs/index.html (replays 12 verified tx)
- [ ] Demo video — OPTIONAL per rules, skip
- [ ] Winner KYC if placed: ID + selfie via Didit + W-8BEN within 14 days (Manz himself)
