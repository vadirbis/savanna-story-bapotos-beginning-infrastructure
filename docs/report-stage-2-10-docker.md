# Этап 2. Контейнеризация и автоматизация

## Часть 10. Docker на `web01`: установка, Compose, собственный образ и запуск сайта в контейнере

> **Проект:** Savanna Story: Bapoto's Beginning — DevOps-инфраструктура  
> **Репозиторий:** `vadirbis/savanna-story-bapotos-beginning-infrastructure`  
> **Период выполнения:** 26 декабря 2026 года  
> **Инструменты:** Docker Engine 29.10.2, Docker Compose v5.8.1, `apt`, `systemctl`, `nginx:stable-alpine`, `nano`, `curl`, `scp`, Git Bash, VirtualBox  
> **Итог:** я установил Docker на `web01`, запустил сайт в контейнере на порту `8082` рядом с Nginx (`8080`) и Apache (`8081`), собрал собственный образ `savanna-story-bapoto-promo:1.0`, перенёс конфигурации в папку репозитория `infra/docker/` и сделал снимок виртуальной машины.

[← Предыдущий отчёт](report-stage-1-09-incident.md) · [Следующий отчёт →](report-stage-2-11-CI_CD_final.md)

## Содержание

- [1. Что я сделал на этом этапе](#1-что-я-сделал-на-этом-этапе)
- [2. Хронология](#2-хронология)
- [3. Подробный ход работы](#3-подробный-ход-работы)
  - [Часть A. Проверка системы перед установкой](#часть-a-проверка-системы-перед-установкой)
  - [Часть B. Подключение репозитория и установка Docker](#часть-b-подключение-репозитория-и-установка-docker)
  - [Часть C. Проверка установки](#часть-c-проверка-установки)
  - [Часть D. Подготовка к запуску сайта](#часть-d-подготовка-к-запуску-сайта)
  - [Часть E. Запуск сайта через Docker Compose](#часть-e-запуск-сайта-через-docker-compose)
  - [Часть F. Управление контейнером](#часть-f-управление-контейнером)
  - [Часть G. Собственный образ](#часть-g-собственный-образ)
  - [Часть H. Перенос конфигураций в проект и снимок машины](#часть-h-перенос-конфигураций-в-проект-и-снимок-машины)
- [4. Возникшие замечания и их решение](#4-возникшие-замечания-и-их-решение)
- [5. Итог десятой части](#5-итог-десятой-части)
- [6. Чему я научился](#6-чему-я-научился)

---

### 1. Что я сделал на этом этапе

- проверил, что Docker и связанные пакеты ещё не установлены;
- подключил официальный репозиторий Docker и установил Docker Engine с плагинами Buildx и Compose;
- проверил службу и запустил `hello-world`;
- описал сервис в `compose.yaml` и запустил сайт в контейнере с томом только для чтения;
- проверил журналы, политику перезапуска, монтирование, порт, `restart`, `stop` и `start`;
- написал `Dockerfile` и `nginx.conf`, собрал свой образ и пересоздал контейнер из него;
- скопировал конфигурации на Windows в `infra/docker/`;
- сделал снимок виртуальной машины `Docker`.

---

[⬆ К содержанию](#содержание)

### 2. Хронология

Всю работу я выполнял 26 декабря 2026 года. Сначала установил Docker, затем проверил готовность файлов сайта и порта `8082`, запустил контейнер из готового образа, проверил его, после этого собрал собственный образ. В конце перенёс конфигурации в проект и сделал снимок машины.

---

[⬆ К содержанию](#содержание)

### 3. Подробный ход работы

[⬆ К содержанию](#содержание)

#### Часть A. Проверка системы перед установкой

##### Скрин 1 — проверяю, установлен ли Docker

![519](screenshots/519_docker.png)

```bash
docker --version
```

Команда `docker` не найдена. Система предлагает варианты из `snap` и `apt`, но я решил ставить Docker из его официального репозитория.

##### Скрин 2 — проверяю связанные пакеты

![520](screenshots/520_docker.png)

```bash
dpkg -l | grep -E 'docker|containerd|podman|runc'
```

Вывод пустой: пакетов `docker`, `containerd`, `podman` и `runc` в системе нет, конфликтовать нечему.

---

[⬆ К содержанию](#содержание)

#### Часть B. Подключение репозитория и установка Docker

##### Скрин 3 — обновляю списки пакетов

![521](screenshots/521_docker.png)

```bash
sudo apt update
```

Перед установкой запускаю обновление индекса пакетов.

##### Скрин 4 — проверяю `ca-certificates` и `curl`

![522](screenshots/522_docker.png)

```bash
sudo apt install ca-certificates curl
```

Списки обновились. Оба пакета уже были последней версии, поэтому ничего нового не установилось.

##### Скрин 5 — создаю каталог для ключей

![523](screenshots/523_docker.png)

```bash
sudo install -m 0755 -d /etc/apt/keyrings
```

Ключ `-d` создаёт каталог, `-m 0755` сразу задаёт права.

##### Скрин 6 — скачиваю ключ репозитория Docker

![524](screenshots/524_docker.png)

```bash
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
```

Этим ключом `apt` проверяет подпись пакетов.

##### Скрин 7 — открываю ключ на чтение

![525](screenshots/525_docker.png)

```bash
sudo chmod a+r /etc/apt/keyrings/docker.asc
```

Право на чтение получают все пользователи, чтобы `apt` мог прочитать ключ.

##### Скрин 8 — добавляю репозиторий Docker

![526](screenshots/526_docker.png)

```bash
sudo tee /etc/apt/sources.list.d/docker.sources <<EOF
Types: deb
URIs: https://download.docker.com/linux/ubuntu
Suites: $(. /etc/os-release && echo "${UBUNTU_CODENAME:-$VERSION_CODENAME}")
Components: stable
Architectures: $(dpkg --print-architecture)
Signed-By: /etc/apt/keyrings/docker.asc
EOF
```

Создал файл источника. Переменные подставились: кодовое имя `noble`, архитектура `amd64`.

##### Скрин 9 — обновляю списки с новым репозиторием

![527](screenshots/527_docker.png)

```bash
sudo apt update
```

Появились строки `download.docker.com` — репозиторий подключён.

##### Скрин 10 — устанавливаю Docker

![528](screenshots/528_docker.png)

```bash
sudo apt install docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```

Ставлю движок, клиент, `containerd` и плагины Buildx и Compose.

---

[⬆ К содержанию](#содержание)

#### Часть C. Проверка установки

##### Скрин 11 — проверяю службу Docker

![529](screenshots/529_docker.png)

```bash
sudo systemctl status docker --no-pager
```

Служба в состоянии **active (running)** и включена в автозагрузку (`enabled`). В журнале есть сообщения об удалении отсутствующих таблиц `nftables`; после них демон завершил инициализацию.

##### Скрин 12 — проверяю версии клиента и сервера

![530](screenshots/530_docker.png)

```bash
sudo docker version
```

Клиент и сервер — `29.10.2`, значит клиент связывается с демоном.

##### Скрин 13 — проверяю Docker Compose

![531](screenshots/531_docker.png)

```bash
sudo docker compose version
```

Плагин Compose установлен, версия `v5.8.1`.

##### Скрин 14 — смотрю контейнеры и образы

![532](screenshots/532_docker.png)

```bash
sudo docker ps -a
sudo docker images
```

Списки пустые: это чистая установка.

##### Скрин 15 — запускаю `hello-world`

![533](screenshots/533_docker.png)

```bash
sudo docker run hello-world
sudo docker ps -a
```

Docker не нашёл образ локально, скачал его из Docker Hub и запустил контейнер. Контейнер вывел приветствие и завершился с кодом `0`.

##### Скрин 16 — проверяю скачанный образ

![534](screenshots/534_docker.png)

```bash
sudo docker images
```

Образ `hello-world:latest` сохранился локально.

---

[⬆ К содержанию](#содержание)

#### Часть D. Подготовка к запуску сайта

##### Скрин 17 — проверяю файлы сайта, порт и файервол

![535](screenshots/535_docker.png)

```bash
ls -lah /var/www/bapoto/releases/manual-1/
sudo ss -tulpn | grep ':8082'
sudo ufw status numbered
```

Файлы Web-сборки лежат в `manual-1`. Порт `8082` никто не слушает. В `ufw` есть правила для `22`, `8080`, `8081` и `9100`.

##### Скрин 18 — проверяю адреса и права на путь к сайту

![536](screenshots/536_docker.png)

```bash
ip -brief address
namei -l /var/www/bapoto/releases/manual-1/index.html
```

Host-only адрес — `192.168.56.10`, появился интерфейс `docker0`. Все каталоги пути доступны на чтение и вход, `index.html` читается всеми.

##### Скрин 19 — создаю рабочую папку

![537](screenshots/537_docker.png)

```bash
mkdir -p ~/bapoto-docker
cd ~/bapoto-docker && pwd
```

Конфигурации Docker буду хранить в `~/bapoto-docker`.

##### Скрин 20 — открываю `compose.yaml`

![538](screenshots/538_docker.png)

```bash
nano compose.yaml
```

Создаю файл описания сервиса.

---

[⬆ К содержанию](#содержание)

#### Часть E. Запуск сайта через Docker Compose

##### Скрин 21 — описываю сервис

![539](screenshots/539_docker.png)

```yaml
services:
  web:
    image: nginx:stable-alpine
    container_name: savanna-story-bapoto-promo
    ports:
      - "192.168.56.10:8082:80"
    volumes:
      - /var/www/bapoto/releases/manual-1:/usr/share/nginx/html:ro
    restart: unless-stopped
```

Порт `8082` привязан только к Host-only адресу. Файлы сайта подключены с `:ro` — только для чтения. `unless-stopped` перезапускает контейнер, пока я не остановил его сам.

##### Скрин 22 — проверяю конфигурацию

![540](screenshots/540_docker.png)

```bash
sudo docker compose config
```

Compose разобрал файл без ошибок: видны `bind`-том с `read_only: true` и порт `8082 → 80`.

##### Скрин 23 — запускаю контейнер

![541](screenshots/541_docker.png)

```bash
sudo docker compose up -d
```

Образ скачан, создана сеть `bapoto-docker_default`, контейнер запущен. Ключ `-d` оставляет его в фоне.

##### Скрин 24 — проверяю состояние и ответ сайта

![542](screenshots/542_docker.png)

```bash
sudo docker compose ps
curl -I http://192.168.56.10:8082/
```

Контейнер в состоянии `Up`, сайт отвечает `200 OK` от `nginx/1.30.9`.

##### Скрин 25 — открываю сайт в браузере

![543](screenshots/543_docker.png)

С хостовой машины по адресу `192.168.56.10:8082` открылось главное меню игры.

##### Скрин 26 — смотрю журнал контейнера

![544](screenshots/544_docker.png)

```bash
sudo docker compose logs --tail=20
```

Браузер с `192.168.56.1` загружает `renpy.wasm`, `game.zip` и изображения; в видимых строках код `200`.

##### Скрин 27 — дохожу до конца журнала

![545](screenshots/545_docker.png)

Последние запросы тоже успешны.

##### Скрин 28 — проверяю перезапуск и монтирование

![546](screenshots/546_docker.png)

```bash
sudo docker inspect savanna-story-bapoto-promo --format '{{.HostConfig.RestartPolicy.Name}}'
sudo docker inspect savanna-story-bapoto-promo --format '{{range .Mounts}}{{.Source}} -> {{.Destination}} | RW={{.RW}}{{end}}'
```

Политика — `unless-stopped`, том смонтирован с `RW=false`.

##### Скрин 29 — пробую записать файл из контейнера

![547](screenshots/547_docker.png)

```bash
sudo docker exec savanna-story-bapoto-promo touch /usr/share/nginx/html/docker-write-test
sudo docker compose ps
```

Получил `Read-only file system`: защита работает. Контейнер при этом продолжает работать.

##### Скрин 30 — проверяю порт и два прежних сервера

![548](screenshots/548_docker.png)

```bash
sudo docker port savanna-story-bapoto-promo
curl -I http://192.168.56.10:8080/
curl -I http://192.168.56.10:8081/
```

Порт контейнера опубликован как `192.168.56.10:8082`. Nginx на `8080` и Apache на `8081` по-прежнему отвечают `200 OK`.

---

[⬆ К содержанию](#содержание)

#### Часть F. Управление контейнером

##### Скрин 31 — проверяю автозапуск Docker

![549](screenshots/549_docker.png)

```bash
sudo systemctl is-active docker
sudo systemctl is-enabled docker
```

Служба `active` и `enabled`.

##### Скрин 32 — перезапускаю контейнер

![550](screenshots/550_docker.png)

```bash
sudo docker compose restart
curl -I http://192.168.56.10:8082/
```

После перезапуска сайт отвечает `200 OK`.

##### Скрин 33 — останавливаю контейнер

![551](screenshots/551_docker.png)

```bash
sudo docker compose stop
sudo docker compose ps -a
```

Статус `Exited (0)`: контейнер остановлен штатно и не удалён.

##### Скрин 34 — запускаю снова

![552](screenshots/552_docker.png)

```bash
sudo docker compose start
curl -I http://192.168.56.10:8082/
```

Контейнер запущен, сайт снова отвечает `200 OK`.

---

[⬆ К содержанию](#содержание)

#### Часть G. Собственный образ

##### Скрин 35 — открываю `Dockerfile`

![553](screenshots/553_docker.png)

```bash
nano Dockerfile
```

Создаю файл сборки образа.

##### Скрин 36 — пишу `Dockerfile`

![554](screenshots/554_docker.png)

```dockerfile
FROM nginx:stable-alpine

COPY nginx.conf /etc/nginx/conf.d/default.conf
```

За основу взят `nginx:stable-alpine`, внутрь копируется моя конфигурация. Файлы игры в образ не входят: они подключаются томом.

##### Скрин 37 — открываю `nginx.conf`

![555](screenshots/555_docker.png)

```bash
nano nginx.conf
```

Создаю конфигурацию веб-сервера для контейнера.

##### Скрин 38 — пишу конфигурацию Nginx

![556](screenshots/556_docker.png)

```nginx
server {
    listen 80;
    server_name _;

    root /usr/share/nginx/html;
    index index.html;

    include /etc/nginx/mime.types;
    default_type application/octet-stream;

    location / {
        try_files $uri $uri/ =404;
    }
}
```

Сервер слушает порт `80` внутри контейнера; если файла нет, `try_files` возвращает `404`.

##### Скрин 39 — проверяю файлы

![557](screenshots/557_docker.png)

```bash
ls -lah Dockerfile nginx.conf compose.yaml
```

Все три файла на месте.

##### Скрин 40 — проверяю содержимое

![558](screenshots/558_docker.png)

```bash
cat Dockerfile && echo "----- nginx.conf -----" && cat nginx.conf
```

Содержимое `Dockerfile` и `nginx.conf` сохранено верно.

##### Скрин 41 — снова открываю `compose.yaml`

![559](screenshots/559_docker.png)

```bash
nano compose.yaml
```

Нужно переключить сервис на собственный образ.

##### Скрин 42 — добавляю сборку

![560](screenshots/560_docker.png)

```yaml
services:
  web:
    build: .
    image: savanna-story-bapoto-promo:1.0
    container_name: savanna-story-bapoto-promo
    ports:
      - "192.168.56.10:8082:80"
    volumes:
      - /var/www/bapoto/releases/manual-1:/usr/share/nginx/html:ro
    restart: unless-stopped
```

`build: .` собирает образ из текущей папки, `image` задаёт имя и тег.

##### Скрин 43 — проверяю новую конфигурацию

![561](screenshots/561_docker.png)

```bash
sudo docker compose config
```

В выводе появился раздел `build`, образ — `savanna-story-bapoto-promo:1.0`.

##### Скрин 44 — собираю образ

![562](screenshots/562_docker.png)

```bash
sudo docker compose build
```

Сборка завершилась: `Image savanna-story-bapoto-promo:1.0 Built`.

##### Скрин 45 — проверяю конфигурацию Nginx в образе

![563](screenshots/563_docker.png)

```bash
sudo docker run --rm savanna-story-bapoto-promo:1.0 nginx -t
```

`syntax is ok` и `test is successful`. Ключ `--rm` удаляет временный контейнер после проверки.

##### Скрин 46 — пересоздаю контейнер

![564](screenshots/564_docker.png)

```bash
sudo docker compose up -d --build --force-recreate
```

Слой с конфигурацией взят из кэша (`CACHED`), контейнер пересоздан и запущен.

##### Скрин 47 — проверяю сайт и контейнер

![565](screenshots/565_docker.png)

```bash
curl -I http://192.168.56.10:8082/
sudo docker ps
```

Сайт отвечает `200 OK`, контейнер работает из образа `savanna-story-bapoto-promo:1.0`.

##### Скрин 48 — проверяю том после пересоздания

![566](screenshots/566_docker.png)

```bash
sudo docker inspect savanna-story-bapoto-promo --format '{{json .Mounts}}'
```

Тип `bind`, режим `ro`, `RW: false` — защита сохранилась.

---

[⬆ К содержанию](#содержание)

#### Часть H. Перенос конфигураций в проект и снимок машины

##### Скрин 49 — копирую файлы на Windows

![567](screenshots/567_docker.png)

```bash
cd /c/Projects/savanna-story-bapotos-beginning-infrastructure
pwd
mkdir -p infra/docker
scp -F /c/Projects/ssh/config \
web01:/home/irbis/bapoto-docker/Dockerfile \
web01:/home/irbis/bapoto-docker/nginx.conf \
web01:/home/irbis/bapoto-docker/compose.yaml \
infra/docker/
```

Три файла скопированы по `scp`. Git Bash не смог сохранить ключ сервера в `known_hosts`, поэтому спрашивал подтверждение для каждого файла.

##### Скрин 50 — проверяю копии

![568](screenshots/568_docker.png)

```bash
ls -lah infra/docker/
cat infra/docker/compose.yaml
cat infra/docker/Dockerfile && echo "----- nginx.conf -----" && cat infra/docker/nginx.conf
```

Файлы лежат в `infra/docker/`, `compose.yaml` — уже с собственным образом.

##### Скрин 51 — проверяю игру в браузере

![569](screenshots/569_docker_final.png)

Главное меню открывается из контейнера, собранного из моего образа.

##### Скрин 52 — делаю снимок виртуальной машины

![570](screenshots/570_final.png)

Задал имя снимка `Docker`, чтобы можно было вернуться к этому состоянию.

**Результат:** сайт работает в контейнере из собственного образа, конфигурации скопированы в проект.

---

[⬆ К содержанию](#содержание)

### 4. Возникшие замечания и их решение

| Ситуация | Что я увидел | Что делать |
|---|---|---|
| Порт `8082` и `ufw` (скрины 17, 25) | Правила для `8082` нет, но сайт открылся с хоста | Учитывать, что опубликованные Docker порты обходят правила `ufw`; сейчас доступ ограничен привязкой к `192.168.56.10` |
| Сообщения `nftables` (скрин 11) | `No such file or directory` при удалении таблиц | Служба запустилась и работает, действий не потребовалось |
| `known_hosts` при `scp` (скрин 49) | Не удалось создать `.ssh` в профиле Windows | Сверять отпечаток ключа и задать в SSH-конфиге доступный путь `UserKnownHostsFile` |
| Git (скрины 49–50) | Файлы скопированы в `infra/docker/` | Добавить их в коммит и отправить на GitHub |

---

[⬆ К содержанию](#содержание)

### 5. Итог десятой части

За 26 декабря я:

1. Установил Docker Engine и Compose из официального репозитория.
2. Запустил сайт в контейнере на порту `8082`, не затронув `8080` и `8081`.
3. Проверил, что файлы сайта доступны контейнеру только на чтение.
4. Отработал `restart`, `stop`, `start` и просмотр журналов.
5. Собрал образ `savanna-story-bapoto-promo:1.0`.
6. Скопировал конфигурации в `infra/docker/` и сделал снимок машины.

[⬆ К содержанию](#содержание)

### 6. Чему я научился

Я понял разницу между образом и контейнером: образ собирается по `Dockerfile`, а контейнер запускается из него и пересоздаётся без потери файлов сайта, потому что они лежат на хосте. Compose позволяет описать запуск одним файлом и повторить его.


---

[⬆ К содержанию](#содержание) · [← Предыдущий отчёт](report-stage-1-09-incident.md) · [Следующий отчёт →](report-stage-2-11-CI_CD_final.md)
