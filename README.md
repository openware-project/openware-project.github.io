# openware-project.github.io

The site of OpenWare, <https://openware-project.github.io/>: what the project is and where its firmware lives.

OpenWare is a project to rewrite the bad firmware of Miniware's excellent hardware:

- [openware-ts1c](https://github.com/openware-project/openware-ts1c) — the TS1C cordless soldering station and iron
- [openware-mhp50](https://github.com/openware-project/openware-mhp50) — the MHP50 mini hot plate

The site is static HTML with `style.css`, served by GitHub Pages from `main`: the home page `index.html`, a page on
the hardware of each device (`ts1c-station.html`, `ts1c-iron.html`, `mhp50.html`), one on the emulators
(`emulators.html`), one on the text commands (`scpi.html`) and one on why this is not IronOS
(`why-not-ironos.html`). English is at the root; `ru/` and `zh/` hold the same
pages in Russian and simplified Chinese, and the switcher in each page's header leads between them. Every page
carries the tag of the Rybbit counter at rybbit.vvzvlad.xyz. `make serve` shows it on <http://localhost:8000>; `make diagrams` renders the block and boot diagrams
from `diagrams/*.py` with the kit of the illustration skill; `make shots PAGE=<page>` takes screenshots at desktop and phone width into `build/`.
