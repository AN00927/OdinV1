"""Weighted decision matrices for the Phase 1 trade studies, with a sensitivity check.

Run from the repo root:  python -I research/calcs/decision_matrix.py [name]
Prints markdown tables to paste into research/trade-studies/*.md.

Weights come from the team's own ranked design criteria (Capstone design-spec
outline: Safety > Customer needs > Performance > Product life > Durability &
maintenance > Size & weight > Aesthetics > Ergonomics > Materials > Target cost >
Operating environment > Additional > Environmental impact), with two changes we
state openly:
  * Cost: Ahaan asked for "as low-cost as possible" and the budget is fixed at
    $200-350 (D-002), so cost is weighted higher than its rank-10 position, and
    any option that breaks the budget is excluded outright.
  * Buildability & schedule risk: not in the team's list, but the expert's advice
    ("simplest working prototype first") and the ~6-month timeline make it a
    real criterion. It sits under "Additional criteria".
Scores: 1 (poor) to 5 (excellent), each with a one-line reason in the matrix.

Sensitivity: the winner is re-checked (a) with all weights equal, (b) with each
criterion's weight halved and doubled one at a time. If the winner never changes,
the decision is robust; if it does, the table says which criterion flips it.
"""

import sys

WEIGHTS = {
    "Safety": 5,
    "Customer needs": 5,
    "Performance": 4,
    "Product life": 3,
    "Durability & maintenance": 3,
    "Size & weight": 3,
    "Cost": 3,
    "Buildability & schedule risk": 4,
    "Ergonomics": 2,
    "Aesthetics": 1,
}

# Each matrix: criteria (subset of WEIGHTS, optionally with a per-matrix label),
# options, and scores[option][criterion] = (score, reason).
MATRICES = {}


def add(name, title, criteria, options, scores):
    MATRICES[name] = dict(title=title, criteria=criteria, options=options, scores=scores)


def totals(m, weights):
    out = {}
    for o in m["options"]:
        out[o] = sum(weights[c] * m["scores"][o][c][0] for c in m["criteria"])
    return out


def winner(m, weights):
    t = totals(m, weights)
    return max(t, key=t.get), t


def render(name):
    m = MATRICES[name]
    crit, opts = m["criteria"], m["options"]
    w = {c: WEIGHTS[c] for c in crit}
    best, t = winner(m, WEIGHTS)
    max_total = sum(5 * w[c] for c in crit)
    lines = [f"### {m['title']}", ""]
    lines.append("| Criterion (weight) | " + " | ".join(opts) + " |")
    lines.append("|---|" + "---|" * len(opts))
    for c in crit:
        cells = []
        for o in opts:
            s, why = m["scores"][o][c]
            cells.append(f"**{s}** {why}")
        lines.append(f"| {c} ({w[c]}) | " + " | ".join(cells) + " |")
    lines.append("| **Weighted total** (max " + str(max_total) + ") | "
                 + " | ".join(f"**{t[o]}**" + (" ✔" if o == best else "") for o in opts) + " |")
    lines.append("")
    # sensitivity
    eq = {c: 1 for c in WEIGHTS}
    best_eq, t_eq = winner(m, eq)
    flips = []
    for c in crit:
        for f in (0.5, 2.0):
            ww = dict(WEIGHTS)
            ww[c] = WEIGHTS[c] * f
            b, _ = winner(m, ww)
            if b != best:
                flips.append(f"{c} ×{f:g} → {b}")
    ranking = sorted(t, key=t.get, reverse=True)
    lines.append(f"Ranking: {' > '.join(f'{o} ({t[o]})' for o in ranking)}. "
                 f"Equal weights: winner = {best_eq}. "
                 + ("Halving or doubling any single weight never changes the winner."
                    if not flips else "Winner changes when: " + "; ".join(flips) + "."))
    return "\n".join(lines)


def load():
    # Filled in as each trade study is scored (see the trade-study files).
    from decision_matrix_data import register  # noqa: E402 (same folder)
    register(add)


if __name__ == "__main__":
    import os
    sys.stdout.reconfigure(encoding="utf-8")
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    load()
    names = sys.argv[1:] or list(MATRICES)
    for n in names:
        print(render(n))
        print()
