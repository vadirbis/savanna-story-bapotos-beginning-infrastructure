## Часть 4. Безопасный доступ: SSH-ключи, настройка `sshd`, пользователь `deploy`, файервол `ufw`

> **Проект:** Savanna Story: Bapoto's Beginning — DevOps-инфраструктура  
> **Репозиторий:** `vadirbis/savanna-story-bapotos-beginning-infrastructure`  
> **Период выполнения:** 17 декабря 2026 года  
> **Инструменты:** Git Bash (MINGW64), OpenSSH, Windows PowerShell, Visual Studio Code, nano 7.2, ufw, nftables, iptables, sudo/visudo, Nginx, Oracle VM VirtualBox  
> **Итог:** я настроил вход по ключу на `web01` и `data01`, запретил вход по паролю и под root по SSH, создал пользователя `deploy` с ограниченным `sudo`, включил `ufw` на обеих машинах и сделал снимки `02-secure-access`.

### 1. Что я сделал на этом этапе

- создал пару ключей `ed25519` с парольной фразой и добавил открытый ключ на обе машины;
- настроил файл `config` с короткими именами `web01`, `data01`, `web01-deploy`;
- ужесточил `sshd` через `/etc/ssh/sshd_config.d/10-bapoto.conf`;
- создал пользователя `deploy` без пароля;
- включил файервол и разрешил SSH только из сети `192.168.56.0/24`;
- нашёл правила `ufw` в `nft` и `iptables`;
- сохранил конфигурацию SSH в `infra/ssh/`;
- установил Nginx и разрешил `deploy` только проверку конфигурации и перезагрузку Nginx;
- провёл итоговые проверки и сделал снимки.

### 2. Хронология

Сначала я настроил ключи и проверил вход по ним, и только потом отключил пароли. Затем создал `deploy`, настроил `ufw`, изучил созданные правила, сохранил конфиг в репозиторий, ограничил `sudo` и сделал финальные проверки. После каждого опасного изменения я проверял вход из Git Bash на Windows.

### 3. Подробный ход работы

#### Часть A. SSH-ключи и файл `config`

##### 105 · `105_ssh.png` — создаю пару ключей

![105](screenshots/105_ssh.png)

```bash
mkdir -p ssh
ls -ld ssh
ssh-keygen -t ed25519 -f /c/Projects/ssh/bapoto_ed25519 -C "irbis@bapoto-lab"
```

Ключ `-t` задаёт тип, `-f` — путь к файлу, `-C` — комментарий. Я задал парольную фразу. Ключи лежат в `C:\Projects\ssh`, вне репозитория.

##### 106 · `106_ssh.png` — проверяю файлы ключей

![106](screenshots/106_ssh.png)

```bash
ls -l /c/Projects/ssh/
cat /c/Projects/ssh/bapoto_ed25519.pub
```

`bapoto_ed25519` — закрытый ключ, он остаётся только у меня. `bapoto_ed25519.pub` — открытый, его можно передавать на серверы.

##### 107 · `107_ssh.png` — добавляю открытый ключ на серверы

![107](screenshots/107_ssh.png)

```bash
cat /c/Projects/ssh/bapoto_ed25519.pub | ssh irbis@192.168.56.10 "mkdir -p ~/.ssh && chmod 700 ~/.ssh && cat >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys"
```

Ту же команду я выполнил для `192.168.56.20`. Она дописывает ключ в `authorized_keys` и выставляет права `700` на каталог и `600` на файл. Здесь вход ещё по паролю.

##### 108 · `108_ssh.png` — проверяю вход по ключу

![108](screenshots/108_ssh.png)

```bash
ssh -i /c/Projects/ssh/bapoto_ed25519 irbis@192.168.56.10 "hostname; whoami"
```

На обеих машинах SSH спросил парольную фразу ключа, а не пароль пользователя. Вывод: `web01`/`irbis` и `data01`/`irbis`.

##### 109 · `109_ssh.png` — создаю файл `config`

![109](screenshots/109_ssh.png)

```bash
touch config
ls -la
```

В каталоге появился пустой `config` рядом с ключами.

##### 110 · `110_ssh.png` — описываю хосты

![110](screenshots/110_ssh.png)

```text
Host web01
    HostName 192.168.56.10
    User irbis
    IdentityFile /c/Projects/ssh/bapoto_ed25519
    IdentitiesOnly yes

Host data01
    HostName 192.168.56.20
    User irbis
    IdentityFile /c/Projects/ssh/bapoto_ed25519
    IdentitiesOnly yes
```

`IdentitiesOnly yes` заставляет использовать только указанный ключ.

##### 111 · `111_ssh.png` — проверяю `web01` через `config`

![111](screenshots/111_ssh.png)

```bash
ssh -F /c/Projects/ssh/config web01 "hostname; whoami"
```

Ключ `-F` указывает мой файл конфигурации. Вход выполнен.

##### 112 · `112_ssh.png` — проверяю `data01` через `config`

![112](screenshots/112_ssh.png)

```bash
ssh -F /c/Projects/ssh/config data01 "hostname; whoami"
```

Вход выполнен.

##### 113 · `113_ssh.png` — вхожу в интерактивную сессию

![113](screenshots/113_ssh.png)

```bash
ssh -F /c/Projects/ssh/config web01
ssh -F /c/Projects/ssh/config data01
```

На `web01` я проверил `hostname` и вышел, после чего началось подключение к `data01`.

##### 114 · `114_ssh.png` — проверяю сессию на `data01`

![114](screenshots/114_ssh.png)

`hostname` вывел `data01`.

**Результат:** вход по ключу работает на обеих машинах.

---

#### Часть B. Настройка `sshd` на `web01`

##### 115 · `115_ssh.png` — проверяю синтаксис и каталог настроек

![115](screenshots/115_ssh.png)

```bash
sudo sshd -t
ls -la /etc/ssh/sshd_config.d/
```

`sshd -t` ничего не вывел, значит ошибок нет. В каталоге один файл `50-cloud-init.conf`.

##### 116 · `116_ssh.png` — смотрю действующие настройки до изменений

![116](screenshots/116_ssh.png)

```bash
sudo sshd -T | grep -E '^(passwordauthentication|kbdinteractiveauthentication|permitrootlogin|pubkeyauthentication|maxauthtries)'
```

`sshd -T` показывает итоговую конфигурацию: `passwordauthentication yes`, `permitrootlogin without-password`, `maxauthtries 6`.

##### 117 · `117_ssh.png` — нахожу, где включены пароли

![117](screenshots/117_ssh.png)

```bash
sudo cat /etc/ssh/sshd_config.d/50-cloud-init.conf
```

В файле `PasswordAuthentication yes`.

##### 118 · `118_ssh.png` — создаю `10-bapoto.conf`

![118](screenshots/118_ssh.png)

```bash
sudo nano /etc/ssh/sshd_config.d/10-bapoto.conf
```
```text
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin no
PubkeyAuthentication yes
MaxAuthTries 3
```

**Почему в `sshd_config.d` побеждает первое значение**

`sshd` для большинства параметров запоминает первое встреченное значение, а повторные игнорирует. Строка `Include` в `/etc/ssh/sshd_config` на Ubuntu стоит в начале файла, а файлы из `sshd_config.d` читаются по алфавиту. Поэтому `10-bapoto.conf` читается раньше `50-cloud-init.conf`, и мой `PasswordAuthentication no` перекрывает `yes`. Файл с именем `99-...` здесь не сработал бы.

##### 119 · `119_ssh.png` — проверяю новые значения

![119](screenshots/119_ssh.png)

```bash
sudo sshd -t
sudo sshd -T | grep -E '^(passwordauthentication|kbdinteractiveauthentication|permitrootlogin|pubkeyauthentication|maxauthtries)'
```

Теперь: `passwordauthentication no`, `kbdinteractiveauthentication no`, `permitrootlogin no`, `pubkeyauthentication yes`, `maxauthtries 3`.

##### 120 · `120_ssh.png` — проверяю, что не потерял доступ

![120](screenshots/120_ssh.png)

```bash
ssh -F /c/Projects/ssh/config web01 "hostname; whoami"
```

Вход по ключу работает.

##### 121 · `121_ssh.png` — проверяю, что пароль отклоняется

![121](screenshots/121_ssh.png)

```bash
ssh -F /c/Projects/ssh/config -o PubkeyAuthentication=no -o PreferredAuthentications=password web01
```

Ответ `Permission denied (publickey)`: сервер принимает только ключ.

**Почему ключи надёжнее паролей**

- Пароль можно подобрать перебором или угадать, а подобрать закрытый ключ `ed25519` практически невозможно.
- Закрытый ключ не передаётся на сервер: клиент лишь доказывает подписью, что владеет им. Сервер хранит только открытый ключ.
- Парольная фраза защищает файл ключа, если его украдут.
- Пароли часто повторяют на разных сервисах, а ключ можно отозвать, удалив строку из `authorized_keys`.

---

#### Часть C. Настройка `sshd` на `data01`

##### 122 · `122_ssh.png` — смотрю настройки `data01`

![122](screenshots/122_ssh.png)

Я вошёл по паролю и выполнил те же проверки: `sshd -t`, список `sshd_config.d`, `sshd -T`, `cat 50-cloud-init.conf`. Исходные значения такие же, как на `web01`.

##### 123 · `123_ssh.png` — создаю `10-bapoto.conf`

![123](screenshots/123_ssh.png)

```text
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin no
PubkeyAuthentication yes
MaxAuthTries 3
```

Содержимое то же, что на `web01`.

##### 124 · `124_ssh.png` — проверяю результат

![124](screenshots/124_ssh.png)

```bash
sudo sshd -t
sudo sshd -T | grep -E '^(passwordauthentication|kbdinteractiveauthentication|permitrootlogin|pubkeyauthentication|maxauthtries)'
```

Все пять параметров приняли нужные значения.

##### 125 · `125_ssh.png` — проверяю вход по ключу и по паролю

![125](screenshots/125_ssh.png)

По ключу вход выполнен, попытка входа по паролю получила `Permission denied (publickey)`.

**Результат:** на обеих машинах вход по паролю и под root по SSH отключён.

---

#### Часть D. Пользователь `deploy`

##### 126 · `126_ssh.png` — создаю пользователя

![126](screenshots/126_ssh.png)

```bash
id deploy
sudo adduser --disabled-password --gecos "" deploy
id deploy
```

Сначала пользователя не было. `--disabled-password` создаёт учётную запись без пароля, `--gecos ""` пропускает вопросы об имени. Получен `uid=1001`, в группе `sudo` его нет.

##### 127 · `127_ssh.png` — создаю каталог `.ssh`

![127](screenshots/127_ssh.png)

```bash
sudo mkdir -p /home/deploy/.ssh && sudo chown deploy:deploy /home/deploy/.ssh && sudo chmod 700 /home/deploy/.ssh
```

##### 128 · `128_ssh.png` — копирую `authorized_keys`

![128](screenshots/128_ssh.png)

```bash
sudo cp /home/irbis/.ssh/authorized_keys /home/deploy/.ssh/authorized_keys
sudo chown deploy:deploy /home/deploy/.ssh/authorized_keys
sudo chmod 600 /home/deploy/.ssh/authorized_keys
```

##### 129 · `129_ssh.png` — проверяю владельца и права

![129](screenshots/129_ssh.png)

```bash
sudo ls -ld /home/deploy/.ssh && sudo ls -l /home/deploy/.ssh/authorized_keys
```

Каталог `drwx------`, файл `-rw-------`, владелец `deploy`.

##### 130 · `130_ssh.png` — добавляю `web01-deploy` в `config`

![130](screenshots/130_ssh.png)

```text
Host web01-deploy
    HostName 192.168.56.10
    User deploy
    IdentityFile /c/Projects/ssh/bapoto_ed25519
    IdentitiesOnly yes
```

##### 131 · `131_ssh.png` — вхожу под `deploy`

![131](screenshots/131_ssh.png)

```bash
ssh -F /c/Projects/ssh/config web01-deploy "hostname; whoami; id"
```

**Результат:** `deploy` входит по ключу на `web01` и не имеет обычных прав `sudo`.

---

#### Часть E. Файервол `ufw`

##### 132 · `132_ssh.png` — проверяю `web01` перед настройкой

![132](screenshots/132_ssh.png)

```bash
command -v systemctl
sudo ufw status verbose
```

`systemctl` находится в `/usr/bin/systemctl`, файервол `inactive`.

##### 133 · `133_ssh.png` — проверяю `data01`

![133](screenshots/133_ssh.png)

Результат тот же: `ufw` неактивен.

##### 134 · `134_ssh.png` — смотрю нумерованные правила `web01`

![134](screenshots/134_ssh.png)

```bash
sudo ufw status numbered
```

`Status: inactive`.

##### 135 · `135_ssh.png` — смотрю нумерованные правила `data01`

![135](screenshots/135_ssh.png)

Тоже `Status: inactive`.

##### 136 · `136_ssh.png` — закрываю входящие по умолчанию

![136](screenshots/136_ssh.png)

```bash
sudo ufw default deny incoming
```

**Почему «всё закрыто, открываем нужное»**

При таком подходе всё, что я не разрешил явно, недоступно. Если я установлю новую службу и забуду про файервол, она не окажется открытой в сеть. Список разрешений короткий, и его легко проверить. При обратном подходе пришлось бы заранее угадать всё, что нужно закрыть.

##### 137 · `137_ssh.png` — разрешаю исходящие

![137](screenshots/137_ssh.png)

```bash
sudo ufw default allow outgoing
```

Сервер сам может ходить в сеть, например за обновлениями.

##### 138 · `138_ssh.png` — открываю SSH для своей сети

![138](screenshots/138_ssh.png)

```bash
sudo ufw allow from 192.168.56.0/24 to any port 22 proto tcp
```

SSH доступен только из Host-only сети.

##### 139 · `139_ssh.png` — проверяю правило до включения

![139](screenshots/139_ssh.png)

```bash
sudo ufw show added
```

Правило на месте, значит включение не отрежет мне доступ.

##### 140 · `140_ssh.png` — включаю `ufw`

![140](screenshots/140_ssh.png)

```bash
sudo ufw enable
sudo ufw status verbose
```

Статус `active`, по умолчанию `deny (incoming), allow (outgoing)`, разрешён `22/tcp` из `192.168.56.0/24`. Из этого следует, что вход через проброс портов `2222` и `2223` правилом больше не разрешён: такие соединения приходят с адреса `10.0.2.2`.

##### 141 · `141_ssh.png` — проверяю вход на `web01`

![141](screenshots/141_ssh.png)

```bash
ssh -F /c/Projects/ssh/config web01 "hostname; whoami"
```

Доступ сохранён.

##### 142 · `142_ssh.png` — настраиваю `ufw` на `data01`

![142](screenshots/142_ssh.png)

```bash
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow from 192.168.56.0/24 to any port 22 proto tcp
sudo ufw show added
sudo ufw enable
sudo ufw status verbose
```

##### 143 · `143_ssh.png` — проверяю вход на `data01`

![143](screenshots/143_ssh.png)

```bash
ssh -F /c/Projects/ssh/config data01 "hostname; whoami"
```

**Результат:** файервол включён на обеих машинах, SSH по Host-only сети работает.

---

#### Часть F. Где лежат правила `ufw`: `nft` и `iptables`

##### 144 · `144_nft.png` — вывожу правила `web01`

![144](screenshots/144_nft.png)

```bash
sudo nft list ruleset
```

Начало таблицы `table ip filter`: цепочки `ufw-before-*` с правилами для `lo`, установленных соединений и ICMP.

##### 145 · `145_nft.png` — цепочки `ufw-after-*` и `INPUT`

![145](screenshots/145_nft.png)

Видны правила логирования `[UFW BLOCK]` и начало цепочки `INPUT` с `policy drop`.

##### 146 · `146_nft.png` — базовые цепочки

![146](screenshots/146_nft.png)

`INPUT` и `FORWARD` имеют `policy drop`, `OUTPUT` — `policy accept`. Базовые цепочки передают пакеты в цепочки `ufw`.

##### 147 · `147_nft.png` — нахожу своё правило

![147](screenshots/147_nft.png)

```text
chain ufw-user-input {
    ip saddr 192.168.56.0/24 tcp dport 22 counter packets 2 bytes 104 accept
}
```

**Где я нашёл правила `ufw`**

В `nft list ruleset`: таблица `ip filter`, цепочка `ufw-user-input`. Путь пакета: `INPUT` → `ufw-before-input` → `ufw-user-input`. Счётчик `packets 2` показывает, что правило уже срабатывало. Ниже начинается таблица `ip6 filter`.

##### 148 · `148_nft.png` — правила IPv6

![148](screenshots/148_nft.png)

Цепочки `ufw6-before-output`, `ufw6-before-forward`, начало `ufw6-after-input`: в основном служебные правила ICMPv6.

##### 149 · `149_nft.png` — служебные цепочки IPv6

![149](screenshots/149_nft.png)

Цепочки `ufw6-after-*`, `ufw6-track-*` и `INPUT` с `policy drop`.

##### 150 · `150_nft.png` — базовые цепочки IPv6

![150](screenshots/150_nft.png)

Политики такие же, как для IPv4. `ufw6-user-input` пуста: по IPv6 входящий SSH не разрешён.

##### 151 · `151_nft.png` — конец вывода на `web01`

![151](screenshots/151_nft.png)

Цепочки `ufw6-user-*` и конец таблицы.

##### 152 · `152_nft.png` — вывожу правила `data01`

![152](screenshots/152_nft.png)

```bash
sudo nft list ruleset
```

Структура та же, что на `web01`.

##### 153 · `153_nft.png` — конец вывода на `data01`

![153](screenshots/153_nft.png)

Конец таблицы `ip6 filter`.

##### 154 · `154_ip.png` — проверяю версию `iptables` на `web01`

![154](screenshots/154_ip.png)

```bash
sudo iptables --version
```

`v1.8.10 (nf_tables)`: команда `iptables` работает поверх `nftables`, поэтому оба инструмента показывают одни и те же правила.

##### 155 · `155_ip.png` — версия на `data01`

![155](screenshots/155_ip.png)

Тоже `v1.8.10 (nf_tables)`.

##### 156 · `156_ip.png` — смотрю своё правило на `data01`

![156](screenshots/156_ip.png)

```bash
sudo iptables -S ufw-user-input
```
```text
-A ufw-user-input -s 192.168.56.0/24 -p tcp -m tcp --dport 22 -j ACCEPT
```

##### 157 · `157_ip.png` — то же на `web01`

![157](screenshots/157_ip.png)

Правило совпадает: это та же строка, что я видел в `nft`, в синтаксисе `iptables`.

##### 158 · `158_ip.png` — проверяю IPv6 на `data01`

![158](screenshots/158_ip.png)

```bash
sudo ip6tables -S ufw6-user-input
```

Есть только объявление цепочки, правил нет.

##### 159 · `159_ip.png` — проверяю IPv6 на `web01`

![159](screenshots/159_ip.png)

То же самое.

**Результат:** я нашёл своё правило `ufw` двумя способами: через `nft` и через `iptables`.

---

#### Часть G. Конфигурация SSH в репозитории

##### 160 · `160_ssh.png` — вывожу конфиг `web01`

![160](screenshots/160_ssh.png)

```bash
sudo cat /etc/ssh/sshd_config.d/10-bapoto.conf
```

##### 161 · `161_ssh.png` — вывожу конфиг `data01`

![161](screenshots/161_ssh.png)

Содержимое совпадает, поэтому в репозитории достаточно одного файла.

##### 162 · `162_ssh.png` — проверяю `infra/ssh`

![162](screenshots/162_ssh.png)

```bash
cd /c/Projects/savanna-story-bapotos-beginning-infrastructure
ls -la infra/ssh/
```

Пока там только `.gitkeep`.

##### 163 · `163_ssh.png` — открываю новый файл

![163](screenshots/163_ssh.png)

```bash
code infra/ssh/sshd-10-bapoto.conf
```

Перед этим я ещё раз вывел конфиг на `web01`.

##### 164 · `164_ssh.png` — переношу настройки в VS Code

![164](screenshots/164_ssh.png)

Я записал те же пять строк в `infra/ssh/sshd-10-bapoto.conf`.

##### 165 · `165_ssh.png` — сверяю с `data01`

![165](screenshots/165_ssh.png)

Я ещё раз вывел `10-bapoto.conf` на `data01`: значения те же.

##### 166 · `166_ssh.png` — добавляю перевод строки в конце

![166](screenshots/166_ssh.png)

В конце файла теперь есть перевод строки.

##### 167 · `167_ssh.png` — считаю строки

![167](screenshots/167_ssh.png)

```bash
wc -l infra/ssh/sshd-10-bapoto.conf
```

Результат — `5`.

##### 168 · `168_ssh.png` — проверяю содержимое

![168](screenshots/168_ssh.png)

```bash
cat infra/ssh/sshd-10-bapoto.conf
```

**Результат:** конфигурация сохранена в рабочей копии репозитория. Закрытый ключ туда не попал.

---

#### Часть H. Ограниченный `sudo` для `deploy`

##### 169 · `169_ssh.png` — проверяю `sudo` под `deploy`

![169](screenshots/169_ssh.png)

```bash
sudo -l
whoami
```

`sudo` запросил пароль, а его у `deploy` нет, поэтому попытки не прошли.

##### 170 · `170_nginx.png` — устанавливаю Nginx на `web01`

![170](screenshots/170_nginx.png)

```bash
sudo apt update
sudo apt install nginx
```

##### 171 · `171_nginx.png` — узнаю полные пути

![171](screenshots/171_nginx.png)

```bash
command -v nginx
command -v systemctl
```

`/usr/sbin/nginx` и `/usr/bin/systemctl`. В правилах `sudo` нужны полные пути.

##### 172 · `172_nginx.png` — пишу правило через `visudo`

![172](screenshots/172_nginx.png)

```bash
sudo visudo -f /etc/sudoers.d/deploy
```
```text
deploy ALL=(root) NOPASSWD: /usr/sbin/nginx -t, /usr/bin/systemctl reload nginx
```

**Зачем ограничивать `sudo`**

`deploy` нужен только для выкладки: проверить конфигурацию Nginx и перечитать её. Если ключ этой учётной записи украдут или в скрипте будет ошибка, полный root получить по этому правилу нельзя. Это принцип наименьших привилегий. `visudo` проверяет синтаксис и не даёт сломать `sudo` опечаткой.

##### 173 · `173_nginx.png` — запускаю проверки

![173](screenshots/173_nginx.png)

```bash
sudo nginx -t
sudo visudo -c
```

Конфигурация Nginx корректна.

##### 174 · `174_nginx.png` — исправляю права файла

![174](screenshots/174_nginx.png)

```bash
sudo chmod 440 /etc/sudoers.d/deploy
```

`visudo -c` сообщил `bad permissions, should be mode 0440`, я исправил права.

##### 175 · `175_nginx.png` — повторяю проверку

![175](screenshots/175_nginx.png)

```bash
sudo visudo -c
```

Все файлы `parsed OK`.

##### 176 · `176_ssh.png` — смотрю права `deploy`

![176](screenshots/176_ssh.png)

```bash
sudo -l -U deploy
```

Разрешены только две команды.

##### 177 · `177_ssh.png` — проверяю разрешённые команды

![177](screenshots/177_ssh.png)

```bash
sudo -n /usr/sbin/nginx -t
sudo -n /usr/bin/systemctl reload nginx
```

`-n` запрещает запрашивать пароль. Проверка конфигурации прошла, `reload` выполнился без сообщений об ошибке.

##### 178 · `178_ssh.png` — проверяю запрещённую команду

![178](screenshots/178_ssh.png)

```bash
sudo -n true
```

Ответ `a password is required`: всё остальное `deploy` без пароля запустить не может.

**Результат:** ограничение работает.

---

#### Часть I. Итоговые проверки и снимки

##### 179 · `179_final.png` — проверяю все входы

![179](screenshots/179_final.png)

```bash
ssh -F /c/Projects/ssh/config web01 "hostname; whoami"
ssh -F /c/Projects/ssh/config data01 "hostname; whoami"
ssh -F /c/Projects/ssh/config web01-deploy "hostname; whoami"
```

Все три входа по ключу работают, обе попытки по паролю отклонены.

##### 180 · `180_final.png` — проверяю порт 22 из PowerShell

![180](screenshots/180_final.png)

```powershell
Test-NetConnection 192.168.56.10 -Port 22
Test-NetConnection 192.168.56.20 -Port 22
```

Оба раза `TcpTestSucceeded: True`.

##### 181 · `181_final.png` — делаю снимок `web01`

![181](screenshots/181_final.png)

Имя и описание снимка — `02-secure-access`.

##### 182 · `182_final.png` — делаю снимок `data01`

![182](screenshots/182_final.png)

Снимок с тем же именем.

**Результат:** защищённое состояние обеих машин можно восстановить из снимков.

---

### 4. Возникшие замечания и их решение

| Ситуация | Что я увидел | Как решил |
|---|---|---|
| Пароли включены в `50-cloud-init.conf` | `PasswordAuthentication yes` | Создал `10-bapoto.conf`, который читается раньше |
| `sudo -l` под `deploy` (скриншот 169) | Запрос пароля, которого нет | Проверил права из-под `irbis`: `sudo -l -U deploy` |
| Права файла в `sudoers.d` (скриншот 174) | `bad permissions` | `chmod 440` |

### 5. Итог четвёртой части

1. Вход на `web01` и `data01` выполняется по ключу `ed25519` с парольной фразой.
2. Вход по паролю и под root по SSH отключён.
3. Создан пользователь `deploy`, ему разрешены только `nginx -t` и `reload nginx`.
4. `ufw` закрывает входящие, SSH открыт только из `192.168.56.0/24`. Порт 80 для Nginx пока не открыт.
5. Конфигурация `sshd` сохранена в `infra/ssh/sshd-10-bapoto.conf`.
6. Сделаны снимки `02-secure-access`.

### 6. Чему я научился

Я научился отключать пароли так, чтобы не потерять доступ: сначала проверить ключ, потом менять настройки и сразу проверять вход и отказ. Разобрался, в каком порядке `sshd` читает файлы настроек, как выдавать минимальные права через `sudoers.d` и как правила `ufw` выглядят внутри `nftables` и `iptables`.



---


