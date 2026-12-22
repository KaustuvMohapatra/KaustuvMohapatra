# Design guide: Arrakis Brutalist (v4)

A from-scratch Dune-inspired pixel-art profile built around Denis Villeneuve's *Dune* (2021/2024), Territory Studio's Butlerian analog instrumentation, and *Dune: Spice Wars* / *Dune: Awakening*. Zero parchment, zero wax seals, zero portrait, zero inherited Hogwarts layout.

## Palette (`tools/pixelart/art.py` → `P`)
| Role | Hex | Usage |
|---|---|---|
| Void | `#0A0908` | Deep obsidian background (blends naturally with GitHub dark mode) |
| Basalt | `#141210` | Primary matte concrete panels |
| Slate | `#1F1C18` | Elevated monoliths & mid structures |
| Edge | `#342E28` | Thin structural hairlines |
| Bone | `#B8AA96` / `#E8D8BE` | Crisp frames, sunlit crests, primary display typography |
| Sand | `#9E7246` / `#523922` / `#281C12` | Clean dune silhouettes & Shai-Hulud rim lighting |
| Melange Orange | `#E06C24` (`#F6A856` hot) | Primary accent: eclipse corona, active markers, thumper pulse |
| Fremen Blue | `#4BA8DA` (`#A6E0FF` hot) | Restrained accent exclusively for **Visight** & live indicators |

## Structure
- **Hero (`hero.gif`)**: Solar eclipse with Melange corona + suspended Heighliner + colossal Shai-Hulud breaching silhouette + drifting sand streaks + blinking coordinate cursor.
- **Navigation (`tab-*.gif`)**: 6 ultra-thin chamfered hairline tabs with tiny geometric glyphs and animated travelling underline bars (`VISIGHT`, `PORTFOLIO`, `PLAY`, `GITHUB`, `LINKEDIN`, `SIGNAL`).
- **Dossier (`dossier.png`)**: 3-column brutalist brief (`STUDIO`, `FOCUS`, `ARCHIVE`).
- **Visight Console (`visight-console.gif`)**: Animated concentric radar/optical telemetry panel highlighting `visight.vercel.app` and the studio roster.
- **Archives (`archive-*.gif` + `slate-*.png`)**: 2×2 animated brutalist filmbook dossiers (`EchoSim`, `Arena Survivor`, `RELOAD`, `Medieval Hauler`) + 3 index slates (`AI Game Asset Maker`, `MedLingo`, `AlexAI`).
- **Disciplines (`matrix.png`)**: Single cohesive 5-column dark technical matrix.
- **Transmission (`signal-horizon.gif`)**: Pulsing seismic thumper ring + crescent moon contact horizon.

## Build & validate
```sh
python tools/pixelart/build.py
python scripts/validate_portfolio.py --links
python -m unittest discover -s tests -p 'test_portfolio.py' -v
```
