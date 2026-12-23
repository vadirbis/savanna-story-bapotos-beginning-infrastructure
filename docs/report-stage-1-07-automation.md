## Часть 7. Автоматизация: скрипты Bash и Python, резервное копирование, `cron`, `systemd` и проверка выкладки

> **Проект:** Savanna Story: Bapoto's Beginning — DevOps-инфраструктура  
> **Репозиторий:** `vadirbis/savanna-story-bapotos-beginning-infrastructure`  
> **Период выполнения:** 21–22 декабря 2026 года  
> **Инструменты:** Bash, Python 3 (`psycopg2`), PostgreSQL 16 (`psql`, `pg_dump`, `pg_restore`), `cron`, `systemd`, `journalctl`, Nginx, nano, Visual Studio Code, Git Bash (`ssh`, `scp`), Oracle VM VirtualBox  
> **Итог:** я написал скрипты выкладки, проверки здоровья сайта, разбора журнала Nginx и резервного копирования базы, настроил расписание `cron`, создал службы и таймеры `systemd`, проверил восстановление из резервной копии и перенёс скрипты и конфигурации в репозиторий.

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

### 2. Хронология

21 декабря я подготовил `db.env`, написал скрипты и проверил парсер, сделал резервные копии и настроил `cron`. 22 декабря перенёс файлы в репозиторий, создал и проверил службы `systemd`, проверил поступление записей в базу, восстановление из копии и скрипт выкладки, после чего сделал снимки машин.

---

### 3. Подробный ход работы

#### Часть A. Зависимости и параметры подключения

##### 302 · `302_python.png` — устанавливаю `psycopg2`

![302](screenshots/302_python.png)

```bash
sudo apt install -y python3-psycopg2
```

На `web01` я ставлю библиотеку, через которую Python подключается к PostgreSQL.

##### 303 · `303_python.png` — создаю каталог настроек

![303](screenshots/303_python.png)

```bash
sudo install -d -m 755 /etc/bapoto
```

Команда `install -d` создаёт каталог и сразу задаёт ему права.

##### 304 · `304_python.png` — открываю `db.env`

![304](screenshots/304_python.png)

```bash
sudo nano /etc/bapoto/db.env
```

Параметры подключения я храню отдельно от кода.

##### 305 · `305_python.png` — заполняю параметры

![305](screenshots/305_python.png)

```text
DB_HOST=192.168.56.20
DB_PORT=5432
DB_NAME=bapoto_stats
DB_USER=bapoto_app
DB_PASSWORD=
```

Пароль на скриншоте не показан: поле `DB_PASSWORD` пустое на момент снимка. Настоящее значение в отчёт и репозиторий не попадает.

##### 306 · `306_python.png` — закрываю доступ к файлу

![306](screenshots/306_python.png)

```bash
sudo chmod 600 /etc/bapoto/db.env
```

Читать и менять файл может только владелец.

##### 307 · `307_python.png` — проверяю права

![307](screenshots/307_python.png)

```bash
ls -l /etc/bapoto/db.env
```

Права `-rw-------`, владелец `root:root`, размер 103 байта.

##### 308 · `308_python.png` — проверяю подключение через `db.env`

![308](screenshots/308_python.png)

```bash
sudo bash -c 'set -a; source /etc/bapoto/db.env; set +a; PGPASSWORD="$DB_PASSWORD" psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" -c "SELECT current_database(), current_user;"'
```

`set -a` экспортирует переменные из файла. Ответ: база `bapoto_stats`, роль `bapoto_app`.

**Результат:** параметры подключения защищены и работают.

---

#### Часть B. Скрипт выкладки `deploy.sh`

##### 309 · `309_python.png` — создаю каталог для скриптов

![309](screenshots/309_python.png)

```bash
sudo install -d -m 755 /usr/local/bin/bapoto
```

##### 310 · `310_python.png` — проверяю каталог

![310](screenshots/310_python.png)

```bash
ls -ld /usr/local/bin/bapoto
```

Права `drwxr-xr-x`, владелец `root`.

##### 311 · `311_python.png` — открываю `deploy.sh`

![311](screenshots/311_python.png)

```bash
sudo nano /usr/local/bin/bapoto/deploy.sh
```

##### 312 · `312_python.png` — начало скрипта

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

##### 313 · `313_python.png` — переключение релиза и откат

![313](screenshots/313_python.png)

```bash
ln -s "$RELEASE_DIR" "$TMP_LINK"
mv -Tf "$TMP_LINK" "$CURRENT_LINK"
```

Ссылка `current` заменяется одной операцией `mv`, поэтому сайт не остаётся без неё. Затем `curl` проверяет `/health` и главную страницу. При ошибке скрипт возвращает предыдущий релиз и завершается с кодом 1.

##### 314 · `314_python.png` — проверяю синтаксис и выдаю права

![314](screenshots/314_python.png)

```bash
sudo bash -n /usr/local/bin/bapoto/deploy.sh
sudo chmod 755 /usr/local/bin/bapoto/deploy.sh
ls -l /usr/local/bin/bapoto/deploy.sh
```

`bash -n` проверяет синтаксис без выполнения. Ошибок нет, права `-rwxr-xr-x`.

**Результат:** скрипт выкладки готов; его работу я проверил в Части K.

---

#### Часть C. Скрипт `healthcheck.sh`

##### 315 · `315_python.png` — открываю файл

![315](screenshots/315_python.png)

```bash
sudo nano /usr/local/bin/bapoto/healthcheck.sh
```

##### 316 · `316_python.png` — пишу четыре проверки

![316](screenshots/316_python.png)

Скрипт проверяет: 1) активна ли служба Nginx; 2) отвечает ли `/health`; 3) отвечает ли главная страница; 4) свободно ли не меньше 1024 МБ на диске. Ошибки он считает в переменной `ERRORS` и завершается кодом 0 или 1. Здесь стоит `set -u` без `-e`, чтобы после первой неудачи выполнялись остальные проверки.

##### 317 · `317_python.png` — проверяю синтаксис и права

![317](screenshots/317_python.png)

```bash
sudo bash -n /usr/local/bin/bapoto/healthcheck.sh
sudo chmod 755 /usr/local/bin/bapoto/healthcheck.sh
ls -l /usr/local/bin/bapoto/
```

В каталоге два исполняемых файла: `deploy.sh` и `healthcheck.sh`.

##### 318 · `318_python.png` — запускаю проверку

![318](screenshots/318_python.png)

```bash
sudo /usr/local/bin/bapoto/healthcheck.sh
```

Все четыре пункта `OK`, свободно 5858 МБ, итог `SUCCESS: All checks passed`.

**Результат:** проверка здоровья сайта работает.

---

#### Часть D. Парсер журнала `parse_access_log.py`

##### 319 · `319_python.png` — смотрю журнал и таблицу

![319](screenshots/319_python.png)

В `/var/log/nginx/bapoto_access.log` есть строка запроса `GET /` со статусом 200. Командой `\d access_log` я проверил столбцы и индексы таблицы, чтобы парсер записывал подходящие значения.

##### 320 · `320_python.png` — открываю файл парсера

![320](screenshots/320_python.png)

```bash
sudo nano /usr/local/bin/bapoto/parse_access_log.py
```

##### 321 · `321_python.png` — настройки и чтение конфигурации

![321](screenshots/321_python.png)

Заданы пути к журналу, `db.env` и файлу состояния `/var/lib/bapoto/access_log.state`. Регулярное выражение выделяет IP, время, метод, путь, статус, размер и `User-Agent`. Функции читают параметры базы и сохраняют состояние через временный файл и `os.replace`.

##### 322 · `322_python.png` — разбор строки и позиция чтения

![322](screenshots/322_python.png)

`parse_line` превращает строку в кортеж для вставки. `main` сравнивает inode и размер файла: если журнал заменён или урезан, чтение начинается сначала. Незавершённая строка не обрабатывается.

##### 323 · `323_python.png` — запись в базу

![323](screenshots/323_python.png)

Записи добавляются запросом `INSERT` с параметрами `%s`, поэтому данные из журнала не подставляются в текст SQL напрямую. Позиция сохраняется только после успешной транзакции.

##### 324 · `324_python.png` — компилирую и выдаю права

![324](screenshots/324_python.png)

```bash
sudo python3 -m py_compile /usr/local/bin/bapoto/parse_access_log.py
sudo chmod 755 /usr/local/bin/bapoto/parse_access_log.py
ls -l /usr/local/bin/bapoto/
```

Синтаксических ошибок нет. Появился каталог `__pycache__`.

##### 325 · `325_python.png` — первый запуск завершается ошибкой

![325](screenshots/325_python.png)

```text
parse_access_log.py: 4: import: not found
...
parse_access_log.py: 16: Syntax error: "(" unexpected
```

Вывод `head -n 5` показал причину: первая строка пустая, а `#!/usr/bin/env python3` стоит второй. Shebang работает только в первой строке, поэтому файл выполнялся как shell-скрипт.

##### 326 · `326_python.png` — вижу пустое начало файла

![326](screenshots/326_python.png)

В nano перед импортами пустые строки.

##### 327 · `327_python.png` — переношу shebang на первую строку

![327](screenshots/327_python.png)

```python
#!/usr/bin/env python3
```

##### 328 · `328_python.png` — проверяю первую строку

![328](screenshots/328_python.png)

```bash
sudo head -n 1 /usr/local/bin/bapoto/parse_access_log.py
```

Первая строка теперь правильная.

##### 329 · `329_python.png` — запускаю парсер и читаю базу

![329](screenshots/329_python.png)

Ответ `Imported 1 log record(s).` В таблице строка `id = 2`: `GET /`, статус 200, 6331 байт, `curl/8.5.0`. Номер 1 достался тестовой строке из Части 6.

##### 330 · `330_python.png` — смотрю файл состояния

![330](screenshots/330_python.png)

```json
{"inode": 266186, "offset": 86}
```

Парсер запомнил, что прочитал 86 байт этого файла.

##### 331 · `331_python.png` — повторный запуск

![331](screenshots/331_python.png)

`No new valid log records.` Одна и та же строка не записывается дважды.

##### 332 · `332_python.png` — разбираюсь с `/health`

![332](screenshots/332_python.png)

Запрос `/health` вернул `ok`, но в журнале не появился. В конфигурации Nginx для этого адреса стоит `access_log off`. Поэтому для проверки я запросил главную страницу и получил `HTTP 200`.

##### 333 · `333_python.png` — вижу новую строку в журнале

![333](screenshots/333_python.png)

Теперь в журнале две записи: за 14:38:10 и 15:10:14.

##### 334 · `334_python.png` — импортирую новую запись

![334](screenshots/334_python.png)

Парсер добавил ровно одну строку (`id = 3`), всего в таблице две.

##### 335 · `335_python.png` — ещё раз проверяю повтор

![335](screenshots/335_python.png)

Снова `No new valid log records.`

**Результат:** парсер переносит в базу только новые строки журнала.

---

#### Часть E. Резервное копирование на `data01`

##### 336 · `336_python.png` — создаю каталог копий

![336](screenshots/336_python.png)

```bash
hostname
pg_dump --version
sudo install -d -o postgres -g postgres -m 750 /var/backups/bapoto
ls -ld /var/backups/bapoto
```

`pg_dump` версии 16.16, каталог принадлежит `postgres`, права `750`.

##### 337 · `337_python.png` — открываю новый скрипт

![337](screenshots/337_python.png)

```bash
sudo nano /usr/local/bin/backup_bapoto_db.sh
```

##### 338 · `338_python.png` — пишу скрипт

![338](screenshots/338_python.png)

```bash
pg_dump -Fc -d "$DB_NAME" -f "$BACKUP_FILE"
find "$BACKUP_DIR" -maxdepth 1 -type f -name "${DB_NAME}_*.dump" \
    -printf '%T@ %p\n' | sort -nr | tail -n +8 | cut -d' ' -f2-
```

Скрипт делает копию в custom-формате (`-Fc`), удаляет неудачный или пустой файл, ставит права `600`, оставляет 7 последних копий и пишет `backup.log`.

##### 339 · `339_python.png` — проверяю синтаксис и права

![339](screenshots/339_python.png)

```bash
sudo bash -n /usr/local/bin/backup_bapoto_db.sh
sudo chmod 750 /usr/local/bin/backup_bapoto_db.sh
```

Владелец пока `root:root`, поэтому `postgres` запустить файл не сможет.

##### 340 · `340_python.png` — меняю владельца

![340](screenshots/340_python.png)

```bash
sudo chown postgres:postgres /usr/local/bin/backup_bapoto_db.sh
```

##### 341 · `341_python.png` — первый запуск

![341](screenshots/341_python.png)

Копия `..._15-22-51.dump` (5,4 КБ) создана, но появилась ошибка `find: Failed to restore initial working directory: /home/irbis: Permission denied`, а строки `SUCCESS` нет. Пользователь `postgres` не имеет доступа к домашнему каталогу `irbis`, и из-за `set -e` скрипт прервался на `find`.

##### 342 · `342_python.png` — проверяю причину из `/tmp`

![342](screenshots/342_python.png)

```bash
cd /tmp
sudo -u postgres /usr/local/bin/backup_bapoto_db.sh
```

Из доступного каталога скрипт доходит до `SUCCESS`.

##### 343 · `343_python.png` — смотрю содержимое копии

![343](screenshots/343_python.png)

```bash
sudo -u postgres pg_restore --list /var/backups/bapoto/bapoto_stats_2026-12-21_15-24-56.dump
```

В архиве таблица с данными, последовательность, три представления, индексы, ограничение и права.

##### 344 · `344_python.png` — добавляю переход в `/tmp`

![344](screenshots/344_python.png)

В начало скрипта добавил `cd /tmp`, чтобы он не зависел от того, откуда его запускают.

##### 345 · `345_python.png` — проверяю запуск

![345](screenshots/345_python.png)

Копия `..._15-30-18.dump` создана, `SUCCESS` записан.

##### 346 · `346_python.png` — заменяю каталог на `/`

![346](screenshots/346_python.png)

```bash
cd /
```

Корень доступен на чтение всем пользователям, это мой окончательный вариант.

##### 347 · `347_python.png` — проверяю итоговый вариант

![347](screenshots/347_python.png)

Синтаксис без ошибок, создана копия `..._15-35-42.dump`.

##### 348 · `348_python.png` — проверяю копии и журнал

![348](screenshots/348_python.png)

В каталоге четыре копии с правами `600` и `backup.log`. Для запуска 15:22 есть только `Starting`, для трёх следующих — ещё и `SUCCESS`.

**Результат:** копии создаются, а скрипт не зависит от текущего каталога.

---

#### Часть F. Расписание `cron`

##### 349 · `349_python.png` — открываю `crontab` пользователя `postgres`

![349](screenshots/349_python.png)

На `data01` пока только комментарии.

##### 350 · `350_python.png` — добавляю ночную копию

![350](screenshots/350_python.png)

```text
0 2 * * * /usr/local/bin/backup_bapoto_db.sh >> /var/backups/bapoto/cron.log 2>&1
```

Запуск каждый день в 02:00; вывод и ошибки идут в `cron.log`.

##### 351 · `351_cron.png` — проверяю расписание и службу

![351](screenshots/351_cron.png)

`sudo crontab -u postgres -l` показывает задание, служба `cron` — `active (running)` и `enabled`.

##### 352 · `352_python.png` — проверяю время сервера

![352](screenshots/352_python.png)

`timedatectl`: часовой пояс `Etc/UTC`, время синхронизировано. Значит, 02:00 — это 02:00 UTC.

##### 353 · `353_cron.png` — проверяю `cron` на `web01`

![353](screenshots/353_cron.png)

Служба активна и включена в автозапуск.

##### 354 · `354_cron.png` — открываю `crontab` пользователя `root`

![354](screenshots/354_cron.png)

На `web01` заданий ещё нет.

##### 355 · `355_cron.png` — добавляю два задания

![355](screenshots/355_cron.png)

```text
* * * * * /usr/local/bin/bapoto/parse_access_log.py >> /var/log/bapoto-parser.log 2>&1
*/5 * * * * /usr/local/bin/bapoto/healthcheck.sh >> /var/log/bapoto-healthcheck.log 2>&1
```

Парсер запускается каждую минуту, проверка сайта — каждые пять минут.

##### 356 · `356_cron.png` — проверяю расписание

![356](screenshots/356_cron.png)

```bash
sudo crontab -l
```

##### 357 · `357_cron.png` — читаю журнал парсера

![357](screenshots/357_cron.png)

Три записи `No new valid log records.` — `cron` запускает парсер.

##### 358 · `358_cron.png` — читаю журнал проверки

![358](screenshots/358_cron.png)

Последняя проверка завершилась `SUCCESS`, свободно 5887 МБ.

**Результат:** задания на `web01` выполняются. Ночной запуск копии в 02:00 на этих скриншотах ещё не подтверждён.

---

#### Часть G. Перенос скриптов и расписаний в репозиторий

##### 359 · `359_cron.png` — проверяю каталог `infra/`

![359](screenshots/359_cron.png)

Есть каталоги `cron`, `scripts`, `systemd` и остальные.

##### 360 · `360_cron.png` — копирую `deploy.sh`

![360](screenshots/360_cron.png)

```bash
scp -F /c/Projects/ssh/config web01-deploy:/usr/local/bin/bapoto/deploy.sh scripts/bash/deploy.sh
```

Git Bash снова не смог сохранить отпечаток в `~/.ssh`, но файл скопирован.

##### 361 · `361_cron.png` — копирую `healthcheck.sh`

![361](screenshots/361_cron.png)

```bash
scp -F /c/Projects/ssh/config web01-deploy:/usr/local/bin/bapoto/healthcheck.sh scripts/bash/healthcheck.sh
```

##### 362 · `362_cron.png` — копирую парсер

![362](screenshots/362_cron.png)

```bash
scp -F /c/Projects/ssh/config web01-deploy:/usr/local/bin/bapoto/parse_access_log.py scripts/python/parse_access_log.py
```

##### 363 · `363_cron.png` — вывожу скрипт копирования

![363](screenshots/363_cron.png)

```bash
sudo cat /usr/local/bin/backup_bapoto_db.sh
```

Он принадлежит `postgres` с правами `750`, поэтому переношу его через вывод `cat`.

##### 364 · `364_cron.png` — сохраняю его в VS Code

![364](screenshots/364_cron.png)

Файл `infra/scripts/bash/backup_bapoto_db.sh`. На снимке вкладка ещё не сохранена (точка рядом с именем).

##### 365 · `365_cron.png` — проверяю синтаксис локально

![365](screenshots/365_cron.png)

```bash
bash -n deploy.sh healthcheck.sh backup_bapoto_db.sh && echo "All Bash scripts: syntax OK"
cd ../python
python -m py_compile parse_access_log.py
```

Ошибок не выведено. Замечу, что `bash -n` с несколькими именами проверяет только первый файл, остальные передаются ему как аргументы. Для полной проверки нужен цикл по файлам.

##### 366 · `366_cron.png` — вывожу `crontab` `web01`

![366](screenshots/366_cron.png)

```bash
ssh -t -F /c/Projects/ssh/config web01 "sudo crontab -l"
```

##### 367 · `367_cron.png` — сохраняю задания `web01`

![367](screenshots/367_cron.png)

В файл `cron/web01-root.crontab` вписал две рабочие строки без комментариев.

##### 368 · `368_cron.png` — команда открытия файла

![368](screenshots/368_cron.png)

```bash
nano cron/web01-root.crontab
```

##### 369 · `369_cron.png` — вывожу `crontab` `data01`

![369](screenshots/369_cron.png)

```bash
ssh -t -F /c/Projects/ssh/config data01 "sudo crontab -u postgres -l"
```

##### 370 · `370_cron.png` — сохраняю задание `data01`

![370](screenshots/370_cron.png)

Файл `cron/data01-postgres.crontab`.

##### 371 · `371_cron.png` — проверяю файл

![371](screenshots/371_cron.png)

```bash
cat cron/data01-postgres.crontab
```

Строка совпадает с расписанием на сервере.

**Результат:** скрипты и расписания перенесены в `infra/`.

---

#### Часть H. Службы и таймеры `systemd`

##### 372 · `372_systemd.png` — открываю службу проверки

![372](screenshots/372_systemd.png)

```bash
sudo nano /etc/systemd/system/bapoto-healthcheck.service
```

##### 373 · `373_systemd.png` — описываю службу проверки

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

##### 374 · `374_systemd.png` — открываю таймер проверки

![374](screenshots/374_systemd.png)

```bash
sudo nano /etc/systemd/system/bapoto-healthcheck.timer
```

##### 375 · `375_systemd.png` — описываю таймер проверки

![375](screenshots/375_systemd.png)

```ini
OnBootSec=2min
OnUnitActiveSec=5min
AccuracySec=1min
Unit=bapoto-healthcheck.service
```

Первый запуск через 2 минуты после загрузки, затем каждые 5 минут.

##### 376 · `376_systemd.png` — открываю службу парсера

![376](screenshots/376_systemd.png)

```bash
sudo nano /etc/systemd/system/bapoto-logparser.service
```

##### 377 · `377_systemd.png` — описываю службу парсера

![377](screenshots/377_systemd.png)

```ini
EnvironmentFile=/etc/bapoto/db.env
ExecStart=/usr/bin/python3 /usr/local/bin/bapoto/parse_access_log.py
```

`After=postgresql.service` здесь ни на что не влияет: сервер базы находится на другой машине, `data01`.

##### 378 · `378_systemd.png` — открываю таймер парсера

![378](screenshots/378_systemd.png)

```bash
sudo nano /etc/systemd/system/bapoto-logparser.timer
```

##### 379 · `379_systemd.png` — описываю таймер парсера

![379](screenshots/379_systemd.png)

```ini
OnBootSec=1min
OnUnitActiveSec=1min
AccuracySec=10s
Unit=bapoto-logparser.service
```

##### 380 · `380_systemd.png` — проверяю файлы и перечитываю настройки

![380](screenshots/380_systemd.png)

```bash
sudo systemd-analyze verify <четыре файла>
sudo systemctl daemon-reload
```

Проверка прошла без сообщений.

##### 381 · `381_systemd.png` — смотрю состояние

![381](screenshots/381_systemd.png)

Все четыре объекта загружены. Службы `static`, таймеры `disabled` и `inactive`: по расписанию `systemd` они пока не запускаются.

##### 382 · `382_systemd.png` — запускаю службу проверки

![382](screenshots/382_systemd.png)

```bash
sudo systemctl start bapoto-healthcheck.service
sudo systemctl status bapoto-healthcheck.service --no-pager
```

Результат `SUCCESS`, `Deactivated successfully`. Состояние `inactive (dead)` для `oneshot` после выполнения нормально.

##### 383 · `383_systemd.png` — запускаю службу парсера

![383](screenshots/383_systemd.png)

`No new valid log records.`, служба завершилась успешно.

##### 384 · `384_systemd.png` — читаю общий журнал

![384](screenshots/384_systemd.png)

```bash
sudo journalctl -u bapoto-healthcheck.service -u bapoto-logparser.service -n 30 --no-pager
```

##### 385 · `385_systemd.png` — ещё раз проверяю таймеры

![385](screenshots/385_systemd.png)

Интервалы соответствуют задуманным: 5 минут и 1 минута. Команды включения таймеров на скриншотах нет, регулярные запуски сейчас выполняет `cron`.

**Результат:** службы работают при ручном запуске, таймеры подготовлены.

---

#### Часть I. Сквозная проверка: браузер, журнал, база

##### 386 · `386_systemd.png` — считаю записи до проверки

![386](screenshots/386_systemd.png)

```bash
psql -h 192.168.56.20 -U bapoto_app -d bapoto_stats -c "SELECT COUNT(*) AS total_records FROM public.access_log;"
```

31 запись.

##### 387 · `387_systemd.png` — открываю игру в браузере

![387](screenshots/387_systemd.png)

По адресу `192.168.56.10:8080` открылось главное меню промо-приквела.

##### 388 · `388_systemd.png` — смотрю новые строки журнала

![388](screenshots/388_systemd.png)

Запросы с `192.168.56.1`: страница (`304`), `manifest.json` и `game.zip` (`200`, 45274347 байт), а также локальный запрос `curl`.

##### 389 · `389_systemd.png` — считаю записи после проверки

![389](screenshots/389_systemd.png)

60 записей, на 29 больше. Данные проходят всю цепочку без ручного запуска парсера.

**Результат:** автоматический сбор статистики работает.

---

#### Часть J. Проверка восстановления из копии

##### 390 · `390_systemd.png` — выбираю копию

![390](screenshots/390_systemd.png)

Беру последнюю: `bapoto_stats_2026-12-21_15-35-42.dump`.

##### 391 · `391_systemd.png` — проверяю оглавление архива

![391](screenshots/391_systemd.png)

```bash
sudo -u postgres pg_restore --list <файл копии>
```

20 элементов, формат `CUSTOM`.

##### 392 · `392_systemd.png` — создаю тестовую базу

![392](screenshots/392_systemd.png)

```bash
sudo -u postgres createdb bapoto_restore_test
```

Перед этим убедился, что базы с таким именем нет.

##### 393 · `393_systemd.png` — восстанавливаю копию

![393](screenshots/393_systemd.png)

```bash
sudo -u postgres pg_restore --no-owner --no-privileges -d bapoto_restore_test <файл копии>
```

Восстановились таблица `access_log`, три представления и 2 записи. Ключи отключают перенос владельцев и прав, поэтому они здесь не проверяются.

##### 394 · `394_systemd.png` — сравниваю с рабочей базой

![394](screenshots/394_systemd.png)

Представление `v_status_codes` в тестовой базе даёт `200 | 2`. В рабочей базе уже 62 записи — они появились после создания копии, а восстановление рабочую базу не затронуло.

##### 395 · `395_systemd.png` — удаляю тестовую базу

![395](screenshots/395_systemd.png)

```bash
sudo -u postgres dropdb bapoto_restore_test
```

Из двух имён в списке осталась только `bapoto_stats`.

##### 396 · `396_systemd.png` — проверяю правило хранения

![396](screenshots/396_systemd.png)

Копий четыре, а удаляются только начиная с восьмой. Поэтому само удаление старых копий на практике ещё не проверено.

**Результат:** из резервной копии можно восстановить структуру и данные.

---

#### Часть K. Проверка `deploy.sh`

##### 397 · `397_deploy.png` — проверяю, что имя релиза свободно

![397](screenshots/397_deploy.png)

```bash
sudo test ! -e /var/www/bapoto/releases/test-deploy-1 && echo "Имя свободно"
```

##### 398 · `398_deoloy.png` — проверяю тестовый релиз

![398](screenshots/398_deoloy.png)

В `releases/test-deploy-1` есть `index.html` (6,2 КБ), владелец `deploy`.

##### 399 · `399_deploy.png` — выкладываю тестовый релиз

![399](screenshots/399_deploy.png)

```bash
sudo /usr/local/bin/bapoto/deploy.sh /var/www/bapoto/releases/test-deploy-1
```

Обе проверки пройдены, развёртывание завершено.

##### 400 · `400_deploy.png` — проверяю ссылку `current`

![400](screenshots/400_deploy.png)

Она указывает на `test-deploy-1`. Имя `test-deploy-invalid` свободно.

##### 401 · `401_deploy.png` — проверяю неправильный релиз

![401](screenshots/401_deploy.png)

Для пустого каталога скрипт ответил: `Ошибка: в каталоге релиза отсутствует index.html`. Переключения не было. Это проверка входных данных; откат после неудачного `curl` я отдельно не проверял.

##### 402 · `402_deploy.png` — возвращаю `manual-1`

![402](screenshots/402_deploy.png)

Тем же скриптом вернул рабочий релиз.

##### 403 · `403_deploy.png` — удаляю тестовые релизы

![403](screenshots/403_deploy.png)

```bash
readlink -f /var/www/bapoto/current
sudo rm -rf /var/www/bapoto/releases/test-deploy-1 /var/www/bapoto/releases/test-deploy-invalid
```

Сначала убедился, что `current` указывает на `manual-1`. Остался только он.

**Результат:** выкладка работает, неполный релиз не принимается.

---

#### Часть L. Файлы `systemd` в репозитории и снимки машин

##### 404 · `404_deploy.png` — копирую четыре файла

![404](screenshots/404_deploy.png)

Командой `scp` перенёс две службы и два таймера в `infra/systemd/` и проверил список через `ls -lah`.

##### 405 · `405_final.png` — делаю снимок `data01`

![405](screenshots/405_final.png)

Имя снимка — `systemd`.

##### 406 · `406_final.png` — делаю снимок `web01`

![406](screenshots/406_final.png)

Имя снимка — `systemd`.

**Результат:** файлы служб лежат в репозитории, для машин открыто создание снимков.

---

### 4. Возникшие замечания и их решение

| Ситуация | Что я увидел | Как решил |
|---|---|---|
| Парсер не запускался (скриншот 325) | `import: not found` | Сделал shebang первой строкой (327–329) |
| `/health` нет в журнале (332) | Новых записей для парсера нет | Это `access_log off`; для проверки запросил `/` |
| Ошибка `find` при копировании (341) | `Permission denied` для `/home/irbis` | Добавил в скрипт `cd /` (346–347) |
| Таймеры `systemd` не включены (381) | `disabled`, `inactive` | Пока задачи выполняет `cron`. При переходе на таймеры нужно `systemctl enable --now` и убрать дублирующие строки `cron` |
| Проверка нескольких файлов `bash -n` (365) | Проверяется только первый | Нужен цикл `for f in *.sh; do bash -n "$f"; done` |
| Что ещё не проверено | Ночная копия, удаление старых копий, откат после ошибки `curl` | Проверить отдельно |
| Ограничение парсера | При ротации журнала непрочитанный хвост старого файла может потеряться | Учесть при настройке ротации |

---

### 5. Итог седьмой части

За 21–22 декабря я:

1. Вынес параметры подключения в `db.env` с правами `600`.
2. Написал и проверил `deploy.sh`, `healthcheck.sh`, `parse_access_log.py` и `backup_bapoto_db.sh`.
3. Настроил `cron` на `web01` и `data01`.
4. Подготовил службы и таймеры `systemd`, службы проверил вручную.
5. Убедился, что запросы из браузера доходят до PostgreSQL.
6. Восстановил резервную копию в отдельной базе.
7. Перенёс скрипты, расписания и файлы `systemd` в репозиторий. Коммит на этих скриншотах не зафиксирован.

### 6. Чему я научился

Я научился превращать ручные действия в скрипты с проверками и понятным кодом завершения. На ошибке с shebang я увидел, что важна даже одна пустая строка, а на ошибке `find` — что скрипт должен работать независимо от того, кто и откуда его запускает. Я разобрался, чем отличаются расписание `cron` и пара «служба + таймер» в `systemd`, и где смотреть результат их работы. Также я понял, что резервную копию недостаточно просто создать: её нужно восстановить и проверить.

---

