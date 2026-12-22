# Design System — ARRAKIS: The Engineer's Dossier (v5)

## Core Concept: One Day on Arrakis
Scrolling down the README progresses continuously through an entire day on Arrakis using shared edge colours and coherent atmospheric lighting defined in `data/design-tokens.json`:

| Sector | Time | Title | Mood |
|---|---|---|---|
| 00 | 06:00 | Awakening | Desert sunrise — pale sand, warm cream, rising sun, imperial ziggurat |
| 01 | 08:30 | Personal Dossier | Morning imperial settlement — verified identity & focus |
| 02 | 11:30 | Visight | Sunlit industrial installation — flagship studio & rotating radar |
| 03 | 15:00 | Imperial Archives | Warm afternoon burnt-copper desert — real project artwork in 3 tiers |
| 04 | 17:00 | Expedition Log | Approaching sunset crimson-rust — verified 2023–2026 timeline |
| 05 | 18:30 | Mentat Chamber | Twilight plum-brown — orbital constellation & 5-column stack matrix |
| 06 | 20:00 | Experimental Vault | Blue-hour chamber — procedural terrain, agent telemetry & seismic scan |
| 07 | 23:00 | Transmission | Deep desert night — crescent moon, starfield, calm pulsing beacon |

## Palette
- Obsidian `#0B0A08` · Deep Desert `#211A13` · Spice Copper `#B96B36` · Burnished Gold `#C6A46C`
- Arrakis Sand `#DBC5A1` · Parchment `#EEE5D3` · Oxidized Metal `#514B41`
- **Fremen Blue `#64B7D5`** — reserved strictly for **Visight**, live systems, and active signals.

## Data-Driven Regeneration
```sh
python scripts/generate_arrakis_dossier.py
python scripts/validate_portfolio.py --links
```
All copy, URLs, statuses, and design tokens live in `data/design-tokens.json`, `data/profile.json`, and `data/projects.json`.
