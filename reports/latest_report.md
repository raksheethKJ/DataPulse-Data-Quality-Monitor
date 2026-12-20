# Data Quality Report — orders_pipeline
- **Run (UTC):** 20261220T073625Z
- **Rows Scanned:** 5 | **Quarantined:** 3
- **Status:** FAIL (5 checks)

| Check | Status | Details |
|---|---|---|
| `schema_required_columns` | PASS | All required columns present |
| `uniqueness` | FAIL | 1 duplicate rows on ['order_id'] |
| `not_null:order_id` | PASS | 0/5 nulls (0.0%, threshold 5.0%) |
| `not_null:customer_id` | FAIL | 1/5 nulls (20.0%, threshold 5.0%) |
| `not_null:amount` | PASS | 0/5 nulls (0.0%, threshold 5.0%) |
| `not_null:created_at` | PASS | 0/5 nulls (0.0%, threshold 5.0%) |
| `range:amount` | FAIL | 1 rows outside {'min': 0.01, 'max': 1000000.0} |
| `allowed_values:status` | FAIL | 1 rows not in ['PENDING', 'PAID', 'SHIPPED', 'CANCELLED'] |
| `freshness:created_at` | FAIL | 1 rows older than 48h or unparseable |
