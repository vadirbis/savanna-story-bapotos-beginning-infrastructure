
# Изменения конфигурации PostgreSQL на data01

## postgresql.conf

```text
listen_addresses = 'localhost,192.168.56.20'
```

## pg_hba.conf (добавлено в конец)

```text
host    bapoto_stats    bapoto_app    192.168.56.10/32    scram-sha-256
```

## UFW

```text
allow from 192.168.56.10 to any port 5432 proto tcp
```
