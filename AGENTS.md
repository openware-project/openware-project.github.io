# Agent Instructions — openware_site

Сайт организации OpenWare: https://openware-project.github.io/. Задача, проверенные факты и решения — `docs/SPEC.md`.

## Структура проекта

- `index.html`, `style.css` — главная: карточки прошивок, таблица «What works» (ответы, подробности — во всплывающих
  окнах `popover`), голосование, пожертвования; без сборки;
  `.nojekyll` — Pages отдаёт файлы как есть
- `ts1c-station.html`, `ts1c-iron.html`, `mhp50.html` — что внутри устройств и как прошивка ими управляет; факты — из
  выжимок по железу, которые прислали сессии прошивок (`ts1c-fw/…`, `mhp50-fw/…`), у каждого значок источника (`.src`:
  `m` замер, `c` стоковый код, `t` тред IronOS, `p` фото, `h` догадка)
- `emulators.html` — как устроены эмуляторы обеих прошивок
- `scpi.html` — текстовые команды обеих прошивок: соглашение, где диалекты TS1C и MHP50 расходятся, ошибки, все команды;
  факты — справочники сессий прошивок, сверенные с `docs/development.md` (TS1C) и `fw/app/scpi.h` (MHP50)
- `why-not-ironos.html` — почему отдельная прошивка, а не поддержка в IronOS; текст владельца (его ответ под статьёй CNX
  Software), ссылка — в шапке страниц и в навигации главной
- `ru/`, `zh/` — русская и китайская (упрощённая) копии всех семи страниц с теми же именами; общие файлы — через
  `../`, схемы — те же английские `img/*.svg` (владелец: «диаграммы можно было не переводить»). Переключатель EN · RU · 中文 (`nav.lang`) в шапке каждой страницы
  ведёт на ту же страницу на другом языке. Изменилась английская страница — та же правка в обеих копиях (правило
  агента, переводившего сайт, не слово владельца)
- Счётчик посетителей — Rybbit `rybbit.vvzvlad.xyz`, `site_id 7`: тег `<script … data-site-id="7">` перед `</head>`
  на каждой странице; новая страница — с тем же тегом
- `poll.js` — голосование «Which device next?»: задачи с меткой `next-device` в репозитории сайта и их 👍 из API GitHub;
  новый кандидат — новая задача с этой меткой (заголовок «<устройство> — <что это>») и строка `<li data-issue="N">`
  (N — номер задачи) в списке `#poll` в `index.html`, который виден без API; убрать кандидата — удалить его строку:
  закрытая задача со страницы сама не уходит
- `diagrams/*.py` → `img/*.svg` — блок-схемы и схемы загрузки, кит скилла illustration (`~/.claude/skills/illustration`, тема night);
  `make diagrams` пишет превью и отчёт линтера в `build/diagrams/`, а в `img/` — копию с текстом в контурах (шрифт
  внутри `<img>` не грузится); схема загрузки TS1C `ts1c-boot` стоит на обеих страницах TS1C
- `img/ts1c-station-0*.jpg`, `img/ts1c-iron-0*.jpg` — внутренние фото из заявок FCC (2ATIFTS1C-S, 2ATIFTS1C-P); у
  MHP50 заявки FCC нет, фото — ссылкой на IronOS #1872
- `img/logo.svg` — копия `docs/logo.svg` из `/Users/vvzvlad/Data/Projects/mhp50_fw`
- `img/ts1c-*.png`, `img/mhp50-*.png` — копии снимков экранов из `docs/screens/` в `ts1c_fw` и `mhp50_fw`
  (`ts1c-flow` ← `flow_hold.png`, `ts1c-dial` ← `dial_heat.png`, `mhp50-run` ← `program_run.png`, `mhp50-list` ←
  `list_home.png`); их рисует `make screens` в тех репозиториях, а сами репозитории правят другие сессии — здесь не трогать
- `tools/phone.html` — рамка 390 px для `make shots`: headless Chrome не открывает окно уже ~500 px
- `Makefile` — `make serve` (http://localhost:8000), `make diagrams`, `make shots PAGE=<страница>` (`build/desktop.png`
  1440 px, `build/phone.png` 390 px)

## Публикация

- Репозиторий — `github.com/openware-project/openware-project.github.io`, прямо на GitHub, без Gitea; Pages собирает
  ветку `main`, корень. Пуш в `main` выкладывает сайт: первая сборка открылась меньше чем через минуту после пуша
  (`gh api repos/openware-project/openware-project.github.io/pages --jq .status` → `built`).
- Описание и сайт организации — `gh api -X PATCH orgs/openware-project -f description=... -f blog=...` (токен `gh`
  владельца, роль admin).
- Ссылки на приложения и эмуляторы прошивок: `openware-ts1c/` и `openware-ts1c/emulator/`, `openware-mhp50/app/` и
  `openware-mhp50/emulator/`; демо приложений — `openware-ts1c/?demo=heat`, `openware-mhp50/app/?demo=idle`. Корень
  `openware-mhp50/` переадресует на `https://openware-project.github.io/#mhp50` (`docs/index.html` в `mhp50_fw`), поэтому
  якорь `#mhp50` не переименовывать.
- Пожертвования: ключи кошельков — Vaultwarden `openware/donations/bip39` (Bitcoin, Litecoin, EVM, Tron, Solana) и
  `openware/donations/ton`, пути и адреса — в заметках записей. Адрес на странице меняется только вместе с записью.

## Соглашения

- Тексты сайта — на английском в корне, на русском в `ru/`, на упрощённом китайском в `zh/`; комментарии и сообщения
  коммитов — на английском. Отчёты пользователю в чате — на русском.
- Каждое утверждение о прошивке на странице — из README её репозитория (таблица «What works» и страницы устройств — ещё
  из ответов сессий прошивок, сверенных с README); изменилось там — поправить здесь (правило агента, создавшего сайт, не
  слово владельца).
- Повторяющиеся действия — через `make`-таргеты.
- Ветка по умолчанию — `main`.
