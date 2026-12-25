# IS6 — 岁的界园志异 / Sui's Garden of Grotesqueries Database

Complete PRTS Wiki-sourced dataset for Arknights Integrated Strategies #6.

## Quick links
- **Report & caveats**: [`REPORT.md`](REPORT.md)
- **Overview / mechanics**: [`docs/01_overview_mechanics.md`](docs/01_overview_mechanics.md)
- **Endings (routes + story)**: [`docs/02_endings.md`](docs/02_endings.md)
- **All events (options/outcomes)**: [`docs/03_events.md`](docs/03_events.md)
- **All collectibles**: [`docs/04_collectibles.md`](docs/04_collectibles.md)
- **All stages**: [`docs/05_stages.md`](docs/05_stages.md)
- **Theme systems (coins, presences, squads, regions, deep exploration, visitors, knowledge)**: [`docs/06_systems.md`](docs/06_systems.md)
- **Quick reference**: [`docs/07_quick_reference.md`](docs/07_quick_reference.md)
- **Sources**: [`docs/08_sources.md`](docs/08_sources.md)

## Data
- `data/json/`: `meta.json`, `events.json`, `collectibles.json`, `coins.json`, `stages.json`, `endings.json`, `presences.json`, `regions.json`, `squads.json`, `deep_exploration.json`, `visitors.json`, `nodes.json`, `knowledge.json`, `merchants.json`, `quickcheck.json`, `enemies.json`, `systems.json`
- `data/csv/`: matching CSVs (UTF-8 BOM) for events/options/scenes, collectibles, coins/qualities, stages/enemies/devices, endings/steps/story parts, presences, squads, regions, deep exploration, visitors, nodes, quickcheck
- `raw/`: archived PRTS wikitext (28 key pages/templates + 97 stage pages)
- `assets/images/`: 514 downloaded images + `manifest.json` (294 collectible icons, 106 coin icons, 97 stage maps, 5 ending CGs, 12 presence icons)
- `scripts/`: reproducible fetch/parse/build scripts

## Snapshot counts
- 63 events (62 main + 1 代理人) · 518 scenes · 801 options
- 294 collectibles · 106 通宝 · 10 品相 · 3 币制
- 97 stages · 1,527 enemy rows · 399 unique enemies · 123 device entries
- 5 endings (20 story parts) · 12 岁时 · 19 squads · 10 regions · 10 深入探索 entries · 8 游览者
- 514/514 images downloaded

Source: PRTS Wiki 中文, snapshot 2026-12-26. Work was performed only inside `/tmp/opencode/is6-scrape/`.
