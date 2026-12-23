# Answers

## Q1
| orders   |
|:---------|
| 316981   |

```sql
SELECT COUNT(*) AS orders FROM clean
```

## Q2
| city      | net_gmv     |
|:----------|:------------|
| Bengaluru | 32123771.74 |
| Mumbai    | 29164027.49 |
| Gurugram  | 17017372.66 |
| Hyderabad | 16815852.52 |

```sql
SELECT city, ROUND(SUM(gmv - refunded), 2) AS net_gmv
FROM clean WHERE since_launch
GROUP BY city ORDER BY net_gmv DESC
```

## Q3
| night_share_pct   |
|:------------------|
| 16.89             |

```sql
SELECT ROUND(100 * AVG(night::INT), 2) AS night_share_pct
FROM clean WHERE since_launch
```

## Q4
| night   | aov    |
|:--------|:-------|
| True    | 475.08 |
| False   | 575.3  |

```sql
SELECT night, ROUND(AVG(gmv), 2) AS aov
FROM clean WHERE since_launch
GROUP BY night
```

## Q5
| night   | on_time_pct   |
|:--------|:--------------|
| True    | 80.31         |
| False   | 66.58         |

```sql
SELECT night,
  ROUND(100 * AVG((delivered_minutes <= promised_minutes)::INT), 2) AS on_time_pct
FROM clean WHERE since_launch
GROUP BY night
```

## Q6
| night   | cm_per_order   |
|:--------|:---------------|
| True    | -21.52         |
| False   | 97.17          |

```sql
SELECT night,
  ROUND((SUM(cm) - CASE WHEN night THEN (SELECT SUM(cost) FROM store_cost) ELSE 0 END)
        / COUNT(*), 2) AS cm_per_order
FROM clean WHERE since_launch
GROUP BY night
```

## Q7
| city      | night_cm_per_order   |
|:----------|:---------------------|
| Hyderabad | -52.14               |
| Gurugram  | -50.65               |
| Mumbai    | -9.41                |
| Bengaluru | -1.77                |

```sql
SELECT c.city,
  ROUND((SUM(c.cm) - ANY_VALUE(s.cost)) / COUNT(*), 2) AS night_cm_per_order
FROM clean c JOIN store_cost s ON c.city = s.city
WHERE c.since_launch AND c.night
GROUP BY c.city ORDER BY night_cm_per_order
```

## Q8
| repeat_pct   |
|:-------------|
| 85.72        |

```sql
SELECT ROUND(100 * AVG((n >= 2)::INT), 2) AS repeat_pct
FROM (SELECT customer_id, COUNT(*) AS n FROM clean
      WHERE since_launch AND night GROUP BY customer_id)
```

## Q9
| night   | refund_rate_pct   |
|:--------|:------------------|
| True    | 2.72              |
| False   | 1.81              |

```sql
SELECT night, ROUND(100 * SUM(refunded) / SUM(gmv), 2) AS refund_rate_pct
FROM clean WHERE since_launch GROUP BY night
```

## Q10
| duplicates   |
|:-------------|
| 3702         |

```sql
SELECT COUNT(*) - COUNT(DISTINCT order_id || '|' || status) AS duplicates
FROM orders
```

## Q11
| utc_rows   |
|:-----------|
| 102224     |

```sql
SELECT COUNT(*) AS utc_rows FROM orders WHERE created_at LIKE '%Z'
```

## Q12
| experiment_group   | night_orders_per_user   | lift_pct   |
|:-------------------|:------------------------|:-----------|
| control            | 0.6501                  | 0.0        |
| free_delivery      | 0.7467                  | 14.85      |

```sql
WITH n AS (SELECT customer_id, COUNT(*) AS k FROM clean
           WHERE since_launch AND night GROUP BY customer_id),
g AS (SELECT e.experiment_group, AVG(COALESCE(n.k, 0)) AS per_user
      FROM experiment e LEFT JOIN n ON e.customer_id = n.customer_id
      GROUP BY e.experiment_group)
SELECT experiment_group, ROUND(per_user, 4) AS night_orders_per_user,
  ROUND(100 * (per_user / (SELECT per_user FROM g WHERE experiment_group = 'control') - 1), 2) AS lift_pct
FROM g
```
