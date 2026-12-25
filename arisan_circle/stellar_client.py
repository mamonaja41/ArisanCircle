"""Stellar testnet integration: friendbot funding + real payments.

Every contribution is a real Stellar payment to the circle's escrow
account carrying a memo hash that binds it to circle/round/member.
Every payout is a real payment from escrow to that round's recipient.
Anyone can verify the full history on a public explorer from the
escrow account id alone — no organizer notebook to trust.
"""
from __future__ import annotations

import urllib.request

from stellar_sdk import Keypair, Network, Server, TransactionBuilder
from stellar_sdk.exceptions import NotFoundError

HORIZON_TESTNET = "https://horizon-testnet.stellar.org"
FRIENDBOT = "https://friendbot.stellar.org"


class StellarTestnet:
    def __init__(self, horizon_url: str = HORIZON_TESTNET):
        from stellar_sdk.client.requests_client import RequestsClient
        self.server = Server(horizon_url,
                             client=RequestsClient(request_timeout=60, post_timeout=120))

    def create_funded_account(self) -> Keypair:
        kp = Keypair.random()
        self.fund(kp.public_key)
        return kp

    def fund(self, public_key: str) -> None:
        req = urllib.request.Request(
            f"{FRIENDBOT}/?addr={public_key}",
            headers={"User-Agent": "ArisanCircle/0.1 (hackathon demo)"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            resp.read()

    def balance_xlm(self, public_key: str) -> float:
        try:
            acct = self.server.accounts().account_id(public_key).call()
        except NotFoundError:
            return 0.0
        for bal in acct["balances"]:
            if bal["asset_type"] == "native":
                return float(bal["balance"])
        return 0.0

    def pay(self, source: Keypair, destination: str, amount_xlm: str,
            memo_hash: bytes | None = None) -> str:
        """Submit a payment; return the transaction hash."""
        account = self.server.load_account(source.public_key)
        builder = TransactionBuilder(
            source_account=account,
            network_passphrase=Network.TESTNET_NETWORK_PASSPHRASE,
            base_fee=100,
        ).append_payment_op(destination=destination, asset=_native(),
                            amount=amount_xlm)
        if memo_hash is not None:
            builder.add_hash_memo(memo_hash)
        tx = builder.set_timeout(300).build()
        tx.sign(source)
        resp = self.server.submit_transaction(tx)
        return resp["hash"]


def _native():
    from stellar_sdk import Asset
    return Asset.native()
