# Cyberebels daily tip

A queue of ready-made Instagram tips. Each morning (not Fridays) a Claude routine offers the next one to the account owner, and it goes up only on their yes.

- `topics.json`: the queue, in order. Each entry has its image (already in `cyberebels-social/`), caption and alt text. A tip counts as used once a post with exactly its caption is on @cyberebels.
- `render.py`: makes a new card from kicker, headline, highlight, points and cta. Needs only Pillow; fonts come from `threat-radar/fonts/`.

    python3 daily-tip/render.py data.json cyberebels-social/Tip-<id>.jpg
