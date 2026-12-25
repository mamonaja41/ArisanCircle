# ArisanCircle — Community Rotating Savings on Stellar

**Arisan** (a rotating savings and credit association, ROSCA) is how
millions of people in Indonesia — and hundreds of millions worldwide
under names like *tontine*, *susu*, *chit fund*, and *hui* — save
together: every member contributes a fixed amount each round, and one
member receives the whole pot, rotating until everyone has received it
once.

The weak point has always been trust. One organizer holds the cash and
keeps a paper notebook. Records get disputed, payments go missing, and
sometimes the organizer disappears with the pot.

**ArisanCircle makes the Stellar ledger the notebook.** Every
contribution is a real Stellar payment into the circle's escrow
account, carrying a memo hash that binds it to circle + round + member.
Every payout is a real payment from escrow to that round's recipient.
Anyone — member, family, auditor — can verify the complete history
from the escrow account ID alone on a public explorer. No organizer
record to trust, no spreadsheet to argue about.

## Who it is for

- Arisan groups (family, neighborhood, workplace, diaspora communities)
  who want a shared, tamper-evident record of who paid and who received.
- Community savings groups in markets where Stellar anchors and
  stablecoins already provide cash-in/cash-out.

## How it works

1. A circle is created with a member list and a fixed contribution.
2. Each round, every member pays the contribution to the escrow account
   with `memo = sha256("arisan:<circle>:<round>:<member>")`.
3. The payout for a round is blocked until **all** members contributed;
   double contributions and double payouts are rejected by the core logic.
4. Escrow pays the full pot to that round's recipient, in rotation, so
   everyone receives the pot exactly once per cycle.

## Verified on Stellar testnet

A full 3-member cycle was executed on Stellar testnet (Friendbot-funded,
no real funds): 9 contributions + 3 payouts = **12 real transactions**.
Escrow account: `GCW6ZLE2W336QNH7F2NP4JA2SCFM5S5DDWXYC65YWOISVQWQICYYQ6YA`

| Round | Transaction | Hash |
|---|---|---|
| 1 | Ani contributed 5 XLM | `cfa729bcab53280ee52014972d674f5957adb6ac8013b49eafb3d7a9084cd4c9` |
| 1 | Budi contributed 5 XLM | `a491db95da40e2757582fc2e532fdc3d7879e14af7cbc7d8962b5cd8f339b146` |
| 1 | Citra contributed 5 XLM | `24162f7844eb2a6a874fd6af00a618d059ab4688ce21018631af90b41137d7fe` |
| 1 | Pot 15 XLM → Ani | `3775031002324cdeae67f7b42fa38a81878cfe9c97e7732f459c53e6da9085a1` |
| 2 | Ani contributed 5 XLM | `1d21fe71c5ea730722785b64e728a8070cd07c3a0bdef50453e6c8a81ca51ce9` |
| 2 | Budi contributed 5 XLM | `2093181cb4d43246c2f5c35a084f884b6ea3085af7a7c211af8d7c26b475902c` |
| 2 | Citra contributed 5 XLM | `fcf6f8b566f51ca3914609052f76d27b4b840a9ec977f1690adb6eb126677256` |
| 2 | Pot 15 XLM → Budi | `7addbe43451ec815122d9703285e93cf6720cfdc9568d6325423520ee8bd6e32` |
| 3 | Ani contributed 5 XLM | `bb68ea105b7bd4fcbe1e203cb55bd3210cc1953e47ccfc631bbae0e7789d77fa` |
| 3 | Budi contributed 5 XLM | `59c3d029e67f53ddbf2eaa62fee177b0c3b32a2ef98f0e387340f2e8fbf28943` |
| 3 | Citra contributed 5 XLM | `cf7606bbd965f8a3826cc5ed117b792037956ab6e8a19ff7885c2570d9af5352` |
| 3 | Pot 15 XLM → Citra | `ac4310a5894a9db2e9affa697b2b1d8c371e1372350b80de943e919afe714b54` |

Verify any hash at https://stellar.expert/explorer/testnet or via
Horizon: `https://horizon-testnet.stellar.org/transactions/<hash>`.
Full machine-readable record: [`testnet_run.json`](testnet_run.json).

## Visual demo

Open [`docs/index.html`](docs/index.html) in any browser (or serve the repo with GitHub Pages) and press **Replay the verified cycle** — it steps through all 12 real testnet transactions with explorer links, no install needed.

## How to run

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m pytest tests/ -q     # 6 tests, core logic
.venv/bin/python demo_testnet.py         # full cycle on testnet, ~2 min
```

No environment variables or secrets required. The demo creates fresh
testnet accounts, funds them with Friendbot, runs all rounds, prints
every transaction hash, and writes `testnet_run.json`.

## Project layout

```
arisan_circle/core.py            Circle logic: rotation, pot, guards, memo binding
arisan_circle/stellar_client.py  Horizon testnet payments + Friendbot funding
demo_testnet.py                  End-to-end testnet demo (one command)
tests/test_core.py               6 unit tests
testnet_run.json                 Record of the verified testnet run
docs/index.html                  Visual demo replaying the 12 verified transactions
```

## Honest status / roadmap

Working now: complete circle lifecycle on testnet with real payments
and audit-by-explorer. Not yet: Soroban escrow contract enforcing
payout rules on-chain (today escrow is a regular account and rules are
enforced by the app logic), member wallet UI (Freighter), stablecoin
(USDC) contributions via anchors, late-payment reminders. The next
step is the Soroban contract so no single organizer key can move the
pot outside the rotation rules.

## License

MIT
