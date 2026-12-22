#!/usr/bin/env python3

import os
import re
import json
from datetime import datetime

import psycopg2


LOG_FILE = "/var/log/nginx/bapoto_access.log"
ENV_FILE = "/etc/bapoto/db.env"

STATE_DIR = "/var/lib/bapoto"
STATE_FILE = os.path.join(STATE_DIR, "access_log.state")


LOG_PATTERN = re.compile(
    r'(?P<ip>\S+) \S+ \S+ '
    r'\[(?P<time>[^\]]+)\] '
    r'"(?P<method>\S+) (?P<path>\S+) \S+" '
    r'(?P<status>\d{3}) (?P<bytes>\d+|-) '
    r'"[^"]*" "(?P<user_agent>[^"]*)"'
)


def load_db_config():
    config = {}

    with open(ENV_FILE, encoding="utf-8") as file:
        for line in file:
            line = line.strip()

            if not line or line.startswith("#") or "=" not in line:
                continue

            key, value = line.split("=", 1)
            config[key.strip()] = value.strip().strip("\"'")

    return {
        "host": config["DB_HOST"],
        "port": config.get("DB_PORT", "5432"),
        "dbname": config["DB_NAME"],
        "user": config["DB_USER"],
        "password": config["DB_PASSWORD"],
    }


def load_state():
    if not os.path.exists(STATE_FILE):
        return {"inode": None, "offset": 0}

    with open(STATE_FILE, encoding="utf-8") as file:
        return json.load(file)


def save_state(inode, offset):
    os.makedirs(STATE_DIR, mode=0o700, exist_ok=True)

    temporary_file = STATE_FILE + ".tmp"

    with open(temporary_file, "w", encoding="utf-8") as file:
        json.dump({"inode": inode, "offset": offset}, file)

    os.replace(temporary_file, STATE_FILE)


def parse_line(line):
    match = LOG_PATTERN.match(line)

    if not match:
        return None

    data = match.groupdict()

    timestamp = datetime.strptime(
        data["time"], "%d/%b/%Y:%H:%M:%S %z"
    )

    return (
        timestamp,
        data["ip"],
        data["method"],
        data["path"],
        int(data["status"]),
        int(data["bytes"]) if data["bytes"] != "-" else 0,
        data["user_agent"],
    )


def main():
    if not os.path.isfile(LOG_FILE):
        raise FileNotFoundError(LOG_FILE)

    state = load_state()

    with open(LOG_FILE, "rb") as log:
        stat = os.fstat(log.fileno())
        inode = stat.st_ino

        offset = state["offset"]

        if state["inode"] != inode or offset > stat.st_size:
            offset = 0

        log.seek(offset)

        records = []
        new_offset = offset

        while True:
            line_start = log.tell()
            raw_line = log.readline()

            if not raw_line:
                break

            # Не обрабатываем незавершённую строку.
            if not raw_line.endswith(b"\n"):
                break

            new_offset = log.tell()

            line = raw_line.decode(
                "utf-8", errors="replace"
            ).strip()

            if not line:
                continue

            record = parse_line(line)

            if record:
                records.append(record)

        if not records:
            save_state(inode, new_offset)
            print("No new valid log records.")
            return

        connection = psycopg2.connect(**load_db_config())

        try:
            with connection:
                with connection.cursor() as cursor:
                    cursor.executemany(
                        """
                        INSERT INTO access_log
                        (ts, ip, method, path, status, bytes, user_agent)
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                        """,
                        records,
                    )

            save_state(inode, new_offset)

        finally:
            connection.close()

        print(f"Imported {len(records)} log record(s).")


if __name__ == "__main__":
    main()

