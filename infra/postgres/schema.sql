
-- Роль приложения становится владельцем создаваемых объектов.

SET ROLE bapoto_app;

-- Таблица HTTP-запросов к веб-сайту.

CREATE TABLE IF NOT EXISTS access_log (

    id          bigserial PRIMARY KEY,

    ts          timestamptz NOT NULL,

    ip          inet        NOT NULL,

    method      text        NOT NULL,

    path        text        NOT NULL,

    status      smallint    NOT NULL,

    bytes       bigint      NOT NULL DEFAULT 0,

    user_agent  text
);

-- Индексы для ускорения аналитических запросов.

CREATE INDEX IF NOT EXISTS idx_access_log_ts

    ON access_log (ts);

CREATE INDEX IF NOT EXISTS idx_access_log_status

    ON access_log (status);

-- Количество запросов и уникальных IP по дням.

CREATE OR REPLACE VIEW v_requests_per_day AS

SELECT

    date_trunc('day', ts) AS day,

    count(*)              AS requests,

    count(DISTINCT ip)    AS unique_ips

FROM access_log

GROUP BY 1

ORDER BY 1;

-- Статистика HTTP-кодов ответа.

CREATE OR REPLACE VIEW v_status_codes AS

SELECT

    status,

    count(*) AS requests

FROM access_log

GROUP BY status

ORDER BY status;

-- 20 наиболее запрашиваемых путей.

CREATE OR REPLACE VIEW v_top_paths AS

SELECT

    path,

    count(*) AS requests

FROM access_log

GROUP BY path

ORDER BY requests DESC

LIMIT 20;

-- Grafana получает только права чтения.

GRANT SELECT ON access_log,

    v_requests_per_day,

    v_status_codes,

    v_top_paths
    
TO grafana_ro;
