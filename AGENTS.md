# Agent Instructions — openware_site

Сайт организации OpenWare: https://openware-project.github.io/. Задача, проверенные факты и решения — `docs/SPEC.md`.

## Структура проекта

- `index.html`, `style.css` — вся страница, без сборки и JS; `.nojekyll` — Pages отдаёт файлы как есть
- `img/logo.svg` — копия `docs/logo.svg` из `/Users/vvzvlad/Data/Projects/mhp50_fw`
- `img/ts1c-*.png`, `img/mhp50-*.png` — копии снимков экранов из `docs/screens/` в `ts1c_fw` и `mhp50_fw`
  (`ts1c-flow` ← `flow_hold.png`, `ts1c-dial` ← `dial_heat.png`, `mhp50-run` ← `program_run.png`, `mhp50-list` ←
  `list_home.png`); их рисует `make screens` в тех репозиториях, а сами репозитории правят другие сессии — здесь не трогать
- `tools/phone.html` — рамка 390 px для `make shots`: headless Chrome не открывает окно уже ~500 px
- `Makefile` — `make serve` (http://localhost:8000), `make shots` (`build/desktop.png` 1440 px, `build/phone.png` 390 px)

## Публикация

- Репозиторий — `github.com/openware-project/openware-project.github.io`, прямо на GitHub, без Gitea; Pages собирает
  ветку `main`, корень. Пуш в `main` выкладывает сайт: первая сборка открылась меньше чем через минуту после пуша
  (`gh api repos/openware-project/openware-project.github.io/pages --jq .status` → `built`).
- Описание и сайт организации — `gh api -X PATCH orgs/openware-project -f description=... -f blog=...` (токен `gh`
  владельца, роль admin).
- Ссылки на приложения и эмуляторы прошивок: `openware-ts1c/` и `openware-ts1c/emulator/`, `openware-mhp50/app/` и
  `openware-mhp50/emulator/`. Корень `openware-mhp50/` отвечает 404 (Pages из `main:/docs`, `index.html` там нет); в
  `mhp50_fw` коммит b45c356 (`docs/index.html`) переадресует его на `https://openware-project.github.io/#mhp50`, пока
  не запушен. Якорь `#mhp50` поэтому не переименовывать.

## Соглашения

- Тексты сайта, комментарии и сообщения коммитов — на английском. Отчёты пользователю в чате — на русском.
- Каждое утверждение о прошивке на странице — из README её репозитория; изменилось там — поправить здесь (правило
  агента, создавшего сайт, не слово владельца).
- Повторяющиеся действия — через `make`-таргеты.
- Ветка по умолчанию — `main`.
