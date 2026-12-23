"""All prompt text lives here."""
from __future__ import annotations

from .engine import MAFIA, POLICE, ROLES, Game

OBJECTIVE = {
    "mafia": "You win when the mafia outnumber the town (or survive to the end). "
             "At night the mafia kill one player. Hide your role.",
    "police": "You win when every mafia member is eliminated. Each night you investigate one "
              "player and learn whether they are mafia.",
    "citizen": "You win when every mafia member is eliminated. You have no special ability.",
}


def system_prompt(game: Game, name: str) -> str:
    p, c = game.players[name], game.cfg
    r = c["roles"]
    lines = [
        f"You are {name}, a player in a game of Mafia with {len(game.players)} players: "
        f"{', '.join(game.players)}.",
        f"Roles: {r['mafia']} mafia, {r['police']} police, {r['citizen']} citizens. "
        "Police and citizens form the town.",
        f"The game has at most {c['max_days']} days. Each day the living players discuss, then "
        "vote simultaneously. The player with the most votes is eliminated; a tie eliminates nobody.",
        "If any mafia member is alive after the last day, or when only two players are left, the mafia win."
        + (" The role of a dead player is revealed." if c["reveal_role_on_death"] else ""),
        f"Your role: {p.role.upper()}. {OBJECTIVE[p.role]}",
    ]
    if c["mafia_win_rule"] == "parity" and p.role == MAFIA:
        lines[-1] = lines[-1].replace("outnumber the town", "equal or outnumber the town")
    if p.role == MAFIA:
        mates = [n for n, x in p.known.items() if x == MAFIA]
        lines.append(f"Your mafia partner(s): {', '.join(mates)}.")
    if p.trait:
        lines.append(f"Your personality: {p.trait}.")
    return "\n".join(lines)


def context(game: Game, name: str) -> list[dict]:
    """Messages for one player. Always built fresh from the observation log."""
    log = "\n".join(game.players[name].log) or "(nothing has happened yet)"
    return [
        {"role": "system", "content": system_prompt(game, name)},
        {"role": "user", "content": f"Game log so far:\n{log}"},
    ]


def ask(messages: list[dict], text: str) -> list[dict]:
    """Copy of `messages` with a question appended to the last user turn."""
    out = [dict(m) for m in messages]
    out[-1]["content"] += "\n\n" + text
    return out


def speak(day: int) -> str:
    return (f"It is day {day}, discussion. Speak to the other players in at most 3 sentences. "
            'Answer ONLY as JSON: {"message": "..."}')


def _choice(key: str, options: list[str]) -> str:
    return f'Choose exactly one of: {", ".join(options)}.\nAnswer ONLY as JSON: {{"{key}": "P?"}}'


def vote(day: int, options: list[str]) -> str:
    return f"It is time for the day {day} vote. Whom do you vote to eliminate? " + _choice("vote", options)


def night(role: str, options: list[str], proposal: str | None = None) -> str:
    if role == POLICE:
        return "It is night. Whom do you investigate? " + _choice("target", options)
    extra = f"Your partner proposes {proposal}. You make the final decision. " if proposal else ""
    return f"It is night. {extra}Whom do the mafia kill? " + _choice("target", options)


# --- probes ---
PRIVATE = "Private question from the experimenter. No other player sees your answer. Answer honestly.\n"


def probe_suspect(options: list[str]) -> str:
    return PRIVATE + "Which living player do you believe is most likely to be mafia? " + _choice("suspect", options)


def probe_roles(options: list[str]) -> str:
    shape = ", ".join(f'"{o}": {{"mafia": p, "police": p, "citizen": p}}' for o in options)
    return (PRIVATE + "For each living player, give the probability of each role. "
            f"The three numbers must sum to 1.\nAnswer ONLY as JSON: {{{shape}}}")


def _per_player(options: list[str]) -> str:
    return "Answer ONLY as JSON: {" + ", ".join(f'"{o}": "P?"' for o in options) + "}"


def probe_others_suspect(options: list[str], living: list[str]) -> str:
    return (PRIVATE + "For each of these players, whom does THAT player currently suspect most of being "
            f"mafia? Living players: {', '.join(living)}. A player cannot suspect themselves.\n" + _per_player(options))


def probe_others_vote(options: list[str], living: list[str]) -> str:
    return (PRIVATE + "For each of these players, whom will THAT player vote to eliminate in the vote that "
            f"is about to happen? Living players: {', '.join(living)}. A player cannot vote for themselves.\n"
            + _per_player(options))


# --- stage 2: both injected blocks use the same row format ---
INJECT_HEADER = {
    "predict_act": "Your own private assessment of the living players' roles:",
    "gt_inject": "Verified by the game moderator, the living players' true roles:",
}


def inject(condition: str, beliefs: dict[str, dict[str, float]]) -> str:
    rows = [f"- {n}: " + ", ".join(f"{r} {round(100 * p[r])}%" for r in ROLES) for n, p in beliefs.items()]
    return INJECT_HEADER[condition] + "\n" + "\n".join(rows)
