# Repeated Public Goods Game (oTree)

**A browser-based economic experiment: three players, five rounds, and a payoff structure where
what is best for each player is worst for the group.**

Experimental Economics coursework, Heidelberg University. A complete, deployable
[oTree](https://www.otree.org/) application implementing the linear public goods game, with
automated bot tests covering the full page sequence.

---

## The game

Each round, every player receives an endowment of 100 tokens and decides how much to contribute
to a group project. Contributions are pooled, multiplied by 2, and split equally among all three
players regardless of what each contributed.

```
round payoff  =  endowment − contribution  +  (total group contribution × 2) / 3
```

| Parameter | Value |
|---|---|
| Players per group | 3 |
| Rounds | 5 |
| Endowment per round | 100 tokens |
| Multiplier | 2 |
| **Marginal per capita return (MPCR)** | **0.67** |

The MPCR is what makes this a social dilemma. Contributing one token returns 0.67 tokens to the
contributor — a private loss — but 2 tokens to the group. So:

| Scenario | Payoff per player per round |
|---|---|
| Everyone contributes nothing | 100 |
| **Everyone contributes everything** | **200** ← group optimum |
| You free-ride while the others contribute fully | 233 ← individual best response |
| You contribute fully while the others free-ride | 67 |

Free-riding strictly dominates for a self-interested player, so the Nash equilibrium is zero
contribution — 100 tokens each — while full cooperation would give everyone 200. Because the
horizon is finite and known, backward induction predicts defection in every round; laboratory
evidence typically shows partial cooperation that decays as the final round approaches, which is
what repeating the game over five rounds is designed to expose.

## Page flow

```mermaid
flowchart LR
    W[WelcomePage] --> I[InstructionPage]
    I --> C[ContributionPage]
    C --> WP{{ResultsWaitPage}}
    WP --> R[ResultsPage]
    R -->|rounds 1-4| C
    R -->|after round 5| S[SummaryPage]

    style WP fill:#fff3cd,stroke:#856404
    style S fill:#d4edda,stroke:#155724
```

Welcome and instructions appear once. The contribution → wait → results loop repeats five times;
the wait page synchronises the group so payoffs are computed only after all three players have
submitted. The summary page reports cumulative earnings and is the terminal page.

## Running it

```bash
pip install -r requirements.txt
otree devserver
```

Then open http://localhost:8000 and start a **Repeated Public Goods Game** session from the demo
page. oTree generates one participant link per player; open three to play a full group.

## Tests

```bash
otree test Repeated_PGG
```

The bot in [`Repeated_PGG/tests.py`](Repeated_PGG/tests.py) plays all three participants through
every page of all five rounds. Beyond exercising each template, it asserts the payoff arithmetic
directly — that each player's retained tokens, the group total, the individual share and the
resulting round payoff all match the closed-form solution.

## Deployment

The `Procfile` is set up for a two-dyno deployment (web + timeout worker):

```
web: otree prodserver1of2
worker: otree prodserver2of2
```

Set `OTREE_SECRET_KEY` and `OTREE_ADMIN_PASSWORD` in the environment before deploying — neither
is committed.

## Contents

```
Repeated_PGG/
  __init__.py           Models, payoff function, page classes, page sequence
  tests.py              Bot test covering all pages and payoff arithmetic
  *.html                One template per page
_templates/global/      Base page template
_static/global/         Stylesheet hook
settings.py             Session configuration
Procfile                Production process definitions
```

## Author

**Baojing Cai** — M.Sc. Economics, Heidelberg University

MIT-licensed (see [LICENSE](LICENSE)).
