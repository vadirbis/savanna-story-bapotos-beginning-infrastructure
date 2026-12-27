## Часть 8. Мониторинг: Node Exporter, Prometheus, Grafana, дашборды и SSH-туннель

> **Проект:** Savanna Story: Bapoto's Beginning — DevOps-инфраструктура  
> **Репозиторий:** `vadirbis/savanna-story-bapotos-beginning-infrastructure`  
> **Период выполнения:** 23–24 декабря 2026 года  
> **Инструменты:** Node Exporter, Prometheus, `promtool`, Grafana 13.4.1, PostgreSQL 16, `apt`, `ufw`, `ss`, `curl`, OpenSSH, Git Bash (MINGW64), браузер, Oracle VM VirtualBox  
> **Итог:** я установил Node Exporter на `web01` и `data01`, настроил на `data01` Prometheus и Grafana, подключил два источника данных (Prometheus и PostgreSQL), импортировал дашборд метрик серверов, собрал свой дашборд статистики сайта, сверил его цифры с SQL-запросами, сохранил конфигурации в репозиторий и открыл Grafana через SSH-туннель.

[← Предыдущий отчёт](report-stage-1-07-automation.md) · [Следующий отчёт →](report-stage-1-09-incident.md)

## Содержание

- [1. Что я сделал на этом этапе](#1-что-я-сделал-на-этом-этапе)
- [2. Хронология](#2-хронология)
- [3. Подробный ход работы](#3-подробный-ход-работы)
  - [Часть A. Node Exporter на `web01`](#часть-a-node-exporter-на-web01)
  - [Часть B. Node Exporter на `data01`](#часть-b-node-exporter-на-data01)
  - [Часть C. Установка и настройка Prometheus](#часть-c-установка-и-настройка-prometheus)
  - [Часть D. Установка Grafana](#часть-d-установка-grafana)
  - [Часть E. Источник данных Prometheus](#часть-e-источник-данных-prometheus)
  - [Часть F. Дашборд Node Exporter Full](#часть-f-дашборд-node-exporter-full)
  - [Часть G. Источник данных PostgreSQL](#часть-g-источник-данных-postgresql)
  - [Часть H. Свой дашборд: запросы по кодам ответа](#часть-h-свой-дашборд-запросы-по-кодам-ответа)
  - [Часть I. Панели общего числа запросов и популярных путей](#часть-i-панели-общего-числа-запросов-и-популярных-путей)
  - [Часть J. Проверка дашборда под нагрузкой](#часть-j-проверка-дашборда-под-нагрузкой)
  - [Часть K. Сохранение в репозиторий](#часть-k-сохранение-в-репозиторий)
  - [Часть L. SSH-туннель](#часть-l-ssh-туннель)
  - [Часть M. Снимки машин](#часть-m-снимки-машин)
- [4. Возникшие замечания и их решение](#4-возникшие-замечания-и-их-решение)
- [5. Итог восьмой части](#5-итог-восьмой-части)
- [6. Чему я научился](#6-чему-я-научился)

---

### 1. Что я сделал на этом этапе

- установил Node Exporter на обе машины и проверил, что он отдаёт метрики;
- установил Prometheus на `data01` и описал три цели опроса;
- проверил конфигурацию через `promtool`, цели запросом `up` и метрику `node_load1`;
- подключил репозиторий Grafana, установил её и сменил стандартный пароль;
- добавил в Grafana источники данных Prometheus и PostgreSQL (под ролью `grafana_ro`);
- импортировал дашборд **Node Exporter Full**;
- собрал дашборд из трёх панелей по таблице `access_log`;
- создал тестовую нагрузку и сверил цифры Grafana с базой;
- сохранил дашборд и `prometheus.yml` в `infra/monitoring/`;
- проверил доступ к Grafana через SSH-туннель и открыл создание снимков машин.

---

[⬆ К содержанию](#содержание)

### 2. Хронология

Работу я выполнял 23–24 декабря 2026 года. Сначала я поставил Node Exporter на обе машины, затем настроил Prometheus и убедился, что все цели отвечают. После этого установил Grafana, подключил источники данных, импортировал готовый дашборд и собрал свой. В конце проверил его под нагрузкой, сохранил файлы в репозиторий, открыл Grafana через туннель и перешёл к снимкам машин.

---

[⬆ К содержанию](#содержание)

### 3. Подробный ход работы

[⬆ К содержанию](#содержание)

#### Часть A. Node Exporter на `web01`

##### Скрин 1 — устанавливаю Node Exporter

![407](screenshots/407_prometheus.png)

```bash
sudo apt install -y prometheus-node-exporter
```

Node Exporter — небольшая служба, которая показывает состояние машины (процессор, память, диск, сеть) в виде метрик.

##### Скрин 2 — проверяю службу

![408](screenshots/408_prometheus.png)

```bash
systemctl status prometheus-node-exporter --no-pager | head -5
```

Служба в состоянии **active (running)** и включена в автозапуск (`enabled`).

##### Скрин 3 — читаю метрики

![409](screenshots/409_prometheus.png)

```bash
curl -s http://127.0.0.1:9100/metrics | head -5
```

Экспортер отвечает на порту `9100`. Строки `# HELP` описывают метрику, `# TYPE` задаёт её тип (`gauge` — значение, которое может расти и убывать), а далее идёт само значение.

##### Скрин 4 — открываю порт 9100

![410](screenshots/410_prometheus.png)

```bash
sudo ufw allow from 192.168.56.20 to any port 9100 proto tcp
```

К метрикам `web01` по сети может обратиться только `data01`, где будет работать Prometheus.

**Результат:** Node Exporter на `web01` работает, доступ к нему открыт для `data01`.

---

[⬆ К содержанию](#содержание)

#### Часть B. Node Exporter на `data01`

##### Скрин 5 — устанавливаю экспортер

![411](screenshots/411_prometheus.png)

Та же команда установки `prometheus-node-exporter`, теперь на `data01`.

##### Скрин 6 — проверяю службу

![412](screenshots/412_prometheus.png)

Служба **active (running)** и `enabled`.

##### Скрин 7 — читаю метрики

![413](screenshots/413_prometheus.png)

`curl` к `127.0.0.1:9100/metrics` вернул метрики. Отдельного правила `ufw` для `data01` я не добавлял: Prometheus стоит на этой же машине, и обращение к собственному адресу `192.168.56.20` идёт через локальный интерфейс.

**Результат:** экспортер работает на обеих машинах.

---

[⬆ К содержанию](#содержание)

#### Часть C. Установка и настройка Prometheus

##### Скрин 8 — устанавливаю Prometheus

![414](screenshots/414_prometheus.png)

```bash
sudo apt install -y prometheus
```

##### Скрин 9 — делаю резервную копию конфигурации

![415](screenshots/415_prometheus.png)

```bash
sudo cp /etc/prometheus/prometheus.yml /etc/prometheus/prometheus.yml.bak
```

##### Скрин 10 — открываю конфигурацию

![416](screenshots/416_prometheus.png)

```bash
sudo nano /etc/prometheus/prometheus.yml
```

##### Скрин 11 — изучаю исходный файл

![417](screenshots/417_prometheus.png)

В примере из пакета есть интервалы опроса, `external_labels`, секция Alertmanager и две задачи: `prometheus` (сам себя) и `node` (только `localhost:9100`).

##### Скрин 12 — описываю свои цели

![418](screenshots/418_prometheus.png)

```yaml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

scrape_configs:
  - job_name: prometheus
    static_configs:
      - targets: ['localhost:9090']

  - job_name: node
    static_configs:
      - targets: ['192.168.56.10:9100']
        labels:
          host: web01
      - targets: ['192.168.56.20:9100']
        labels:
          host: data01
```

`scrape_interval: 15s` — метрики собираются каждые 15 секунд. Метка `host` позволяет различать машины по имени, а не только по адресу. Секции, которые мне пока не нужны, я убрал.

##### Скрин 13 — проверяю синтаксис

![419](screenshots/419_prometheus.png)

```bash
promtool check config /etc/prometheus/prometheus.yml
```

Ответ `SUCCESS`: файл корректен.

##### Скрин 14 — перезапускаю службу

![420](screenshots/420_prometheus.png)

```bash
sudo systemctl restart prometheus
```

##### Скрин 15 — проверяю порт

![421](screenshots/421_prometheus.png)

```bash
sudo ss -tlnp | grep 9090
```

Процесс `prometheus` слушает порт `9090` на всех адресах (`*`), поэтому доступ нужно ограничить файерволом.

##### Скрин 16 — открываю порт только для Windows-хоста

![422](screenshots/422_prometheus.png)

```bash
sudo ufw allow from 192.168.56.1 to any port 9090 proto tcp
```

##### Скрин 17 — открываю веб-интерфейс

![423](screenshots/423_prometheus.png)

По адресу `http://192.168.56.20:9090` открылась страница запросов Prometheus.

##### Скрин 18 — проверяю цели запросом `up`

![424](screenshots/424_prometheus.png)

Все три ряда равны `1`: Prometheus успешно опрашивает себя, `web01` и `data01`. Значение `0` означало бы, что цель не ответила.

**Схема: кто кого опрашивает**

```text
Prometheus (data01:9090) ── GET /metrics ──► Node Exporter web01  (192.168.56.10:9100)
                         ── GET /metrics ──► Node Exporter data01 (192.168.56.20:9100)
                         ── GET /metrics ──► сам Prometheus       (localhost:9090)

Grafana (data01:3000)    ── PromQL ───────► Prometheus            (127.0.0.1:9090)
                         ── SELECT ───────► PostgreSQL            (127.0.0.1:5432)

parse_access_log.py (web01) ── INSERT ────► PostgreSQL            (192.168.56.20:5432)

Браузер на Windows (192.168.56.1) ────────► Grafana :3000 и Prometheus :9090
```

**Pull-модель** означает, что Prometheus сам по расписанию забирает метрики у целей по HTTP (`GET /metrics`), а экспортеры ничего ему не отправляют. Они только отвечают на запрос. Поэтому список целей хранится в одном месте (`prometheus.yml`), а недоступная машина сразу видна как `up = 0`. Из этого же следует настройка файервола: на `web01` порт `9100` открыт для `data01`, потому что соединение начинает Prometheus.

##### Скрин 19 — проверяю метрику нагрузки

![425](screenshots/425_prometheus.png)

`node_load1` — средняя нагрузка за 1 минуту. Для обеих машин пришло значение `0`: серверы простаивают, а метрики поступают.

**Результат:** Prometheus собирает метрики с обеих машин.

---

[⬆ К содержанию](#содержание)

#### Часть D. Установка Grafana

##### Скрин 20 — ставлю вспомогательные пакеты

![426](screenshots/426_prometheus.png)

```bash
sudo apt install -y apt-transport-https software-properties-common wget gpg
```

##### Скрин 21 — создаю каталог ключей

![427](screenshots/427_prometheus.png)

```bash
sudo mkdir -p /etc/apt/keyrings
```

##### Скрин 22 — добавляю ключ репозитория

![428](screenshots/428_prometheus.png)

```bash
wget -q -O - https://apt.grafana.com/gpg.key | gpg --dearmor | sudo tee /etc/apt/keyrings/grafana.gpg > /dev/null
```

По этому ключу `apt` проверяет подпись пакетов Grafana.

##### Скрин 23 — подключаю репозиторий

![429](screenshots/429_prometheus.png)

```bash
echo "deb [signed-by=/etc/apt/keyrings/grafana.gpg] https://apt.grafana.com stable main" | sudo tee /etc/apt/sources.list.d/grafana.list
```

##### Скрин 24 — обновляю список пакетов

![430](screenshots/430_prometheus.png)

```bash
sudo apt update
```

##### Скрин 25 — устанавливаю Grafana

![431](screenshots/431_grafana.png)

В выводе `apt update` появились строки `apt.grafana.com`: репозиторий подключён. Затем я запустил:

```bash
sudo apt install -y grafana
```

##### Скрин 26 — включаю службу

![432](screenshots/432_grafana.png)

```bash
sudo systemctl enable --now grafana-server
```

`enable --now` добавляет службу в автозапуск и сразу запускает её.

##### Скрин 27 — открываю порт 3000 и проверяю службу

![433](screenshots/433_grafana.png)

```bash
sudo ufw allow from 192.168.56.1 to any port 3000 proto tcp
systemctl status grafana-server --no-pager | head -5
```

Порт открыт только для Windows-хоста, служба **active (running)**.

##### Скрин 28 — открываю страницу входа

![434](screenshots/434_grafana.png)

Адрес `http://192.168.56.20:3000`, версия Grafana 13.4.1.

##### Скрин 29 — выполняю первый вход

![435](screenshots/435_grafana.png)

Для первого входа используются стандартные `admin` / `admin`.

##### Скрин 30 — Grafana просит сменить пароль

![436](screenshots/436_grafana.png)

##### Скрин 31 — задаю новый пароль

![437](screenshots/437_grafana.png)

Стандартный пароль известен всем, поэтому я заменил его. Новый пароль на скриншоте скрыт.

##### Скрин 32 — открывается главная страница

![438](screenshots/438_grafana.png)

##### Скрин 33 — заполняю профиль

![439](screenshots/439_grafana.png)

В поле имени указал `Irbis`.

##### Скрин 34 — проверяю профиль

![440](screenshots/440_grafana.png)

В меню пользователя видно имя `Irbis` и учётную запись `admin`.

**Результат:** Grafana установлена, стандартный пароль заменён.

---

[⬆ К содержанию](#содержание)

#### Часть E. Источник данных Prometheus

##### Скрин 35 — открываю источники данных

![441](screenshots/441_grafana.png)

**Connections → Data sources**, источников пока нет.

##### Скрин 36 — выбираю Prometheus

![442](screenshots/442_grafana.png)

##### Скрин 37 — открываю настройки

![443](screenshots/443_grafana.png)

Поле **Prometheus server URL** пустое, `localhost:9090` в нём — только подсказка.

##### Скрин 38 — указываю адрес

![444](screenshots/444_grafana.png)

`http://127.0.0.1:9090`: Grafana и Prometheus работают на одной машине, поэтому запрос не выходит в сеть.

##### Скрин 39 — нажимаю Save & test

![445](screenshots/445_grafana.png)

##### Скрин 40 — проверка пройдена

![446](screenshots/446_grafana.png)

`Successfully queried the Prometheus API.`

**Результат:** Grafana получает данные из Prometheus.

---

[⬆ К содержанию](#содержание)

#### Часть F. Дашборд Node Exporter Full

##### Скрин 41 — открываю импорт

![447](screenshots/447_grafana.png)

**Dashboards → New → Import dashboard.**

##### Скрин 42 — указываю номер дашборда

![448](screenshots/448_grafana.png)

Ввёл `1860` — это номер готового дашборда на grafana.com.

##### Скрин 43 — проверяю параметры

![449](screenshots/449_grafana.png)

Название **Node Exporter Full**, автор `rfmoz`.

##### Скрин 44 — нажимаю Import

![450](screenshots/450_grafana.png)

##### Скрин 45 — метрики `data01`

![451](screenshots/451_grafana.png)

CPU 9,9 %, RAM 34,1 %, корневой раздел 71,1 % из 11 GiB. На графике диска виден скачок занятого места: за заполнением этого раздела нужно следить.

##### Скрин 46 — метрики `web01`

![452](screenshots/452_grafana.png)

CPU 2,3 %, RAM 17,8 %, корневой раздел 49,4 %. Машину я выбираю в списке **Nodename**.

**Результат:** по обеим машинам есть графики ресурсов.

---

[⬆ К содержанию](#содержание)

#### Часть G. Источник данных PostgreSQL

##### Скрин 47 — выбираю PostgreSQL

![453](screenshots/453_grafana.png)

##### Скрин 48 — задаю сервер и базу

![454](screenshots/454_grafana.png)

Host `127.0.0.1:5432`, база `bapoto_stats`. Подключение локальное, и для него уже действует стандартная строка `host all all 127.0.0.1/32` в `pg_hba.conf`. Поэтому отдельное правило для Grafana, о котором я писал в Части 6, не понадобилось.

##### Скрин 49 — указываю роль

![455](screenshots/455_grafana.png)

Пользователь `grafana_ro`, TLS отключён: соединение не выходит за пределы `data01`.

**Зачем `grafana_ro` с правом только `SELECT`**

Grafana не проверяет, безопасен ли SQL в панели: она выполнит то, что написано. Если бы она подключалась под `bapoto_app`, ошибочный или злонамеренный запрос `DELETE` или `DROP TABLE` уничтожил бы статистику. У `grafana_ro` есть только чтение таблицы `access_log` и трёх представлений, поэтому изменить данные через Grafana нельзя, даже если кто-то получит доступ к её интерфейсу. Это принцип наименьших привилегий.

##### Скрин 50 — проверяю подключение

![456](screenshots/456_grafana.png)

`Database Connection OK`.

**Результат:** подключены оба источника данных.

---

[⬆ К содержанию](#содержание)

#### Часть H. Свой дашборд: запросы по кодам ответа

##### Скрин 51 — создаю дашборд

![457](screenshots/457_grafana.png)

**New → New dashboard.** В списке уже есть Node Exporter Full.

##### Скрин 52 — пустой дашборд

![458](screenshots/458_grafana.png)

##### Скрин 53 — добавляю панель

![459](screenshots/459_grafana.png)

Нажимаю **Configure visualization**.

##### Скрин 54 — открывается редактор панели

![460](screenshots/460_grafana.png)

По умолчанию выбран источник `prometheus`.

##### Скрин 55 — меняю источник

![461](screenshots/461_grafana.png)

Выбираю `grafana-postgresql-datasource`.

##### Скрин 56 — режим Builder

![462](screenshots/462_grafana.png)

##### Скрин 57 — переключаюсь в Code

![463](screenshots/463_grafana.png)

В этом режиме SQL пишется вручную.

##### Скрин 58 — начало запроса

![464](screenshots/464_grafana.png)

```sql
SELECT $__timeGroupAlias(ts, '1m'), status::text AS metric, count(*) AS value
FROM access_log
WHERE $__timeFilter(ts)
GROUP BY 1, 2
ORDER BY 1
```

##### Скрин 59 — конец запроса

![465](screenshots/465_grafana.png)

`$__timeGroupAlias` группирует записи по минутам, `$__timeFilter` берёт только выбранный на дашборде период, а `status::text AS metric` делает отдельную линию для каждого кода ответа.

##### Скрин 60 — первый результат

![466](screenshots/466_grafana.png)

При формате **Table** линия называется `value`, без разделения по кодам.

##### Скрин 61 — меняю формат

![467](screenshots/467_grafana.png)

С форматом **Time series** в легенде появился код `200`.

##### Скрин 62 — называю панель

![468](screenshots/468_grafana.png)

`HTTP Requests by Status`, с описанием. Ровные точки раз в 5 минут совпадают с расписанием `healthcheck.sh` в `cron`, то есть это в основном мои собственные проверки сайта.

##### Скрин 63 — сохраняю дашборд

![469](screenshots/469_grafana.png)

В окне сохранения подставилось название панели. Позже я переименовал дашборд.

##### Скрин 64 — дашборд сохранён

![470](screenshots/470_grafana.png)

**Результат:** первая панель показывает запросы по времени и кодам ответа.

---

[⬆ К содержанию](#содержание)

#### Часть I. Панели общего числа запросов и популярных путей

##### Скрин 65 — считаю все запросы

![471](screenshots/471_grafana.png)

```sql
SELECT count(*) AS requests FROM access_log WHERE $__timeFilter(ts)
```

Результат `20`, сначала в виде шкалы.

##### Скрин 66 — выбираю тип Stat

![472](screenshots/472_grafana.png)

Для одного числа удобнее крупный показатель.

##### Скрин 67 — на дашборде две панели

![473](screenshots/473_grafana.png)

Вторая панель называется **Total Requests**.

##### Скрин 68 — запрос популярных путей

![474](screenshots/474_grafana.png)

```sql
SELECT path, count(*) AS requests
FROM access_log
WHERE $__timeFilter(ts)
GROUP BY path
ORDER BY requests DESC
LIMIT 10
```

##### Скрин 69 — конец запроса

![475](screenshots/475_grafana.png)

`ORDER BY requests DESC LIMIT 10` оставляет десять самых частых путей. Круговая диаграмма с одним путём показывает только `100%`.

##### Скрин 70 — меняю на Bar chart

![476](screenshots/476_grafana.png)

Столбцы показывают количество запросов по каждому пути.

##### Скрин 71 — три панели

![477](screenshots/477_grafana.png)

Добавлена панель **Top Paths**.

##### Скрин 72 — переименовываю дашборд

![478](screenshots/478_grafana.png)

Название `Savanna Story: Bapoto's Beginning - Promo`, добавлено описание, расположение панелей — **Auto**.

##### Скрин 73 — панели в один ряд

![479](screenshots/479_grafana.png)

**Результат:** дашборд из трёх панелей готов.

---

[⬆ К содержанию](#содержание)

#### Часть J. Проверка дашборда под нагрузкой

##### Скрин 74 — делаю 60 успешных запросов

![480](screenshots/480_grafana.png)

```bash
for i in $(seq 1 60); do curl -s -o /dev/null http://192.168.56.10:8080/; done
```

##### Скрин 75 — делаю 15 ошибочных запросов

![481](screenshots/481_grafana.png)

```bash
for i in $(seq 1 15); do curl -s -o /dev/null http://192.168.56.10:8080/nope; done
```

##### Скрин 76 — проверяю записи в базе

![482](screenshots/482_grafana.png)

```bash
sudo -u postgres psql -d bapoto_stats -c "SELECT status, COUNT(*) AS requests FROM access_log GROUP BY status ORDER BY status;"
```

За всё время: `200` — 146, `304` — 12, `404` — 15. Мои 15 ошибочных запросов дошли до базы.

##### Скрин 77 — смотрю дашборд за 24 часа

![483](screenshots/483_grafana.png)

Всего `104` запроса, на графике всплески `200` (60) и `404` (15), в Top Paths появился `/nope`.

##### Скрин 78 — сверяю с SQL

![484](screenshots/484_grafana.png)

```sql
SELECT MIN(ts) AS first_request, MAX(ts) AS last_request, COUNT(*) AS total FROM access_log;
SELECT COUNT(*) AS requests_last_24h FROM access_log WHERE ts >= NOW() - INTERVAL '24 hours';
```

Всего в таблице 175 записей, за 24 часа — `104`, как на дашборде. Время в базе указано в UTC, а Grafana показывает местное время браузера.

##### Скрин 79 — значение обновилось

![485](screenshots/485_grafana.png)

Стало `105`: пришла ещё одна запись.

##### Скрин 80 — повторяю сверку

![486](screenshots/486_grafana.png)

Всего 176 записей, за 24 часа `105`. Цифры снова совпадают.

**Результат:** вся цепочка «запрос → Nginx → парсер → PostgreSQL → Grafana» работает.

---

[⬆ К содержанию](#содержание)

#### Часть K. Сохранение в репозиторий

##### Скрин 81 — открываю экспорт дашборда

![487](screenshots/487_grafana.png)

Выбираю **Export as code**.

##### Скрин 82 — выгружаю JSON

![488](screenshots/488_grafana.png)

Нажимаю **Download file**.

##### Скрин 83 — проверяю файл в репозитории

![489](screenshots/489_grafana.png)

```bash
ls -la
cd monitoring/
ls -la
```

В `infra/monitoring/` лежит `Savanna Story_ Bapoto's Beginning - Promo dashboard.json` (15704 байта).

##### Скрин 84 — сохраняю `prometheus.yml`

![490](screenshots/490_grafana.png)

```bash
ssh -F /c/Projects/ssh/config data01 "cat /etc/prometheus/prometheus.yml" > monitoring/prometheus.yml
cat monitoring/prometheus.yml
```

Содержимое совпадает с настроенным на сервере.

**Результат:** дашборд и конфигурация Prometheus лежат в рабочей копии репозитория.

---

[⬆ К содержанию](#содержание)

#### Часть L. SSH-туннель

##### Скрин 85 — открываю туннель

![491](screenshots/491_grafana.png)

```bash
ssh -F /c/Projects/ssh/config -N -L 3001:localhost:3000 data01
```

`-L 3001:localhost:3000` — всё, что приходит на порт `3001` моего компьютера, передаётся по SSH на порт `3000` машины `data01`. `-N` означает, что команды на сервере выполнять не нужно.

**Для чего нужен SSH-туннель**

Туннель даёт доступ к службе на сервере, не открывая её порт в сеть: трафик идёт внутри зашифрованного SSH-соединения, а вход защищён моим ключом. Это полезно, потому что Grafana работает по обычному HTTP и без туннеля пароль передаётся по сети открытым. Так же можно добраться до службы, которая слушает только `localhost`. Сейчас порт `3000` для моего хоста всё ещё открыт напрямую, поэтому здесь я проверил туннель как второй, защищённый способ входа.

##### Скрин 86 — открываю Grafana через туннель

![492](screenshots/492_grafana.png)

По адресу `http://localhost:3001` открылась страница входа.

##### Скрин 87 — проверяю дашборд

![493](screenshots/493_grafana.png)

Дашборд доступен, `Total Requests` — `117`.

**Чем метрики Prometheus отличаются от статистики из логов в PostgreSQL**

| Признак | Метрики Prometheus | Статистика в PostgreSQL |
|---|---|---|
| Что описывают | Состояние системы: CPU, память, диск, сеть | Отдельные события: каждый HTTP-запрос |
| Как поступают | Prometheus сам опрашивает цели каждые 15 секунд | Парсер читает журнал Nginx и делает `INSERT` |
| Что хранится | Числа по времени с метками | Строки: время, IP, метод, путь, статус, размер |
| Подробность | То, что было между опросами, не видно | Виден каждый запрос, попавший в журнал |
| Язык запросов | PromQL | SQL |
| Для чего | Понять, здоров ли сервер | Понять, что делали посетители |

Коротко: метрики отвечают на вопрос «как чувствует себя сервер», а логи — «кто, что и когда запрашивал».

**Результат:** Grafana доступна через SSH-туннель.

---

[⬆ К содержанию](#содержание)

#### Часть M. Снимки машин

##### Скрин 88 — снимок `web01`

![494](screenshots/494_final.png)

Открыл окно создания снимка и задал имя `Prometheus Grafana`.

##### Скрин 89 — снимок `data01`

![495](screenshots/495_final.png)

То же имя для `data01`.

**Результат:** для обеих машин подготовлены снимки этого этапа.

---

[⬆ К содержанию](#содержание)

### 4. Возникшие замечания и их решение

| Ситуация | Что я увидел | Как решил |
|---|---|---|
| Одна линия `value` без кодов (скрин 60) | Формат запроса `Table` | Переключил на `Time series` (скрин 61) |
| Круговая диаграмма с одним путём (скрины 68–69) | Только `100%`, сравнивать нечего | Заменил на `Bar chart` (скрин 70) |
| Дашборд получил имя панели (скрин 63) | `HTTP Requests by Status` | Переименовал дашборд (скрин 72) |
| Prometheus слушает все адреса (скрин 15) | `*:9090` | Разрешил порт в `ufw` только для `192.168.56.1` (скрин 16) |
| Что ещё не сделано | Алерты не настроены, Grafana и Prometheus работают по HTTP | Учесть на следующих этапах |

[⬆ К содержанию](#содержание)

### 5. Итог восьмой части

По результатам работы 23–24 декабря:

1. Node Exporter работает на `web01` и `data01`.
2. Prometheus на `data01` опрашивает три цели, все в состоянии `up = 1`.
3. Grafana установлена, стандартный пароль заменён.
4. Подключены источники Prometheus и PostgreSQL (роль `grafana_ro`).
5. Импортирован дашборд Node Exporter Full и собран свой из трёх панелей.
6. Цифры дашборда совпали с SQL-запросами.
7. Дашборд и `prometheus.yml` сохранены в `infra/monitoring/`. Коммит на этих скриншотах не зафиксирован.
8. Проверен вход через SSH-туннель.

[⬆ К содержанию](#содержание)

### 6. Чему я научился

Я разобрался, как устроен мониторинг из трёх частей: экспортер отдаёт метрики, Prometheus их забирает и хранит, Grafana показывает. Научился писать SQL для панелей с фильтром по времени, выбирать подходящий тип графика и проверять дашборд не на глаз, а сверкой с базой. Также понял, зачем Grafana отдельная роль только для чтения и как SSH-туннель даёт доступ к службе без открытия лишнего порта.


---

[⬆ К содержанию](#содержание) · [← Предыдущий отчёт](report-stage-1-07-automation.md) · [Следующий отчёт →](report-stage-1-09-incident.md)
