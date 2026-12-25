"""End-to-end demo on Stellar TESTNET (no real funds).

Creates a 3-member arisan circle, funds every account with Friendbot,
then runs all 3 rounds for real: each member pays 5 testnet XLM into
the escrow account with a memo hash binding the payment to
circle/round/member, and escrow pays the 15 XLM pot to that round's
recipient. Prints every transaction hash so judges can verify on
https://stellar.expert/explorer/testnet

Usage:  python demo_testnet.py
"""
from __future__ import annotations

import json

from arisan_circle import Circle, Member
from arisan_circle.stellar_client import StellarTestnet

CONTRIBUTION_XLM = "5"
NAMES = ["Ani", "Budi", "Citra"]


def main() -> None:
    net = StellarTestnet()
    print("Creating + funding testnet accounts via Friendbot...")
    escrow = net.create_funded_account()
    keypairs = {name: net.create_funded_account() for name in NAMES}
    print(f"  escrow : {escrow.public_key}")
    for name, kp in keypairs.items():
        print(f"  {name:<6}: {kp.public_key}  ({net.balance_xlm(kp.public_key):.0f} XLM)")

    circle = Circle(
        name="ArisanKeluarga",
        members=[Member(n, keypairs[n].public_key) for n in NAMES],
        contribution_stroops=5 * 10_000_000,
    )
    record = {"network": "stellar-testnet", "escrow": escrow.public_key,
              "members": {n: keypairs[n].public_key for n in NAMES},
              "contribution_xlm": 5, "pot_xlm": 15, "transactions": []}

    for round_no in range(1, circle.total_rounds + 1):
        recipient = circle.recipient_for_round(round_no)
        print(f"\nRound {round_no}: pot goes to {recipient.name}")
        for member in circle.members:
            tx = net.pay(keypairs[member.name], escrow.public_key,
                         CONTRIBUTION_XLM,
                         memo_hash=circle.memo_for(round_no, member.name))
            circle.record_contribution(round_no, member.name, tx_hash=tx)
            record["transactions"].append(
                {"type": "contribution", "round": round_no,
                 "from": member.name, "amount_xlm": 5, "tx_hash": tx})
            print(f"  {member.name} contributed 5 XLM  tx={tx}")
        assert circle.round_complete(round_no)
        tx = net.pay(escrow, recipient.account_id, "15",
                     memo_hash=circle.memo_for(round_no, f"payout:{recipient.name}"))
        circle.record_payout(round_no, tx_hash=tx)
        record["transactions"].append(
            {"type": "payout", "round": round_no, "to": recipient.name,
             "amount_xlm": 15, "tx_hash": tx})
        print(f"  escrow paid pot 15 XLM -> {recipient.name}  tx={tx}")

    print("\nFinal balances:")
    for name, kp in keypairs.items():
        print(f"  {name:<6}: {net.balance_xlm(kp.public_key):.4f} XLM")
    print(f"  escrow: {net.balance_xlm(escrow.public_key):.4f} XLM")
    assert circle.is_finished()
    print("\nCircle finished: everyone contributed every round and "
          "received the pot exactly once.")
    with open("testnet_run.json", "w") as f:
        json.dump(record, f, indent=2)
    print("Wrote testnet_run.json with all transaction hashes.")


if __name__ == "__main__":
    main()
