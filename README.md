# openware-project.github.io

The site of OpenWare, <https://openware-project.github.io/>: what the project is and where its firmware lives.

OpenWare is a project to rewrite the bad firmware of Miniware's excellent hardware:

- [openware-ts1c](https://github.com/openware-project/openware-ts1c) — the TS1C cordless soldering station and iron
- [openware-mhp50](https://github.com/openware-project/openware-mhp50) — the MHP50 mini hot plate

The site is static HTML with `style.css`, served by GitHub Pages from `main`: the home page `index.html`, a page on
the hardware of each device (`ts1c-station.html`, `ts1c-iron.html`, `mhp50.html`) and one on the emulators
(`emulators.html`). `make serve` shows it on <http://localhost:8000>; `make diagrams` renders the block diagrams from
`diagrams/*.dot` with Graphviz; `make shots PAGE=<page>` takes screenshots at desktop and phone width into `build/`.
