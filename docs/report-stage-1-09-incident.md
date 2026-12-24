## Часть 9. Четыре инцидента по концовкам игры: диагностика, безопасность, ресурсы и восстановление

> **Проект:** Savanna Story: Bapoto's Beginning — DevOps-инфраструктура  
> **Репозиторий:** `vadirbis/savanna-story-bapotos-beginning-infrastructure`  
> **Период выполнения:** 24 декабря 2026 года  
> **Инструменты:** `systemctl`, `curl`, `tail`, `ufw`, `sshd`, `sudo`, `ss`, `psql`, `df`, `free`, `uptime`, `du`, `cron`, `journalctl`, `stat`, `pg_restore`, Prometheus, Grafana  
> **Итог:** я разобрал четыре сценария по концовкам игры: проверил отклик сайта и журнал, провёл аудит доступов, осмотрел ресурсы и расписание копий, восстановил резервную копию в тестовую базу. При этом выяснил, что после 21 декабря новые копии не создавались.

### 1. Что я сделал на этом этапе

Финальную часть я выполнил не так, как планировал: вместо того чтобы намеренно ломать стенд, я прошёл по каждому сценарию как по проверке работающей системы. Единственная искусственная ошибка — запрос несуществующей страницы (`404`).

| Инцидент | Концовка игры | Что я проверил |
|---|---|---|
| 1 | «Инцидент без диагностики» | Служба Nginx, ответы сайта, журнал доступа |
| 2 | «Нарушение безопасности» | `ufw`, `sshd`, права `deploy`, доступ и роли PostgreSQL |
| 3 | «Исчерпание ресурсов» | Диск, память, нагрузка, резервные копии, `cron` |
| 4 | «Стабильность и ответственность» | Службы, мониторинг, восстановление из копии |

---

### 2. Хронология

Всю работу я выполнял 24 декабря 2026 года. Сначала проверил сайт на `web01`, затем доступы на обеих машинах, после этого ресурсы и копии на `data01`. В конце проверил службы мониторинга и восстановил базу из копии.

---

### 3. Подробный ход работы

#### Инцидент 1. Инцидент без диагностики (`web01`)

##### 496 · `496_incident.png` — проверяю, работает ли Nginx

![496](screenshots/496_incident.png)

```bash
systemctl is-active nginx
```

Служба в состоянии **active**. Начинаю с этого, чтобы ничего не перезапускать вслепую.

##### 497 · `497_incident.png` — проверяю ответ сайта

![497](screenshots/497_incident.png)

```bash
curl -I http://127.0.0.1:8080/
```

Сайт отвечает `200 OK`. Ключ `-I` запрашивает только заголовки: видно сервер `nginx/1.24.0`, размер страницы `6331` байт и дату её изменения — 17 декабря.

##### 498 · `498_incident.png` — вызываю ошибку 404

![498](screenshots/498_incident.png)

```bash
curl -i http://127.0.0.1:8080/incident-test-404
```

Запросил несуществующий адрес и получил `404 Not Found`. Это значит, что Nginx работает, а не найден только конкретный путь. Ключ `-i` показывает и заголовки, и тело ответа.

##### 499 · `499_incident.png` — нахожу запросы в журнале и проверяю сайт ещё раз

![499](screenshots/499_incident.png)

```bash
sudo tail -n 10 /var/log/nginx/bapoto_access.log
curl -s -o /dev/null -w "HTTP status: %{http_code}\n" http://127.0.0.1:8080/
```

В журнале видны три моих запроса: `GET /` — `200`, `HEAD /` — `200`, `GET /incident-test-404` — `404`. Повторная проверка снова вернула `200`: сайт не пострадал.

**Результат:** порядок диагностики такой: состояние службы → ответ сайта → журнал. Перезапуск и `kill -9` не понадобились.

---

#### Инцидент 2. Нарушение безопасности

##### 500 · `500_incident_2.png` — проверяю файервол `web01`

![500](screenshots/500_incident_2.png)

```bash
sudo ufw status verbose
```

Входящие по умолчанию запрещены (`deny`). Порты `22`, `8080`, `8081` открыты только для сети `192.168.56.0/24`, а `9100` — только для `data01` (`192.168.56.20`).

##### 501 · `501_incident_2.png` — проверяю SSH и права `deploy`

![501](screenshots/501_incident_2.png)

```bash
sudo sshd -T | grep -E '^(permitrootlogin|passwordauthentication|kbdinteractiveauthentication|pubkeyauthentication) '
sudo -l -U deploy
```

Действующие настройки `sshd`: вход под `root` запрещён, вход по паролю и `keyboard-interactive` отключён, разрешены ключи. Пользователь `deploy` через `sudo` без пароля может выполнить только две команды: `nginx -t` и `systemctl reload nginx`. Это принцип минимальных привилегий.

##### 502 · `502_incident_2.png` — проверяю, откуда доступна база (`data01`)

![502](screenshots/502_incident_2.png)

```bash
sudo ss -lntp | grep ':5432'
sudo -u postgres psql -c "SHOW hba_file;"
sudo grep -nEv '^[[:space:]]*(#|$)' /etc/postgresql/16/main/pg_hba.conf
```

PostgreSQL слушает только `127.0.0.1` и `192.168.56.20`, а не все адреса. В `pg_hba.conf` единственное удалённое правило: роль `bapoto_app`, база `bapoto_stats`, адрес `192.168.56.10/32`, пароль по `scram-sha-256`.

##### 503 · `503_incident_2.png` — проверяю роли и права

![503](screenshots/503_incident_2.png)

```bash
sudo -u postgres psql -d bapoto_stats -c "\du"
sudo -u postgres psql -d bapoto_stats -c "\dp"
```

У `bapoto_app` и `grafana_ro` нет особых атрибутов, суперпользователь только `postgres`. На таблицу и три представления `grafana_ro` имеет лишь `r` (чтение), поэтому изменить данные из Grafana этой ролью нельзя.

##### 504 · `504_incident_2.png` — проверяю файервол `data01`

![504](screenshots/504_incident_2.png)

```bash
sudo ufw status verbose
```

SSH открыт для сети `192.168.56.0/24`, PostgreSQL (`5432`) — только для `web01`, Prometheus (`9090`) и Grafana (`3000`) — только для моего компьютера (`192.168.56.1`).

**Результат:** в проверенных настройках лишних доступов я не нашёл. Grafana и Prometheus по-прежнему работают по HTTP.

---

#### Инцидент 3. Исчерпание ресурсов (`data01`)

##### 505 · `505_incident_3.png` — смотрю диск и память

![505](screenshots/505_incident_3.png)

```bash
df -h
free -h
```

Корневой раздел занят на `70%` (`7.5G` из `12G`, свободно `3.3G`). Из `1.9Gi` памяти доступно `1.3Gi`, `swap` почти не используется. Нехватки сейчас нет, но за диском нужно следить.

##### 506 · `506_incident_3.png` — проверяю нагрузку и каталог копий

![506](screenshots/506_incident_3.png)

```bash
uptime
sudo du -sh /var/backups/*
sudo ls -lah /var/backups/bapoto/
```

Нагрузка низкая (`0.38, 0.19, 0.20`), машина работает 37 минут. Каталог `bapoto` занимает всего `40K`. В нём четыре дампа по `5.4K`, и **все от 21 декабря**. Файла `cron.log` в каталоге нет.

##### 507 · `507_incident_3.png` — читаю журнал копирования

![507](screenshots/507_incident_3.png)

```bash
sudo cat /var/backups/bapoto/backup.log
```

Четыре запуска 21 декабря, строк `SUCCESS` — три. У запуска в `15:22:51` записи об успехе нет, хотя файл дампа создан. Более поздние запуски завершились успешно. Записей за 22–24 декабря нет.

##### 508 · `508_incident_3.png` — ищу расписание копирования

![508](screenshots/508_incident_3.png)

```bash
systemctl list-timers --all
sudo crontab -l
sudo ls -lah /etc/cron.d/
sudo crontab -u postgres -l
```

Среди 22 таймеров `systemd` задачи копирования нет, у `root` нет своего `crontab`, в `/etc/cron.d/` только системные файлы. Задача есть в `crontab` пользователя `postgres`: каждый день в `02:00`.

##### 509 · `509_incident_3.png` — проверяю скрипт и журнал `cron`

![509](screenshots/509_incident_3.png)

```bash
sudo stat /usr/local/bin/backup_bapoto_db.sh
sudo journalctl -u cron --since "2026-12-21 00:00:00" --no-pager
```

Скрипт принадлежит `postgres`, права `750`, то есть владелец может его запускать. `cron` запускался 21 декабря; в видимой части журнала только системные задачи `root`, и она заканчивается раньше, чем я добавил задачу.

##### 510 · `510_incident_3.png` — проверяю файл расписания

![510](screenshots/510_incident_3.png)

```bash
sudo grep -n 'backup_bapoto_db' /var/spool/cron/crontabs/postgres
sudo stat /var/spool/cron/crontabs/postgres
```

Строка задачи на месте (27-я), файл изменён 21 декабря в `15:43`, права `600`.

**Результат:** ресурсов на `data01` хватает: диск, память и нагрузка в норме. Расписание копирования настроено на `02:00`, имеющиеся копии сделаны 21 декабря.

---

#### Инцидент 4. Стабильность и ответственность (`data01`)

##### 511 · `511_incident_4.png` — проверяю службы и метрики

![511](screenshots/511_incident_4.png)

```bash
sudo systemctl is-active postgresql
sudo systemctl is-active prometheus
sudo systemctl is-active grafana-server
sudo systemctl is-active prometheus-node-exporter
curl -s http://127.0.0.1:9100/metrics | head -n 10
```

`postgresql`, `prometheus`, `grafana-server` и `prometheus-node-exporter` — **active**, экспортер отдаёт метрики. В них также видно, что часть обновлений пакетов удерживается (`apt_upgrades_held`: 1 и 4).

##### 512 · `512_incident_4.png` — проверяю Prometheus и Grafana

![512](screenshots/512_incident_4.png)

```bash
curl -s -o /dev/null -w "HTTP status: %{http_code}\n" http://127.0.0.1:9090/-/healthy
curl -s "http://127.0.0.1:9090/api/v1/targets" | grep -o '"health":"[^"]*"'
curl -s -o /dev/null -w "HTTP status: %{http_code}\n" http://127.0.0.1:3000/api/health
sudo ls -lh /var/backups/bapoto/*.dump
```

Prometheus и Grafana отвечают `200`, все три цели в состоянии `up`. Последняя команда вернула `No such file or directory`, но файлы не пропали: шаблон `*.dump` раскрывает оболочка пользователя `irbis` ещё до `sudo`, а читать каталог с правами `750` он не может. Рабочий вариант: `sudo sh -c 'ls -lh /var/backups/bapoto/*.dump'`.

##### 513 · `513_incident_4.png` — убеждаюсь, что копии на месте

![513](screenshots/513_incident_4.png)

```bash
sudo ls -lah /var/backups/bapoto/
```

Все четыре дампа существуют. Для проверки беру самый новый — `15-35-42`.

##### 514 · `514_incident_4.png` — читаю оглавление дампа

![514](screenshots/514_incident_4.png)

```bash
sudo -u postgres pg_restore --list /var/backups/bapoto/bapoto_stats_2026-12-21_15-35-42.dump
```

Архив читается: формат `CUSTOM`, внутри таблица `access_log` с данными, три представления, индексы и права доступа.

##### 515 · `515_incident_4.png` — смотрю список баз до восстановления

![515](screenshots/515_incident_4.png)

```bash
sudo -u postgres psql -l
```

Есть рабочая `bapoto_stats` и служебные базы. Тестовой базы ещё нет.

##### 516 · `516_incident_4.png` — восстанавливаю копию в тестовую базу

![516](screenshots/516_incident_4.png)

```bash
sudo -u postgres createdb -O bapoto_app bapoto_restore_test
sudo -u postgres pg_restore -d bapoto_restore_test /var/backups/bapoto/bapoto_stats_2026-12-21_15-35-42.dump
sudo -u postgres psql -d bapoto_restore_test -c "\dt"
sudo -u postgres psql -d bapoto_restore_test -c "\dv"
sudo -u postgres psql -d bapoto_restore_test -c "SELECT COUNT(*) FROM access_log;"
```

Создал `bapoto_restore_test` и восстановил в неё дамп без сообщений об ошибках. Появились таблица и три представления, в `access_log` — `2` строки. Рабочую базу я не трогал.

##### 517 · `517_inicdent_4.png` — сравниваю с рабочей базой и проверяю представления

![517](screenshots/517_inicdent_4.png)

```bash
sudo -u postgres psql -d bapoto_stats -c "SELECT COUNT(*) FROM access_log;"
sudo -u postgres psql -d bapoto_restore_test -c "SELECT * FROM v_status_codes;"
sudo -u postgres psql -d bapoto_restore_test -c "SELECT * FROM v_requests_per_day;"
sudo -u postgres psql -d bapoto_restore_test -c "SELECT * FROM v_top_paths;"
```

В копии `2` строки, в рабочей базе — `205`. Это не ошибка восстановления: дамп снят 21 декабря, когда записей было мало. Но при потере базы сейчас пропали бы `203` записи. Все три представления в тестовой базе возвращают данные.

##### 518 · `518_incident_4.png` — удаляю тестовую базу

![518](screenshots/518_incident_4.png)

```bash
sudo -u postgres dropdb bapoto_restore_test
sudo -u postgres psql -l
```

Тестовая база удалена, в списке остались только прежние.

**Результат:** службы работают, копия восстанавливается, но она устарела.

---

### 4. Возникшие замечания и их решение

| Ситуация | Что я увидел | Что делать |
|---|---|---|
| Нет новых копий (506–510) | Последний дамп от 21 декабря, нет `cron.log` | Перейти на таймер `systemd` с `Persistent=true` и убрать строку `cron`; учесть на следующих этапах |
| Старые данные в копии (517) | `2` строки против `205` | Снять свежую копию: `sudo -u postgres /usr/local/bin/backup_bapoto_db.sh`; учесть на следующих этапах |
| Запуск без `SUCCESS` (507) | `15:22:51` | Не полагаться на наличие файла, проверять журнал и восстановление |
| `ls *.dump` не нашёл файлы (512) | Шаблон раскрылся без прав `sudo` | Использовать `sudo sh -c '...'` |
| Диск `data01` (505) | Занято `70%` | Настроить алерт в мониторинге |

---

### 5. Итог девятой части

За 24 декабря я:

1. Прошёл диагностику сайта по цепочке «служба → ответ → журнал».
2. Проверил файерволы, настройки SSH, права `deploy` и роли PostgreSQL.
3. Проверил диск, память и нагрузку на `data01`.
4. Обнаружил, что копии по расписанию не создаются.
5. Восстановил дамп в тестовой базе, проверил его и удалил тестовую базу.

### 6. Чему я научился

Я понял, что инцидент начинается не с исправления, а с наблюдения. Настроенное расписание ещё не значит, что копия делается: это нужно проверять по файлам и журналам. Успешное восстановление тоже не гарантирует, что данные свежие.

---

### Итог этапа 1

На первом этапе я перенёс игру в репозиторий, подготовил Web-сборку, развернул две виртуальные машины, настроил доступы, веб-сервер, PostgreSQL, автоматизацию и мониторинг, а в конце проверил стенд по четырём сценариям. 
