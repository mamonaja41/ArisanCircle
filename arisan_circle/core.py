"""ArisanCircle core: rotating savings (ROSCA / arisan) logic.

An arisan is a community savings circle used by millions of people in
Indonesia and similar ROSCAs worldwide (tontine, susu, chit fund, hui):
every member contributes a fixed amount each round, and one member
receives the whole pot, rotating until everyone has received it once.

The organizer traditionally holds the cash and keeps a paper notebook,
which is where trust breaks: late payments, disputed records, organizer
disappearing with the pot. ArisanCircle puts every contribution and
payout on Stellar, so the ledger itself is the notebook anyone can audit.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field


@dataclass
class Member:
    name: str
    account_id: str  # Stellar G... public key


@dataclass
class Contribution:
    round_no: int
    member: str
    amount_stroops: int
    tx_hash: str | None = None


@dataclass
class Payout:
    round_no: int
    member: str
    amount_stroops: int
    tx_hash: str | None = None


@dataclass
class Circle:
    name: str
    members: list[Member]
    contribution_stroops: int  # per member per round, in stroops (1 XLM = 10^7)
    contributions: list[Contribution] = field(default_factory=list)
    payouts: list[Payout] = field(default_factory=list)

    def __post_init__(self) -> None:
        if len(self.members) < 2:
            raise ValueError("a circle needs at least 2 members")
        names = [m.name for m in self.members]
        if len(set(names)) != len(names):
            raise ValueError("member names must be unique")
        if self.contribution_stroops <= 0:
            raise ValueError("contribution must be positive")

    @property
    def pot_stroops(self) -> int:
        return self.contribution_stroops * len(self.members)

    @property
    def total_rounds(self) -> int:
        return len(self.members)

    def recipient_for_round(self, round_no: int) -> Member:
        if not 1 <= round_no <= self.total_rounds:
            raise ValueError(f"round must be 1..{self.total_rounds}")
        return self.members[round_no - 1]

    def record_contribution(self, round_no: int, member_name: str,
                            tx_hash: str | None = None) -> Contribution:
        self.recipient_for_round(round_no)  # validates round
        if member_name not in {m.name for m in self.members}:
            raise ValueError(f"unknown member {member_name!r}")
        if any(c.round_no == round_no and c.member == member_name
               for c in self.contributions):
            raise ValueError(f"{member_name} already contributed in round {round_no}")
        c = Contribution(round_no, member_name, self.contribution_stroops, tx_hash)
        self.contributions.append(c)
        return c

    def round_complete(self, round_no: int) -> bool:
        paid = {c.member for c in self.contributions if c.round_no == round_no}
        return paid == {m.name for m in self.members}

    def missing_contributors(self, round_no: int) -> list[str]:
        paid = {c.member for c in self.contributions if c.round_no == round_no}
        return [m.name for m in self.members if m.name not in paid]

    def record_payout(self, round_no: int, tx_hash: str | None = None) -> Payout:
        if not self.round_complete(round_no):
            missing = ", ".join(self.missing_contributors(round_no))
            raise ValueError(f"round {round_no} incomplete; missing: {missing}")
        if any(p.round_no == round_no for p in self.payouts):
            raise ValueError(f"round {round_no} already paid out")
        recipient = self.recipient_for_round(round_no)
        p = Payout(round_no, recipient.name, self.pot_stroops, tx_hash)
        self.payouts.append(p)
        return p

    def is_finished(self) -> bool:
        return len(self.payouts) == self.total_rounds

    def memo_for(self, round_no: int, member_name: str) -> bytes:
        """32-byte memo hash binding a Stellar tx to circle/round/member."""
        raw = f"arisan:{self.name}:{round_no}:{member_name}".encode()
        return hashlib.sha256(raw).digest()

    def summary(self) -> dict:
        return {
            "circle": self.name,
            "members": [m.name for m in self.members],
            "contribution_xlm": self.contribution_stroops / 10_000_000,
            "pot_xlm": self.pot_stroops / 10_000_000,
            "rounds": self.total_rounds,
            "payouts_done": len(self.payouts),
            "finished": self.is_finished(),
        }
