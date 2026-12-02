# openware_site — техническое задание

Сайт организации OpenWare на GitHub Pages: https://openware-project.github.io/ — лендинг с описанием проекта и ссылками
на его прошивки (исходники, релизы, приложение для телефона, эмулятор интерфейса). Публикуется из репозитория
`openware-project/openware-project.github.io`: GitHub отдаёт сайт организации только из репозитория с таким именем.

## 1. Задача

Слова владельца (передала сессия `ts1c-fw/session-768`, 2 декабря 2026): «запусти сессию пусть приведет в порядок
https://openware-project.github.io/, напишет там описание, поставил ссылки, сделает лендинг и все такое».

Готово, по брифу той сессии: сайт открывается по https://openware-project.github.io/ с описанием проекта и ссылками на
обе прошивки, их релизы, приложение и эмулятор; у организации на GitHub заполнены описание и сайт; страница проверена в
браузере на ширине телефона и компьютера.

## 2. Что есть (проверено 2 декабря 2026)

- `curl -s -o /dev/null -w '%{http_code}' https://openware-project.github.io/` → 404: сайта организации не было.
- `gh api orgs/openware-project` → `description: null`, `blog: null`.
- Репозитории организации (`gh repo list openware-project`):
  - `openware-ts1c` — «Alternative firmware for the Miniware TS1C cordless soldering station and iron». Код —
    `/Users/vvzvlad/Data/Projects/ts1c_fw`, публикуется из Gitea `projects/openware-ts1c` зеркалом на GitHub. Pages
    собирает workflow (`build_type: workflow`): приложение https://openware-project.github.io/openware-ts1c/ (200),
    эмулятор https://openware-project.github.io/openware-ts1c/emulator/ (200). Релизы v0.1.0–v0.3.0.
  - `openware-mhp50` — «Alternative firmware for the Miniware MHP50 mini hot plate, with G-code heating profiles». Код —
    `/Users/vvzvlad/Data/Projects/mhp50_fw`, пушится прямо на GitHub. Pages — legacy из `main:/docs`; корня у него нет:
    https://openware-project.github.io/openware-mhp50/ → 404, хотя это homepage репозитория; приложение
    https://openware-project.github.io/openware-mhp50/app/ и эмулятор https://openware-project.github.io/openware-mhp50/emulator/
    → 200. Релизы v0.1.0, v0.1.1.
- Тексты лендинга взяты из README обоих репозиториев: строка «OpenWare is a project to rewrite the bad firmware of
  Miniware's excellent hardware» — оттуда же.
- Логотип `img/logo.svg` — копия `docs/logo.svg` из `mhp50_fw`; снимки экранов в `img/` — копии `docs/screens/*.png` из
  `ts1c_fw` (рисует `make screens` там) и `mhp50_fw`.

## 3. Решения и отвергнутые варианты

| Решение | Почему так | Что отвергли и почему |
| --- | --- | --- |
| Один статический `index.html` + `style.css`, без сборки и JS | лендинг из текста, ссылок и картинок; нечего собирать | генератор сайтов (Jekyll, Hugo) — лишняя сборка ради одной страницы; `.nojekyll`, чтобы Pages не гонял Jekyll |
| Репозиторий прямо на GitHub (`openware-project/openware-project.github.io`), Pages из `main:/` (я решил) | так публикуется `openware-mhp50`; Pages собирает сам | Gitea с зеркалом, как `openware-ts1c`: зеркало не везёт теги и требует ручной синхронизации, а сайту нужен только push |
| Локальная папка `openware_site` (я решил) | имена новых проектов — snake_case | имя папки как у репозитория (`openware-project.github.io`) — его диктует GitHub, не соглашение |
| Картинки — копии в `img/`, не ссылки на чужие репозитории | файлы в `ts1c_fw` и `mhp50_fw` правят другие сессии, пути могут уехать | горячие ссылки на raw.githubusercontent.com |
| Версии релизов на странице не пишутся, ссылка ведёт на страницу релизов | номер на странице устаревал бы с каждым релизом | запрос к API GitHub из браузера — JS ради одного числа |
| Только английский | README обеих прошивок английские | — |
| Описание организации: «Rewriting the bad firmware of Miniware's excellent hardware: the TS1C soldering station and iron, the MHP50 hot plate», сайт — https://openware-project.github.io/ | фраза из README обеих прошивок | — |

## 4. Подводные камни

- headless Chrome не открывает окно уже ~500 px: снимок с `--window-size=390,…` выходит обрезанным справа, а не
  вёрсткой телефона. Ширина телефона — через рамку `tools/phone.html` (`make shots`).
- Корень https://openware-project.github.io/openware-mhp50/ — 404 (это забота репозитория плитки); на сайте ссылки ведут
  прямо на `app/` и `emulator/`.
