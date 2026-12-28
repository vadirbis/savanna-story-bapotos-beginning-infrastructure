# Этап 2. Контейнеризация и автоматизация

## Часть 11. CI/CD: GitHub Actions и публикация игры на GitHub Pages — финал проекта

> **Проект:** Savanna Story: Bapoto's Beginning — DevOps-инфраструктура  
> **Репозиторий:** `vadirbis/savanna-story-bapotos-beginning-infrastructure`  
> **Период выполнения:** 27 декабря 2026 года  
> **Инструменты:** Git Bash (MINGW64), Git, GitHub Actions, GitHub Pages, YAML  
> **Итог:** я настроил автоматическую выкладку: после `git push` в `main` GitHub Actions публикует папку `site/` на GitHub Pages. Первый запуск прошёл успешно, игра открылась на `vadirbis.github.io`.

[← Предыдущий отчёт](report-stage-2-10-docker.md) · [Следующий отчёт об инцидентах →](incidents/report-stage-incidents.md)

## Содержание

- [1. Что я сделал на этом этапе](#1-что-я-сделал-на-этом-этапе)
- [2. Хронология](#2-хронология)
- [3. Подробный ход работы](#3-подробный-ход-работы)
  - [Часть A. Проверка Web-сборки](#часть-a-проверка-web-сборки)
  - [Часть B. Создание workflow](#часть-b-создание-workflow)
  - [Часть C. Настройка GitHub Pages](#часть-c-настройка-github-pages)
  - [Часть D. Коммит, push и проверка](#часть-d-коммит-push-и-проверка)
- [4. Возникшие замечания и их решение](#4-возникшие-замечания-и-их-решение)
- [5. Итог одиннадцатой части](#5-итог-одиннадцатой-части)
- [6. Чему я научился](#6-чему-я-научился)

---

### 1. Что я сделал на этом этапе

- проверил, что Web-сборка лежит в `site/` и отслеживается Git;
- создал каталог `.github/workflows` и файл `deploy-pages.yml`;
- описал workflow: получение репозитория, настройка Pages, загрузка артефакта и деплой;
- переключил источник GitHub Pages на **GitHub Actions**;
- закоммитил и отправил workflow на GitHub;
- проверил успешный запуск и открыл опубликованную игру в браузере.

---

[⬆ К содержанию](#содержание)

### 2. Хронология

Всю работу я выполнил 27 декабря 2026 года: проверил файлы сборки, написал workflow, включил публикацию через GitHub Actions, сделал коммит и push, после чего убедился, что сайт доступен в интернете.

---

[⬆ К содержанию](#содержание)

### 3. Подробный ход работы

[⬆ К содержанию](#содержание)

#### Часть A. Проверка Web-сборки

##### Скрин 1 — смотрю содержимое `site/`

![571](screenshots/571_CICD.png)

```bash
ls -lah site/
```

В папке лежит Web-сборка (всего `82M`): `index.html`, `game.zip` (`44M`), `renpy.wasm` (`21M`), `renpy.data` (`15M`), `renpy.js`, манифест и service worker.

##### Скрин 2 — проверяю, что ключевые файлы в Git

![572](screenshots/572_CICD.png)

```bash
git ls-files site/index.html site/game.zip site/renpy.data site/renpy.js site/renpy.wasm
```

Все пять файлов отслеживаются, значит они попадут в репозиторий на сервере GitHub и их можно публиковать.

---

[⬆ К содержанию](#содержание)

#### Часть B. Создание workflow

##### Скрин 3 — создаю каталог для workflow

![573](screenshots/573_CICD.png)

```bash
mkdir -p .github/workflows
```

GitHub Actions ищет файлы workflow именно в `.github/workflows`.

##### Скрин 4 — создаю файл `deploy-pages.yml`

![574](screenshots/574_CICD.png)

```bash
cd .github/
ls -la
cd workflows/
touch deploy-pages.yml
```

Проверил структуру каталога и создал пустой файл workflow.

##### Скрин 5 — описываю автоматическую выкладку

![575](screenshots/575_CICD.png)

```yaml
name: "Deploy Savanna Story: Bapoto's Beginning to GitHub Pages"
on:
  push:
    branches:
      - main
  workflow_dispatch:

permissions:
  contents: read
  pages: write
  id-token: write

concurrency:
  group: pages
  cancel-in-progress: true

jobs:
  deploy:
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}

    runs-on: ubuntu-latest

    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Setup GitHub Pages
        uses: actions/configure-pages@v5

      - name: Upload website artifact
        uses: actions/upload-pages-artifact@v3
        with:
          path: site/

      - name: Deploy to GitHub Pages
        id: deployment
        uses: actions/deploy-pages@v4
```

Workflow запускается при push в `main` или вручную (`workflow_dispatch`). Права: чтение репозитория, запись в Pages и `id-token` для подтверждения деплоя. `concurrency` отменяет незавершённый запуск, если начался новый. Публикуется только папка `site/`.

---

[⬆ К содержанию](#содержание)

#### Часть C. Настройка GitHub Pages

##### Скрин 6 — проверяю настройки Pages

![576](screenshots/576_CICD.png)

GitHub Pages пока выключен: источник — `Deploy from a branch`, ветка — `None`.

##### Скрин 7 — выбираю источник GitHub Actions

![577](screenshots/577_CICD.png)

Переключил **Source** на `GitHub Actions`: теперь сайт публикует мой workflow. HTTPS для домена `vadirbis.github.io` включён принудительно.

---

[⬆ К содержанию](#содержание)

#### Часть D. Коммит, push и проверка

##### Скрин 8 — добавляю workflow в индекс

![578](screenshots/578_CICD.png)

```bash
git add .github/workflows/deploy-pages.yml
git status --short
```

В индексе только `deploy-pages.yml`; скриншоты пока не отслеживаются. Git предупредил, что `CRLF` будет заменён на `LF`.

##### Скрин 9 — делаю коммит и отправляю на GitHub

![579](screenshots/579_CICD.png)

```bash
git commit -m "ci: add GitHub Pages deployment workflow"
git status -sb
git push
```

Создан коммит `75ede79` (39 строк). Перед отправкой ветка опережала `origin/main` на один коммит; push прошёл: `6e4bc36..75ede79`.

##### Скрин 10 — проверяю запуск в Actions

![580](screenshots/580_CICD.png)

Запуск `#1` завершился успешно (зелёная галочка) за `29s`.

##### Скрин 11 — открываю опубликованную игру

![581](screenshots/581_CICD.png)

На `vadirbis.github.io` открылось главное меню **Savanna Story: Bapoto's Beginning — Promo Prequel**. Игра доступна в браузере из интернета.

**Результат:** выкладка сайта автоматизирована — от `git push` до опубликованной игры.

---

[⬆ К содержанию](#содержание)

### 4. Возникшие замечания и их решение

| Ситуация | Что я увидел | Что делать |
|---|---|---|
| Pages выключен (скрин 6) | Источник `Deploy from a branch`, ветка `None` | Выбрал источник `GitHub Actions` (скрин 7) |
| Окончания строк (скрин 8) | Предупреждение `CRLF will be replaced by LF` | Это нормализация окончаний строк, коммиту она не помешала |
| Скриншоты (скрины 8–9) | Файлы в `docs/screenshots/` не отслеживаются | Добавить их вместе с отчётом отдельным коммитом |

---

[⬆ К содержанию](#содержание)

### 5. Итог одиннадцатой части

За 27 декабря я:

1. Проверил Web-сборку в `site/`.
2. Написал workflow `deploy-pages.yml`.
3. Включил GitHub Pages через GitHub Actions.
4. Отправил коммит `75ede79` и получил успешный первый запуск.
5. Открыл игру по адресу в интернете.

[⬆ К содержанию](#содержание)

### 6. Чему я научился

Я понял, как работает CI/CD на практике: событие `push` запускает workflow, тот на чистой машине получает репозиторий, упаковывает сайт в артефакт и публикует его. Выкладывать файлы вручную больше не нужно.

---

## Итог всей работы — 27 декабря 2026 года

Я прошёл путь от папки с игрой на компьютере до сайта, который обновляется сам:

| Этап работы | Что сделано |
|---|---|
| Репозиторий и сборка (Части 1–2) | Игра перенесена в Git, подготовлена Web-версия |
| Серверы и безопасность (Части 3–4) | `web01` и `data01`, SSH-ключи, `ufw` |
| Веб и данные (Части 5–6) | Nginx, Apache, GoAccess, PostgreSQL |
| Эксплуатация (Части 7–9) | Скрипты, бэкапы, мониторинг, разбор четырёх инцидентов |
| Контейнеры и доставка (Части 10–11) | Docker, Compose, GitHub Actions, GitHub Pages |

Я сделал это! 

---

<div align="center">

#  Добро пожаловать в Саванну! 

**Savanna Story: Bapoto's Beginning**

*Одна игра. Одиннадцать частей. Один большой путь.*

**27 декабря 2026 года**

</div>


---

[⬆ К содержанию](#содержание) · [← Предыдущий отчёт](report-stage-2-10-docker.md) · [Следующий отчёт об инцидентах →](incidents/report-stage-incidents.md)
