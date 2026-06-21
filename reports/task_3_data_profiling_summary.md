# Task 3 Data Profiling Summary

Scope: product profiling is limited to top-level product fields plus `react_data_basic.*` only.

## ip_locations

- Target raw table: `raw.ip_locations_json`
- Source path: `data/input/ip_locations.jsonl`
- Scope: all 9 raw IP-location fields
- Record count: `3239628`
- Column count: `9`
- Possible primary keys: `None detected`
- Relationship candidates: `None detected`
- Non-null mixed-type fields: `0`

### Top Null Counts

| Column | Null count | Non-null count | Null % | Types |
|---|---:|---:|---:|---|
| `city` | 3239628 | 0 | 100.0 | `{"null": 3239628}` |
| `country` | 3239628 | 0 | 100.0 | `{"null": 3239628}` |
| `latitude` | 3239628 | 0 | 100.0 | `{"null": 3239628}` |
| `longitude` | 3239628 | 0 | 100.0 | `{"null": 3239628}` |
| `processed_at` | 3239628 | 0 | 100.0 | `{"null": 3239628}` |
| `region` | 3239628 | 0 | 100.0 | `{"null": 3239628}` |
| `error_message` | 0 | 3239628 | 0.0 | `{"str": 3239628}` |
| `ip` | 0 | 3239628 | 0.0 | `{"str": 3239628}` |
| `status` | 0 | 3239628 | 0.0 | `{"str": 3239628}` |

### Data Type Consistency

All fields have one non-null data type. Nullable fields are expected in raw ingestion.

## product_information

- Target raw table: `raw.product_information_json`
- Source path: `data/input/product_information.jsonl`
- Scope: top-level product fields plus react_data_basic.* only
- Record count: `19417`
- Column count: `44`
- Possible primary keys: `None detected`
- Relationship candidates: `requested_product_id, product_id, react_data_basic.product_id`
- Non-null mixed-type fields: `4`

### Top Null Counts

| Column | Null count | Non-null count | Null % | Types |
|---|---:|---:|---:|---|
| `currency` | 19417 | 0 | 100.0 | `{"null": 19417}` |
| `react_data_basic.material_design` | 19392 | 25 | 99.8712 | `{"null": 19392, "str": 25}` |
| `error_message` | 19177 | 240 | 98.764 | `{"null": 19177, "str": 240}` |
| `failure_reason` | 18382 | 1035 | 94.6696 | `{"null": 18382, "str": 1035}` |
| `react_data_basic.collection_id` | 1574 | 17843 | 8.1063 | `{"null": 1574, "str": 17843}` |
| `react_data_basic.product_type_value` | 1055 | 18362 | 5.4334 | `{"null": 1055, "str": 18362}` |
| `react_data_basic.gold_weight` | 1040 | 18377 | 5.3561 | `{"null": 1040, "str": 18377}` |
| `price` | 1036 | 18381 | 5.3355 | `{"null": 1036, "str": 18381}` |
| `react_data_basic.max_price` | 1036 | 18381 | 5.3355 | `{"null": 1036, "str": 18381}` |
| `react_data_basic.min_price` | 1036 | 18381 | 5.3355 | `{"null": 1036, "str": 18381}` |

### Data Type Consistency

- `category`: `{"int": 4576, "null": 1035, "str": 13806}`
- `react_data_basic.category`: `{"int": 4576, "null": 1035, "str": 13806}`
- `react_data_basic.fixed_silver_weight`: `{"float": 3, "int": 18379, "null": 1035}`
- `react_data_basic.none_metal_weight`: `{"int": 18381, "null": 1035, "str": 1}`
