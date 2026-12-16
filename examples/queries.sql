-- MySQL patterns — Hisham Ramadan
-- Storefront + campaign reporting queries used in production dashboards.

-- 1) Daily campaign performance with cost per conversation
SELECT
    c.id,
    c.name,
    DATE(m.day)                          AS day,
    SUM(m.spend_egp)                     AS spend_egp,
    SUM(m.conversations)                 AS conversations,
    ROUND(SUM(m.spend_egp) / NULLIF(SUM(m.conversations), 0), 2)
                                         AS cost_per_conversation,
    CASE
        WHEN SUM(m.spend_egp) / NULLIF(SUM(m.conversations), 0) < 16 THEN 'scale'
        WHEN SUM(m.spend_egp) / NULLIF(SUM(m.conversations), 0) > 22 THEN 'pause'
        ELSE 'watch'
    END                                  AS verdict
FROM campaigns c
JOIN campaign_metrics m ON m.campaign_id = c.id
WHERE m.day >= CURDATE() - INTERVAL 7 DAY
GROUP BY c.id, c.name, DATE(m.day)
ORDER BY day DESC, cost_per_conversation ASC;

-- 2) Best-selling products this month (WooCommerce-style schema)
SELECT
    p.post_title                         AS product,
    SUM(oi.quantity)                     AS units_sold,
    SUM(oi.quantity * oi.price_egp)      AS revenue_egp
FROM order_items oi
JOIN orders o   ON o.id = oi.order_id
JOIN posts  p   ON p.ID = oi.product_id
WHERE o.status IN ('processing', 'completed')
  AND o.created_at >= DATE_FORMAT(CURDATE(), '%Y-%m-01')
GROUP BY p.ID, p.post_title
ORDER BY revenue_egp DESC
LIMIT 10;

-- 3) Leads deduplication: keep the newest row per phone number
DELETE l1
FROM leads l1
JOIN leads l2
  ON l1.phone = l2.phone
 AND l1.id < l2.id;

-- 4) Full-text search over Arabic articles with relevance ranking
SELECT id, title,
       MATCH(title, body) AGAINST (? IN NATURAL LANGUAGE MODE) AS score
FROM articles
WHERE MATCH(title, body) AGAINST (? IN NATURAL LANGUAGE MODE)
ORDER BY score DESC
LIMIT 20;

-- 5) Rolling 7-day views per channel (window function)
SELECT
    channel,
    day,
    views,
    SUM(views) OVER (
        PARTITION BY channel
        ORDER BY day
        ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    ) AS views_7d
FROM channel_daily
ORDER BY channel, day;

-- 6) Upsert daily metrics (idempotent import from ad platforms)
INSERT INTO campaign_metrics (campaign_id, day, spend_egp, conversations)
VALUES (?, ?, ?, ?)
ON DUPLICATE KEY UPDATE
    spend_egp     = VALUES(spend_egp),
    conversations = VALUES(conversations);

-- 7) Schema for a small lead-capture table
CREATE TABLE IF NOT EXISTS leads (
    id          BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(120)  NOT NULL,
    phone       VARCHAR(20)   NOT NULL,
    source      VARCHAR(60)   NOT NULL DEFAULT 'landing',
    created_at  TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_phone_source (phone, source),
    KEY idx_created (created_at)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;
