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
- openware@vvzvlad.xyz: MX домена — Fastmail (`in1-smtp.messagingengine.com`); на RCPT TO сервер ответил `250 2.1.5 Ok`
  после серого списка — но так же и на случайный несуществующий адрес домена: похоже, ящик собирает всю почту домена.
- FCC: у Miniware (Guangzhou e-Design, код 2ATIF, https://fccid.io/2ATIF) шесть заявок — TS1C-P, TS1C-S и четыре MDP;
  MHP50 нет (поиск «MHP50» на fccid.io пуст). Фото платы MHP50 — в https://github.com/Ralim/IronOS/issues/1872 (SimGas,
  первое сообщение, 9 фото, плата V0.7A); EEVblog и Elektor фото внутренностей не имеют.
- `gh api orgs/openware-project` → `description: null`, `blog: null`.
- Репозитории организации (`gh repo list openware-project`):
  - `openware-ts1c` — «Alternative firmware for the Miniware TS1C cordless soldering station and iron». Код —
    `/Users/vvzvlad/Data/Projects/ts1c_fw`, публикуется из Gitea `projects/openware-ts1c` зеркалом на GitHub. Pages
    собирает workflow (`build_type: workflow`): приложение https://openware-project.github.io/openware-ts1c/ (200),
    эмулятор https://openware-project.github.io/openware-ts1c/emulator/ (200). Релизы v0.1.0–v0.4.0.
  - `openware-mhp50` — «Alternative firmware for the Miniware MHP50 mini hot plate, with G-code heating profiles». Код —
    `/Users/vvzvlad/Data/Projects/mhp50_fw`, пушится прямо на GitHub. Pages — legacy из `main:/docs`; корень
    https://openware-project.github.io/openware-mhp50/ (homepage репозитория) переадресует на `#mhp50` главной; приложение
    https://openware-project.github.io/openware-mhp50/app/ и эмулятор https://openware-project.github.io/openware-mhp50/emulator/
    → 200. Релизы v0.1.0, v0.1.1.
- Тексты лендинга взяты из README обоих репозиториев: строка «OpenWare is a project to rewrite the bad firmware of
  Miniware's excellent hardware» — оттуда же.
- Логотип `img/logo.svg` — копия `docs/logo.svg` из `mhp50_fw`; снимки экранов в `img/` — копии `docs/screens/*.png` из
  `ts1c_fw` (рисует `make screens` там) и `mhp50_fw`.

## 3. Решения и отвергнутые варианты

| Решение | Почему так | Что отвергли и почему |
| --- | --- | --- |
| Один статический `index.html` + `style.css`, без сборки и JS (исключение — `poll.js` голосования) | лендинг из текста, ссылок и картинок; нечего собирать | генератор сайтов (Jekyll, Hugo) — лишняя сборка ради одной страницы; `.nojekyll`, чтобы Pages не гонял Jekyll |
| Репозиторий прямо на GitHub (`openware-project/openware-project.github.io`), Pages из `main:/` (я решил) | так публикуется `openware-mhp50`; Pages собирает сам | Gitea с зеркалом, как `openware-ts1c`: зеркало не везёт теги и требует ручной синхронизации, а сайту нужен только push |
| Локальная папка `openware_site` (я решил) | имена новых проектов — snake_case | имя папки как у репозитория (`openware-project.github.io`) — его диктует GitHub, не соглашение |
| Картинки — копии в `img/`, не ссылки на чужие репозитории | файлы в `ts1c_fw` и `mhp50_fw` правят другие сессии, пути могут уехать | горячие ссылки на raw.githubusercontent.com |
| Версии релизов на странице не пишутся, ссылка ведёт на страницу релизов | номер на странице устаревал бы с каждым релизом | запрос к API GitHub из браузера — JS ради одного числа |
| Языки — владелец: «еще потом сайт надо будет перевести, и сделать ru/ch/eng переключатель»; до перевода — только английский | README обеих прошивок английские | — |
| Описание организации: «Rewriting the bad firmware of Miniware's excellent hardware: the TS1C soldering station and iron, the MHP50 hot plate», сайт — https://openware-project.github.io/ | фраза из README обеих прошивок | — |
| Пожертвования — владелец: «сделай там плиз пожертвования на покупку новых девайсов, через крипту. посоздавать кошельки во всех основных сетях и напиши что обязуюсь все пожертвования тратить на покупку новых устройств miniware для написания прошивок. если есть целевые пожертования, то пусть пишут на openware@vvzvlad.xyz» | — | — |
| Сети (я решил): Bitcoin, EVM (один адрес: Ethereum, BNB Chain, Polygon, Arbitrum, Optimism, Base), Tron, Solana, TON, Litecoin | основные сети для пожертвований; USDT/USDC ходят по ним же | Monero, Dogecoin — не делал |
| Ключи (я решил): одна фраза BIP39 на Bitcoin, Litecoin, EVM, Tron, Solana — Vaultwarden `openware/donations/bip39`; мнемоника TON (Tonkeeper) — `openware/donations/ton`; организация Infra, коллекция Infra logins. Пути и адреса — в заметках записей | одна фраза импортируется в обычные кошельки; у TON свой формат мнемоники | — |
| Страницы устройств — владелец: «еще надо сделать странички у устройств со схемотехникой, где расписать, че там внутри и как управляется, с блок-схемой и тыды»; образец формы — «можешь смотреть на схемы вот тут https://habr.com/en/articles/599791/» (статья о железе Flipper Zero: общая блок-схема, потом по блокам); выжимки по железу — «можешь доебаться до сессий которые писали прошивку, пусть тебе сделают выжимку по HW»; фото — «так у fcc должы быть же», «ну тогда ссылки накидай на то, где есть фотки» | — | — |
| Страница про эмуляторы — владелец: «еще напиши как устроен эмулятор» | — | — |
| Страницы: `ts1c-station.html`, `ts1c-iron.html`, `mhp50.html`, `emulators.html`; блок-схемы — SVG из скрипта на ките скилла illustration (`diagrams/*.py` → `img/*.svg`, `make diagrams`) (я решил) | без JS на странице; схема правится текстом | рисовать SVG руками — координаты на каждую правку; Mermaid — JS на странице; Graphviz — см. строку о блок-схемах |
| Демо приложений — владелец: «https://openware-project.github.io/openware-mhp50/app/?demo=idle ссылку на демо-режим программы для телефона тоже надо сделать»; кнопка Try the app demo: TS1C `?demo=heat`, MHP50 `app/?demo=idle` | у приложения TS1C демо уже есть (`?demo=heat`, `off`, `hold`, `boost`, `idle`…), просить сессию паяльника не о чем | — |
| Кнопки карточки — владелец: «ну сделай нормально, а? разбей, типа попробовать эмулятор, попробовать демо приложения, скачать прошивку, открыть приложение»; сетка 2×2: Try the emulator, Try the app demo / Download the firmware, Open the app | — | — |
| Таблица устройств — владелец: «еще список устройств сделай таблчикой, где будет типа паритет с родной прошивкой, приложение для телефона, возможность управления по usb, чтобы было видно что поддерживаем, а что нет»; секция «What works» на главной, строки — TS1C (станция и паяльник одной строкой: владелец «TS1C это одно устрйоство»), плитка MHP50 | данные — от сессий `ts1c-fw/session-768` (v0.4.0, README и `fw/app/cmd_*.c`) и `mhp50-fw/session-2` (README), сверены с README | — |
| Датчик дока станции TS1C — владелец: «там датчик холла» | на странице станции и на схеме — Hall sensor; что PA2 — механический контакт, остаётся догадкой | — |
| Паритет TS1C — владелец: «у паяла паритет. акселя там и нет, свой протокол это осознанно, конфиг тхт нахой не нужон» | в таблице TS1C — Yes, без списка отличий; на странице паяльника — владелец: «ну написать что прошивка его опрашивает но видимо его нет» | — |
| Блок-схемы — владелец: «блок диаграмма плохая»; «и я же показывал хабр, там диаграмма больше инфы содержит, там типы блоков разные, линии разные, цвета разные, шины подписаны, силовые шины толстые»; «вот тут спизди скилл диаграммы» (https://github.com/meklon/meklon_skills, скилл illustration, поставлен в ~/.claude/skills/illustration); про ключи входов: «сделай только свитч свитчом, типа через него проходит», остальное — «а так норм» | рисует субагент по скиллу (тема night, я решил: сайт тёмный), критик смотрит до выкладки | Graphviz с ortho: не разводит линии по выводам, сигнальные линии сливаются в пучки |
| Голосование — владелец: «оооо, сделай еще голосование, какое устройство следующим переписывать»; реализация (я решил): по задаче на устройство с меткой `next-device` в репозитории сайта, голос — 👍 под задачей; `poll.js` берёт задачи и счёт из API GitHub и сортирует список, без API остаётся список из HTML; кандидаты — девять устройств Miniware, которые продаются, обновляются самим владельцем по USB и не имеют открытой прошивки: TS1M, TS21, AirGo 140, MDP-P906, MDP-P905, MDP-M01, MDP-L1060, DT71, ES15S | у задач GitHub есть реакции и вход для голосующих; Discussions в репозитории выключены; новая задача с меткой попадает в список сама | сервис опросов — сторонний аккаунт и трекер; Discussions с опросом — у опроса GitHub нельзя добавить вариант; уже покрытые IronOS (TS101, TS80P, MHP30) и с исходниками Miniware (DS211–DS213, LA104) — не в списке |

## 4. Подводные камни

- headless Chrome не открывает окно уже ~500 px: снимок с `--window-size=390,…` выходит обрезанным справа, а не
  вёрсткой телефона. Ширина телефона — через рамку `tools/phone.html` (`make shots`).
- Корень https://openware-project.github.io/openware-mhp50/ переадресует на `#mhp50` главной (`docs/index.html` в
  `mhp50_fw`); на сайте ссылки ведут прямо на `app/` и `emulator/`.
