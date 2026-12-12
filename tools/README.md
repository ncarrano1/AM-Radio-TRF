# Layout helper scripts

Small scripts used while laying out the REV A board. Each edits `am_trf_radio.kicad_pcb` in the
current directory, so run them from `hardware/` with KiCad closed, then reopen the board and
refill zones.

| Script | What it does |
|---|---|
| `gndvia.py` | Removes top-side GND traces and gives every SMD GND pad its own short stub and via to the bottom ground pour, checking clearance to other copper. `python3 gndvia.py` previews; `--write` applies. Board size and mounting-hole positions are hard-coded near the top. |
| `silk.py` | Draws the silkscreen block frames and labels (Envelope detector, RF amplifier, Volume, Power, Audio amplifier, pin labels, title). Coordinates are specific to this board. |
