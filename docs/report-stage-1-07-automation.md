## Часть 7. Автоматизация: скрипты Bash и Python, резервное копирование, `cron`, `systemd` и проверка выкладки

> **Проект:** Savanna Story: Bapoto's Beginning — DevOps-инфраструктура  
> **Репозиторий:** `vadirbis/savanna-story-bapotos-beginning-infrastructure`  
> **Период выполнения:** 21–22 декабря 2026 года  
> **Инструменты:** Bash, Python 3 (`psycopg2`), PostgreSQL 16 (`psql`, `pg_dump`, `pg_restore`), `cron`, `systemd`, `journalctl`, Nginx, nano, Visual Studio Code, Git Bash (`ssh`, `scp`), Oracle VM VirtualBox  
> **Итог:** я написал скрипты выкладки, проверки здоровья сайта, разбора журнала Nginx и резервного копирования базы, настроил расписание `cron`, создал службы и таймеры `systemd`, проверил восстановление из резервной копии и перенёс скрипты и конфигурации в репозиторий.

[← Предыдущий отчёт](report-stage-1-06-postgresql.md) · [Следующий отчёт →](report-stage-1-08-monitoring.md)

## Содержание

- [1. Что я сделал на этом этапе](#1-что-я-сделал-на-этом-этапе)
- [2. Хронология](#2-хронология)
- [3. Подробный ход работы](#3-подробный-ход-работы)
  - [Часть A. Зависимости и параметры подключения](#часть-a-зависимости-и-параметры-подключения)
  - [Часть B. Скрипт выкладки `deploy.sh`](#часть-b-скрипт-выкладки-deploysh)
  - [Часть C. Скрипт `healthcheck.sh`](#часть-c-скрипт-healthchecksh)
  - [Часть D. Парсер журнала `parse_access_log.py`](#часть-d-парсер-журнала-parse_access_logpy)
  - [Часть E. Резервное копирование на `data01`](#часть-e-резервное-копирование-на-data01)
  - [Часть F. Расписание `cron`](#часть-f-расписание-cron)
  - [Часть G. Перенос скриптов и расписаний в репозиторий](#часть-g-перенос-скриптов-и-расписаний-в-репозиторий)
  - [Часть H. Службы и таймеры `systemd`](#часть-h-службы-и-таймеры-systemd)
  - [Часть I. Сквозная проверка: браузер, журнал, база](#часть-i-сквозная-проверка-браузер-журнал-база)
  - [Часть J. Проверка восстановления из копии](#часть-j-проверка-восстановления-из-копии)
  - [Часть K. Проверка `deploy.sh`](#часть-k-проверка-deploysh)
  - [Часть L. Файлы `systemd` в репозитории и снимки машин](#часть-l-файлы-systemd-в-репозитории-и-снимки-машин)
- [4. Возникшие замечания и их решение](#4-возникшие-замечания-и-их-решение)
- [5. Итог седьмой части](#5-итог-седьмой-части)
- [6. Чему я научился](#6-чему-я-научился)

---

### 1. Что я сделал на этом этапе

- сохранил параметры подключения к базе в `/etc/bapoto/db.env` с правами `600`;
- написал `deploy.sh` с проверками и откатом, `healthcheck.sh` и `parse_access_log.py`;
- исправил ошибку запуска парсера из-за пустой строки перед shebang;
- написал `backup_bapoto_db.sh` и исправил ошибку с рабочим каталогом;
- настроил `cron` для `root` на `web01` и для `postgres` на `data01`;
- создал две службы и два таймера `systemd` и вручную проверил службы;
- проверил всю цепочку «браузер → Nginx → журнал → парсер → PostgreSQL»;
- восстановил резервную копию в тестовую базу;
- проверил успешную выкладку релиза и отказ для релиза без `index.html`;
- скопировал файлы в репозиторий и сделал снимки обеих машин.

---

[⬆ К содержанию](#содержание)

### 2. Хронология

21 декабря я подготовил `db.env`, написал скрипты и проверил парсер, сделал резервные копии и настроил `cron`. 22 декабря перенёс файлы в репозиторий, создал и проверил службы `systemd`, проверил поступление записей в базу, восстановление из копии и скрипт выкладки, после чего сделал снимки машин.

---

[⬆ К содержанию](#содержание)

### 3. Подробный ход работы

[⬆ К содержанию](#содержание)

#### Часть A. Зависимости и параметры подключения

##### Скрин 1 — устанавливаю `psycopg2`

![302](screenshots/302_python.png)

```bash
sudo apt install -y python3-psycopg2
```

На `web01` я ставлю библиотеку, через которую Python подключается к PostgreSQL.

##### Скрин 2 — создаю каталог настроек

![303](screenshots/303_python.png)

```bash
sudo install -d -m 755 /etc/bapoto
```

Команда `install -d` создаёт каталог и сразу задаёт ему права.

##### Скрин 3 — открываю `db.env`

![304](screenshots/304_python.png)

```bash
sudo nano /etc/bapoto/db.env
```

Параметры подключения я храню отдельно от кода.

##### Скрин 4 — заполняю параметры

![305](screenshots/305_python.png)

```text
DB_HOST=192.168.56.20
DB_PORT=5432
DB_NAME=bapoto_stats
DB_USER=bapoto_app
DB_PASSWORD=
```

Пароль на скриншоте не показан: поле `DB_PASSWORD` пустое на момент снимка. Настоящее значение в отчёт и репозиторий не попадает.

##### Скрин 5 — закрываю доступ к файлу

![306](screenshots/306_python.png)

```bash
sudo chmod 600 /etc/bapoto/db.env
```

Читать и менять файл может только владелец.

##### Скрин 6 — проверяю права

![307](screenshots/307_python.png)

```bash
ls -l /etc/bapoto/db.env
```

Права `-rw-------`, владелец `root:root`, размер 103 байта.

##### Скрин 7 — проверяю подключение через `db.env`

![308](screenshots/308_python.png)

```bash
sudo bash -c 'set -a; source /etc/bapoto/db.env; set +a; PGPASSWORD="$DB_PASSWORD" psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" -c "SELECT current_database(), current_user;"'
```

`set -a` экспортирует переменные из файла. Ответ: база `bapoto_stats`, роль `bapoto_app`.

**Результат:** параметры подключения защищены и работают.

---

[⬆ К содержанию](#содержание)

#### Часть B. Скрипт выкладки `deploy.sh`

##### Скрин 8 — создаю каталог для скриптов

![309](screenshots/309_python.png)

```bash
sudo install -d -m 755 /usr/local/bin/bapoto
```

##### Скрин 9 — проверяю каталог

![310](screenshots/310_python.png)

```bash
ls -ld /usr/local/bin/bapoto
```

Права `drwxr-xr-x`, владелец `root`.

##### Скрин 10 — открываю `deploy.sh`

![311](screenshots/311_python.png)

```bash
sudo nano /usr/local/bin/bapoto/deploy.sh
```

##### Скрин 11 — начало скрипта

![312](screenshots/312_python.png)

```bash
set -Eeuo pipefail

BASE_DIR="/var/www/bapoto"
RELEASES_DIR="$BASE_DIR/releases"
CURRENT_LINK="$BASE_DIR/current"
HEALTH_URL="http://127.0.0.1:8080/health"
SITE_URL="http://127.0.0.1:8080/"
```

`set -Eeuo pipefail` останавливает скрипт при ошибках и обращении к незаданной переменной. Далее скрипт требует ровно один аргумент, проверяет, что релиз лежит внутри `releases` и содержит `index.html`, и запоминает предыдущий релиз.

##### Скрин 12 — переключение релиза и откат

![313](screenshots/313_python.png)

```bash
ln -s "$RELEASE_DIR" "$TMP_LINK"
mv -Tf "$TMP_LINK" "$CURRENT_LINK"
```

Ссылка `current` заменяется одной операцией `mv`, поэтому сайт не остаётся без неё. Затем `curl` проверяет `/health` и главную страницу. При ошибке скрипт возвращает предыдущий релиз и завершается с кодом 1.

##### Скрин 13 — проверяю синтаксис и выдаю права

![314](screenshots/314_python.png)

```bash
sudo bash -n /usr/local/bin/bapoto/deploy.sh
sudo chmod 755 /usr/local/bin/bapoto/deploy.sh
ls -l /usr/local/bin/bapoto/deploy.sh
```

`bash -n` проверяет синтаксис без выполнения. Ошибок нет, права `-rwxr-xr-x`.

**Результат:** скрипт выкладки готов; его работу я проверил в Части K.

---

[⬆ К содержанию](#содержание)

#### Часть C. Скрипт `healthcheck.sh`

##### Скрин 14 — открываю файл

![315](screenshots/315_python.png)

```bash
sudo nano /usr/local/bin/bapoto/healthcheck.sh
```

##### Скрин 15 — пишу четыре проверки

![316](screenshots/316_python.png)

Скрипт проверяет: 1) активна ли служба Nginx; 2) отвечает ли `/health`; 3) отвечает ли главная страница; 4) свободно ли не меньше 1024 МБ на диске. Ошибки он считает в переменной `ERRORS` и завершается кодом 0 или 1. Здесь стоит `set -u` без `-e`, чтобы после первой неудачи выполнялись остальные проверки.

##### Скрин 16 — проверяю синтаксис и права

![317](screenshots/317_python.png)

```bash
sudo bash -n /usr/local/bin/bapoto/healthcheck.sh
sudo chmod 755 /usr/local/bin/bapoto/healthcheck.sh
ls -l /usr/local/bin/bapoto/
```

В каталоге два исполняемых файла: `deploy.sh` и `healthcheck.sh`.

##### Скрин 17 — запускаю проверку

![318](screenshots/318_python.png)

```bash
sudo /usr/local/bin/bapoto/healthcheck.sh
```

Все четыре пункта `OK`, свободно 5858 МБ, итог `SUCCESS: All checks passed`.

**Результат:** проверка здоровья сайта работает.

---

[⬆ К содержанию](#содержание)

#### Часть D. Парсер журнала `parse_access_log.py`

##### Скрин 18 — смотрю журнал и таблицу

![319](screenshots/319_python.png)

В `/var/log/nginx/bapoto_access.log` есть строка запроса `GET /` со статусом 200. Командой `\d access_log` я проверил столбцы и индексы таблицы, чтобы парсер записывал подходящие значения.

##### Скрин 19 — открываю файл парсера

![320](screenshots/320_python.png)

```bash
sudo nano /usr/local/bin/bapoto/parse_access_log.py
```

##### Скрин 20 — настройки и чтение конфигурации

![321](screenshots/321_python.png)

Заданы пути к журналу, `db.env` и файлу состояния `/var/lib/bapoto/access_log.state`. Регулярное выражение выделяет IP, время, метод, путь, статус, размер и `User-Agent`. Функции читают параметры базы и сохраняют состояние через временный файл и `os.replace`.

##### Скрин 21 — разбор строки и позиция чтения

![322](screenshots/322_python.png)

`parse_line` превращает строку в кортеж для вставки. `main` сравнивает inode и размер файла: если журнал заменён или урезан, чтение начинается сначала. Незавершённая строка не обрабатывается.

##### Скрин 22 — запись в базу

![323](screenshots/323_python.png)

Записи добавляются запросом `INSERT` с параметрами `%s`, поэтому данные из журнала не подставляются в текст SQL напрямую. Позиция сохраняется только после успешной транзакции.

##### Скрин 23 — компилирую и выдаю права

![324](screenshots/324_python.png)

```bash
sudo python3 -m py_compile /usr/local/bin/bapoto/parse_access_log.py
sudo chmod 755 /usr/local/bin/bapoto/parse_access_log.py
ls -l /usr/local/bin/bapoto/
```

Синтаксических ошибок нет. Появился каталог `__pycache__`.

##### Скрин 24 — первый запуск завершается ошибкой

![325](screenshots/325_python.png)

```text
parse_access_log.py: 4: import: not found
...
parse_access_log.py: 16: Syntax error: "(" unexpected
```

Вывод `head -n 5` показал причину: первая строка пустая, а `#!/usr/bin/env python3` стоит второй. Shebang работает только в первой строке, поэтому файл выполнялся как shell-скрипт.

##### Скрин 25 — вижу пустое начало файла

![326](screenshots/326_python.png)

В nano перед импортами пустые строки.

##### Скрин 26 — переношу shebang на первую строку

![327](screenshots/327_python.png)

```python
#!/usr/bin/env python3
```

##### Скрин 27 — проверяю первую строку

![328](screenshots/328_python.png)

```bash
sudo head -n 1 /usr/local/bin/bapoto/parse_access_log.py
```

Первая строка теперь правильная.

##### Скрин 28 — запускаю парсер и читаю базу

![329](screenshots/329_python.png)

Ответ `Imported 1 log record(s).` В таблице строка `id = 2`: `GET /`, статус 200, 6331 байт, `curl/8.5.0`. Номер 1 достался тестовой строке из Части 6.

##### Скрин 29 — смотрю файл состояния

![330](screenshots/330_python.png)

```json
{"inode": 266186, "offset": 86}
```

Парсер запомнил, что прочитал 86 байт этого файла.

##### Скрин 30 — повторный запуск

![331](screenshots/331_python.png)

`No new valid log records.` Одна и та же строка не записывается дважды.

##### Скрин 31 — разбираюсь с `/health`

![332](screenshots/332_python.png)

Запрос `/health` вернул `ok`, но в журнале не появился. В конфигурации Nginx для этого адреса стоит `access_log off`. Поэтому для проверки я запросил главную страницу и получил `HTTP 200`.

##### Скрин 32 — вижу новую строку в журнале

![333](screenshots/333_python.png)

Теперь в журнале две записи: за 14:38:10 и 15:10:14.

##### Скрин 33 — импортирую новую запись

![334](screenshots/334_python.png)

Парсер добавил ровно одну строку (`id = 3`), всего в таблице две.

##### Скрин 34 — ещё раз проверяю повтор

![335](screenshots/335_python.png)

Снова `No new valid log records.`

**Результат:** парсер переносит в базу только новые строки журнала.

---

[⬆ К содержанию](#содержание)

#### Часть E. Резервное копирование на `data01`

##### Скрин 35 — создаю каталог копий

![336](screenshots/336_python.png)

```bash
hostname
pg_dump --version
sudo install -d -o postgres -g postgres -m 750 /var/backups/bapoto
ls -ld /var/backups/bapoto
```

`pg_dump` версии 16.16, каталог принадлежит `postgres`, права `750`.

##### Скрин 36 — открываю новый скрипт

![337](screenshots/337_python.png)

```bash
sudo nano /usr/local/bin/backup_bapoto_db.sh
```

##### Скрин 37 — пишу скрипт

![338](screenshots/338_python.png)

```bash
pg_dump -Fc -d "$DB_NAME" -f "$BACKUP_FILE"
find "$BACKUP_DIR" -maxdepth 1 -type f -name "${DB_NAME}_*.dump" \
    -printf '%T@ %p\n' | sort -nr | tail -n +8 | cut -d' ' -f2-
```

Скрипт делает копию в custom-формате (`-Fc`), удаляет неудачный или пустой файл, ставит права `600`, оставляет 7 последних копий и пишет `backup.log`.

##### Скрин 38 — проверяю синтаксис и права

![339](screenshots/339_python.png)

```bash
sudo bash -n /usr/local/bin/backup_bapoto_db.sh
sudo chmod 750 /usr/local/bin/backup_bapoto_db.sh
```

Владелец пока `root:root`, поэтому `postgres` запустить файл не сможет.

##### Скрин 39 — меняю владельца

![340](screenshots/340_python.png)

```bash
sudo chown postgres:postgres /usr/local/bin/backup_bapoto_db.sh
```

##### Скрин 40 — первый запуск

![341](screenshots/341_python.png)

Копия `..._15-22-51.dump` (5,4 КБ) создана, но появилась ошибка `find: Failed to restore initial working directory: /home/irbis: Permission denied`, а строки `SUCCESS` нет. Пользователь `postgres` не имеет доступа к домашнему каталогу `irbis`, и из-за `set -e` скрипт прервался на `find`.

##### Скрин 41 — проверяю причину из `/tmp`

![342](screenshots/342_python.png)

```bash
cd /tmp
sudo -u postgres /usr/local/bin/backup_bapoto_db.sh
```

Из доступного каталога скрипт доходит до `SUCCESS`.

##### Скрин 42 — смотрю содержимое копии

![343](screenshots/343_python.png)

```bash
sudo -u postgres pg_restore --list /var/backups/bapoto/bapoto_stats_2026-12-21_15-24-56.dump
```

В архиве таблица с данными, последовательность, три представления, индексы, ограничение и права.

##### Скрин 43 — добавляю переход в `/tmp`

![344](screenshots/344_python.png)

В начало скрипта добавил `cd /tmp`, чтобы он не зависел от того, откуда его запускают.

##### Скрин 44 — проверяю запуск

![345](screenshots/345_python.png)

Копия `..._15-30-18.dump` создана, `SUCCESS` записан.

##### Скрин 45 — заменяю каталог на `/`

![346](screenshots/346_python.png)

```bash
cd /
```

Корень доступен на чтение всем пользователям, это мой окончательный вариант.

##### Скрин 46 — проверяю итоговый вариант

![347](screenshots/347_python.png)

Синтаксис без ошибок, создана копия `..._15-35-42.dump`.

##### Скрин 47 — проверяю копии и журнал

![348](screenshots/348_python.png)

В каталоге четыре копии с правами `600` и `backup.log`. Для запуска 15:22 есть только `Starting`, для трёх следующих — ещё и `SUCCESS`.

**Результат:** копии создаются, а скрипт не зависит от текущего каталога.

---

[⬆ К содержанию](#содержание)

#### Часть F. Расписание `cron`

##### Скрин 48 — открываю `crontab` пользователя `postgres`

![349](screenshots/349_python.png)

На `data01` пока только комментарии.

##### Скрин 49 — добавляю ночную копию

![350](screenshots/350_python.png)

```text
0 2 * * * /usr/local/bin/backup_bapoto_db.sh >> /var/backups/bapoto/cron.log 2>&1
```

Запуск каждый день в 02:00; вывод и ошибки идут в `cron.log`.

##### Скрин 50 — проверяю расписание и службу

![351](screenshots/351_cron.png)

`sudo crontab -u postgres -l` показывает задание, служба `cron` — `active (running)` и `enabled`.

##### Скрин 51 — проверяю время сервера

![352](screenshots/352_python.png)

`timedatectl`: часовой пояс `Etc/UTC`, время синхронизировано. Значит, 02:00 — это 02:00 UTC.

##### Скрин 52 — проверяю `cron` на `web01`

![353](screenshots/353_cron.png)

Служба активна и включена в автозапуск.

##### Скрин 53 — открываю `crontab` пользователя `root`

![354](screenshots/354_cron.png)

На `web01` заданий ещё нет.

##### Скрин 54 — добавляю два задания

![355](screenshots/355_cron.png)

```text
* * * * * /usr/local/bin/bapoto/parse_access_log.py >> /var/log/bapoto-parser.log 2>&1
*/5 * * * * /usr/local/bin/bapoto/healthcheck.sh >> /var/log/bapoto-healthcheck.log 2>&1
```

Парсер запускается каждую минуту, проверка сайта — каждые пять минут.

##### Скрин 55 — проверяю расписание

![356](screenshots/356_cron.png)

```bash
sudo crontab -l
```

##### Скрин 56 — читаю журнал парсера

![357](screenshots/357_cron.png)

Три записи `No new valid log records.` — `cron` запускает парсер.

##### Скрин 57 — читаю журнал проверки

![358](screenshots/358_cron.png)

Последняя проверка завершилась `SUCCESS`, свободно 5887 МБ.

**Результат:** задания на `web01` выполняются. Ночной запуск копии в 02:00 на этих скриншотах ещё не подтверждён.

---

[⬆ К содержанию](#содержание)

#### Часть G. Перенос скриптов и расписаний в репозиторий

##### Скрин 58 — проверяю каталог `infra/`

![359](screenshots/359_cron.png)

Есть каталоги `cron`, `scripts`, `systemd` и остальные.

##### Скрин 59 — копирую `deploy.sh`

![360](screenshots/360_cron.png)

```bash
scp -F /c/Projects/ssh/config web01-deploy:/usr/local/bin/bapoto/deploy.sh scripts/bash/deploy.sh
```

Git Bash снова не смог сохранить отпечаток в `~/.ssh`, но файл скопирован.

##### Скрин 60 — копирую `healthcheck.sh`

![361](screenshots/361_cron.png)

```bash
scp -F /c/Projects/ssh/config web01-deploy:/usr/local/bin/bapoto/healthcheck.sh scripts/bash/healthcheck.sh
```

##### Скрин 61 — копирую парсер

![362](screenshots/362_cron.png)

```bash
scp -F /c/Projects/ssh/config web01-deploy:/usr/local/bin/bapoto/parse_access_log.py scripts/python/parse_access_log.py
```

##### Скрин 62 — вывожу скрипт копирования

![363](screenshots/363_cron.png)

```bash
sudo cat /usr/local/bin/backup_bapoto_db.sh
```

Он принадлежит `postgres` с правами `750`, поэтому переношу его через вывод `cat`.

##### Скрин 63 — сохраняю его в VS Code

![364](screenshots/364_cron.png)

Файл `infra/scripts/bash/backup_bapoto_db.sh`. На снимке вкладка ещё не сохранена (точка рядом с именем).

##### Скрин 64 — проверяю синтаксис локально

![365](screenshots/365_cron.png)

```bash
bash -n deploy.sh healthcheck.sh backup_bapoto_db.sh && echo "All Bash scripts: syntax OK"
cd ../python
python -m py_compile parse_access_log.py
```

Ошибок не выведено. Замечу, что `bash -n` с несколькими именами проверяет только первый файл, остальные передаются ему как аргументы. Для полной проверки нужен цикл по файлам.

##### Скрин 65 — вывожу `crontab` `web01`

![366](screenshots/366_cron.png)

```bash
ssh -t -F /c/Projects/ssh/config web01 "sudo crontab -l"
```

##### Скрин 66 — сохраняю задания `web01`

![367](screenshots/367_cron.png)

В файл `cron/web01-root.crontab` вписал две рабочие строки без комментариев.

##### Скрин 67 — команда открытия файла

![368](screenshots/368_cron.png)

```bash
nano cron/web01-root.crontab
```

##### Скрин 68 — вывожу `crontab` `data01`

![369](screenshots/369_cron.png)

```bash
ssh -t -F /c/Projects/ssh/config data01 "sudo crontab -u postgres -l"
```

##### Скрин 69 — сохраняю задание `data01`

![370](screenshots/370_cron.png)

Файл `cron/data01-postgres.crontab`.

##### Скрин 70 — проверяю файл

![371](screenshots/371_cron.png)

```bash
cat cron/data01-postgres.crontab
```

Строка совпадает с расписанием на сервере.

**Результат:** скрипты и расписания перенесены в `infra/`.

---

[⬆ К содержанию](#содержание)

#### Часть H. Службы и таймеры `systemd`

##### Скрин 71 — открываю службу проверки

![372](screenshots/372_systemd.png)

```bash
sudo nano /etc/systemd/system/bapoto-healthcheck.service
```

##### Скрин 72 — описываю службу проверки

![373](screenshots/373_systemd.png)

```ini
[Unit]
Description=Bapoto Website Health Check
After=network-online.target nginx.service
Wants=network-online.target

[Service]
Type=oneshot
ExecStart=/usr/local/bin/bapoto/healthcheck.sh
```

`oneshot` — служба выполняет задачу и завершается.

##### Скрин 73 — открываю таймер проверки

![374](screenshots/374_systemd.png)

```bash
sudo nano /etc/systemd/system/bapoto-healthcheck.timer
```

##### Скрин 74 — описываю таймер проверки

![375](screenshots/375_systemd.png)

```ini
OnBootSec=2min
OnUnitActiveSec=5min
AccuracySec=1min
Unit=bapoto-healthcheck.service
```

Первый запуск через 2 минуты после загрузки, затем каждые 5 минут.

##### Скрин 75 — открываю службу парсера

![376](screenshots/376_systemd.png)

```bash
sudo nano /etc/systemd/system/bapoto-logparser.service
```

##### Скрин 76 — описываю службу парсера

![377](screenshots/377_systemd.png)

```ini
EnvironmentFile=/etc/bapoto/db.env
ExecStart=/usr/bin/python3 /usr/local/bin/bapoto/parse_access_log.py
```

`After=postgresql.service` здесь ни на что не влияет: сервер базы находится на другой машине, `data01`.

##### Скрин 77 — открываю таймер парсера

![378](screenshots/378_systemd.png)

```bash
sudo nano /etc/systemd/system/bapoto-logparser.timer
```

##### Скрин 78 — описываю таймер парсера

![379](screenshots/379_systemd.png)

```ini
OnBootSec=1min
OnUnitActiveSec=1min
AccuracySec=10s
Unit=bapoto-logparser.service
```

##### Скрин 79 — проверяю файлы и перечитываю настройки

![380](screenshots/380_systemd.png)

```bash
sudo systemd-analyze verify <четыре файла>
sudo systemctl daemon-reload
```

Проверка прошла без сообщений.

##### Скрин 80 — смотрю состояние

![381](screenshots/381_systemd.png)

Все четыре объекта загружены. Службы `static`, таймеры `disabled` и `inactive`: по расписанию `systemd` они пока не запускаются.

##### Скрин 81 — запускаю службу проверки

![382](screenshots/382_systemd.png)

```bash
sudo systemctl start bapoto-healthcheck.service
sudo systemctl status bapoto-healthcheck.service --no-pager
```

Результат `SUCCESS`, `Deactivated successfully`. Состояние `inactive (dead)` для `oneshot` после выполнения нормально.

##### Скрин 82 — запускаю службу парсера

![383](screenshots/383_systemd.png)

`No new valid log records.`, служба завершилась успешно.

##### Скрин 83 — читаю общий журнал

![384](screenshots/384_systemd.png)

```bash
sudo journalctl -u bapoto-healthcheck.service -u bapoto-logparser.service -n 30 --no-pager
```

##### Скрин 84 — ещё раз проверяю таймеры

![385](screenshots/385_systemd.png)

Интервалы соответствуют задуманным: 5 минут и 1 минута. Команды включения таймеров на скриншотах нет, регулярные запуски сейчас выполняет `cron`.

**Результат:** службы работают при ручном запуске, таймеры подготовлены.

---

[⬆ К содержанию](#содержание)

#### Часть I. Сквозная проверка: браузер, журнал, база

##### Скрин 85 — считаю записи до проверки

![386](screenshots/386_systemd.png)

```bash
psql -h 192.168.56.20 -U bapoto_app -d bapoto_stats -c "SELECT COUNT(*) AS total_records FROM public.access_log;"
```

31 запись.

##### Скрин 86 — открываю игру в браузере

![387](screenshots/387_systemd.png)

По адресу `192.168.56.10:8080` открылось главное меню промо-приквела.

##### Скрин 87 — смотрю новые строки журнала

![388](screenshots/388_systemd.png)

Запросы с `192.168.56.1`: страница (`304`), `manifest.json` и `game.zip` (`200`, 45274347 байт), а также локальный запрос `curl`.

##### Скрин 88 — считаю записи после проверки

![389](screenshots/389_systemd.png)

60 записей, на 29 больше. Данные проходят всю цепочку без ручного запуска парсера.

**Результат:** автоматический сбор статистики работает.

---

[⬆ К содержанию](#содержание)

#### Часть J. Проверка восстановления из копии

##### Скрин 89 — выбираю копию

![390](screenshots/390_systemd.png)

Беру последнюю: `bapoto_stats_2026-12-21_15-35-42.dump`.

##### Скрин 90 — проверяю оглавление архива

![391](screenshots/391_systemd.png)

```bash
sudo -u postgres pg_restore --list <файл копии>
```

20 элементов, формат `CUSTOM`.

##### Скрин 91 — создаю тестовую базу

![392](screenshots/392_systemd.png)

```bash
sudo -u postgres createdb bapoto_restore_test
```

Перед этим убедился, что базы с таким именем нет.

##### Скрин 92 — восстанавливаю копию

![393](screenshots/393_systemd.png)

```bash
sudo -u postgres pg_restore --no-owner --no-privileges -d bapoto_restore_test <файл копии>
```

Восстановились таблица `access_log`, три представления и 2 записи. Ключи отключают перенос владельцев и прав, поэтому они здесь не проверяются.

##### Скрин 93 — сравниваю с рабочей базой

![394](screenshots/394_systemd.png)

Представление `v_status_codes` в тестовой базе даёт `200 | 2`. В рабочей базе уже 62 записи — они появились после создания копии, а восстановление рабочую базу не затронуло.

##### Скрин 94 — удаляю тестовую базу

![395](screenshots/395_systemd.png)

```bash
sudo -u postgres dropdb bapoto_restore_test
```

Из двух имён в списке осталась только `bapoto_stats`.

##### Скрин 95 — проверяю правило хранения

![396](screenshots/396_systemd.png)

Копий четыре, а удаляются только начиная с восьмой. Поэтому само удаление старых копий на практике ещё не проверено.

**Результат:** из резервной копии можно восстановить структуру и данные.

---

[⬆ К содержанию](#содержание)

#### Часть K. Проверка `deploy.sh`

##### Скрин 96 — проверяю, что имя релиза свободно

![397](screenshots/397_deploy.png)

```bash
sudo test ! -e /var/www/bapoto/releases/test-deploy-1 && echo "Имя свободно"
```

##### Скрин 97 — проверяю тестовый релиз

![398](screenshots/398_deoloy.png)

В `releases/test-deploy-1` есть `index.html` (6,2 КБ), владелец `deploy`.

##### Скрин 98 — выкладываю тестовый релиз

![399](screenshots/399_deploy.png)

```bash
sudo /usr/local/bin/bapoto/deploy.sh /var/www/bapoto/releases/test-deploy-1
```

Обе проверки пройдены, развёртывание завершено.

##### Скрин 99 — проверяю ссылку `current`

![400](screenshots/400_deploy.png)

Она указывает на `test-deploy-1`. Имя `test-deploy-invalid` свободно.

##### Скрин 100 — проверяю неправильный релиз

![401](screenshots/401_deploy.png)

Для пустого каталога скрипт ответил: `Ошибка: в каталоге релиза отсутствует index.html`. Переключения не было. Это проверка входных данных; откат после неудачного `curl` я отдельно не проверял.

##### Скрин 101 — возвращаю `manual-1`

![402](screenshots/402_deploy.png)

Тем же скриптом вернул рабочий релиз.

##### Скрин 102 — удаляю тестовые релизы

![403](screenshots/403_deploy.png)

```bash
readlink -f /var/www/bapoto/current
sudo rm -rf /var/www/bapoto/releases/test-deploy-1 /var/www/bapoto/releases/test-deploy-invalid
```

Сначала убедился, что `current` указывает на `manual-1`. Остался только он.

**Результат:** выкладка работает, неполный релиз не принимается.

---

[⬆ К содержанию](#содержание)

#### Часть L. Файлы `systemd` в репозитории и снимки машин

##### Скрин 103 — копирую четыре файла

![404](screenshots/404_deploy.png)

Командой `scp` перенёс две службы и два таймера в `infra/systemd/` и проверил список через `ls -lah`.

##### Скрин 104 — делаю снимок `data01`

![405](screenshots/405_final.png)

Имя снимка — `systemd`.

##### Скрин 105 — делаю снимок `web01`

![406](screenshots/406_final.png)

Имя снимка — `systemd`.

**Результат:** файлы служб лежат в репозитории, для машин открыто создание снимков.

---

[⬆ К содержанию](#содержание)

### 4. Возникшие замечания и их решение

| Ситуация | Что я увидел | Как решил |
|---|---|---|
| Парсер не запускался (скриншот 24) | `import: not found` | Сделал shebang первой строкой (скрины 26–28) |
| `/health` нет в журнале (скрин 31) | Новых записей для парсера нет | Это `access_log off`; для проверки запросил `/` |
| Ошибка `find` при копировании (скрин 40) | `Permission denied` для `/home/irbis` | Добавил в скрипт `cd /` (скрины 45–46) |
| Таймеры `systemd` не включены (скрин 80) | `disabled`, `inactive` | Пока задачи выполняет `cron`. При переходе на таймеры нужно `systemctl enable --now` и убрать дублирующие строки `cron` |
| Проверка нескольких файлов `bash -n` (скрин 64) | Проверяется только первый | Нужен цикл `for f in *.sh; do bash -n "$f"; done` |
| Что ещё не проверено | Ночная копия, удаление старых копий, откат после ошибки `curl` | Проверить отдельно |
| Ограничение парсера | При ротации журнала непрочитанный хвост старого файла может потеряться | Учесть при настройке ротации |

---

[⬆ К содержанию](#содержание)

### 5. Итог седьмой части

За 21–22 декабря я:

1. Вынес параметры подключения в `db.env` с правами `600`.
2. Написал и проверил `deploy.sh`, `healthcheck.sh`, `parse_access_log.py` и `backup_bapoto_db.sh`.
3. Настроил `cron` на `web01` и `data01`.
4. Подготовил службы и таймеры `systemd`, службы проверил вручную.
5. Убедился, что запросы из браузера доходят до PostgreSQL.
6. Восстановил резервную копию в отдельной базе.
7. Перенёс скрипты, расписания и файлы `systemd` в репозиторий. Коммит на этих скриншотах не зафиксирован.

[⬆ К содержанию](#содержание)

### 6. Чему я научился

Я научился превращать ручные действия в скрипты с проверками и понятным кодом завершения. На ошибке с shebang я увидел, что важна даже одна пустая строка, а на ошибке `find` — что скрипт должен работать независимо от того, кто и откуда его запускает. Я разобрался, чем отличаются расписание `cron` и пара «служба + таймер» в `systemd`, и где смотреть результат их работы. Также я понял, что резервную копию недостаточно просто создать: её нужно восстановить и проверить.

---



---

[⬆ К содержанию](#содержание) · [← Предыдущий отчёт](report-stage-1-06-postgresql.md) · [Следующий отчёт →](report-stage-1-08-monitoring.md)
