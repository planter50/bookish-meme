# Cyberebels Threat Radar

Weekly Instagram post of actively exploited vulnerabilities.

    python threat-radar/render.py threat-radar/data/<date>.json cyberebels-social/ThreatRadar-<date>.jpg

Needs Python with `playwright` (Chromium) and `Pillow`. Fonts are bundled in `fonts/` (SIL Open Font License).
Each week's data lives in `data/<date>.json`; finished images go in `cyberebels-social/`.
