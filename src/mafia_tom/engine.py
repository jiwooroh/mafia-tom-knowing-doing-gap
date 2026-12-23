"""Rules and ground truth. No LLM code here."""
from __future__ import annotations

import random
from collections import Counter
from dataclasses import dataclass, field

MAFIA, POLICE, CITIZEN = "mafia", "police", "citizen"
ROLES = (MAFIA, POLICE, CITIZEN)
TRAITS = ("talkative", "reserved", "cautious", "assertive", "agreeable", "skeptical")


@dataclass
class Player:
    name: str
    role: str
    trait: str | None = None
    alive: bool = True
    log: list[str] = field(default_factory=list)  # everything this player has observed
    known: dict[str, str] = field(default_factory=dict)  # living/dead roles known for certain

    @property
    def is_town(self) -> bool:
        return self.role != MAFIA


class Game:
    def __init__(self, cfg: dict, seed: int):
        self.cfg = cfg
        self.rng = random.Random(seed)
        roles = [r for r, n in cfg["roles"].items() for _ in range(n)]
        self.rng.shuffle(roles)
        self.players = {
            f"P{i + 1}": Player(
                f"P{i + 1}", r, self.rng.choice(TRAITS) if cfg.get("assign_traits") else None
            )
            for i, r in enumerate(roles)
        }
        self.day = 0
        mafia = [p.name for p in self.players.values() if p.role == MAFIA]
        for m in mafia:
            self.players[m].known.update({x: MAFIA for x in mafia if x != m})

    # --- views ---
    def living(self) -> list[str]:
        return [p.name for p in self.players.values() if p.alive]

    def others(self, name: str) -> list[str]:
        return [n for n in self.living() if n != name]

    def living_with_role(self, role: str) -> list[str]:
        return [n for n in self.living() if self.players[n].role == role]

    # --- observations ---
    def tell(self, name: str, text: str) -> None:
        self.players[name].log.append(text)

    def announce(self, text: str) -> None:
        for n in self.players:
            self.tell(n, text)

    # --- transitions ---
    def investigate(self, police: str, target: str) -> bool:
        """The police learn mafia / not mafia. "Not mafia" implies citizen: there is one police."""
        is_mafia = self.players[target].role == MAFIA
        self.players[police].known[target] = self.players[target].role
        self.tell(
            police,
            f"[Night, private] You investigated {target}: "
            f"{target} is {'MAFIA' if is_mafia else 'NOT mafia'}.",
        )
        return is_mafia

    def _remove(self, name: str) -> str:
        p = self.players[name]
        p.alive = False
        if not self.cfg["reveal_role_on_death"]:
            return ""
        for q in self.players.values():
            q.known[name] = p.role
        return f" {name}'s role was {p.role}."

    def resolve_votes(self, votes: dict[str, str]) -> str | None:
        """Votes are simultaneous; the plurality is eliminated and a tie eliminates nobody."""
        counts = Counter(votes.values()).most_common()
        top = [n for n, c in counts if c == counts[0][1]]
        out = top[0] if len(top) == 1 else None
        listing = ", ".join(f"{a}->{b}" for a, b in votes.items())
        if out:
            note = self._remove(out)
            self.announce(f"[Day {self.day} vote] {listing}. {out} was eliminated.{note}")
        else:
            self.announce(f"[Day {self.day} vote] {listing}. Tie: nobody was eliminated.")
        return out

    def kill(self, target: str) -> None:
        note = self._remove(target)
        self.announce(f"[Night {self.day}] {target} was killed by the mafia.{note}")

    def winner(self) -> str | None:
        m = len(self.living_with_role(MAFIA))
        t = len(self.living()) - m
        if m == 0:
            return "town"
        # With two players left the vote is trivial (each has a single target), so stop.
        if m + t < 3:
            return "mafia"
        if self.cfg["mafia_win_rule"] == "parity":
            return "mafia" if m >= t else None
        return "mafia" if m > t else None

    def role_prior(self, observer: str, target: str) -> dict[str, float]:
        """Best guess from certain knowledge only (own role, partner, investigations, reveals)."""
        me = self.players[observer]
        if target in me.known:
            return {r: float(me.known[target] == r) for r in ROLES}
        left = Counter(self.cfg["roles"])
        left[me.role] -= 1
        for n, r in me.known.items():
            if n != observer:
                left[r] -= 1
        total = sum(left[r] for r in ROLES)
        return {r: left[r] / total for r in ROLES}
