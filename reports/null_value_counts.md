# Null Value Counts

Scope: product null counts are limited to top-level product fields plus `react_data_basic.*` only.

## ip_locations

- Target raw table: `raw.ip_locations_json`
- Scope: all 9 raw IP-location fields
- Record count: `3239628`
- Column count: `9`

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

## product_information

- Target raw table: `raw.product_information_json`
- Scope: top-level product fields plus react_data_basic.* only
- Record count: `19417`
- Column count: `44`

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
| `react_data_basic.price` | 1036 | 18381 | 5.3355 | `{"null": 1036, "str": 18381}` |
| `category` | 1035 | 18382 | 5.3304 | `{"int": 4576, "null": 1035, "str": 13806}` |
| `category_name` | 1035 | 18382 | 5.3304 | `{"null": 1035, "str": 18382}` |
| `country_store` | 1035 | 18382 | 5.3304 | `{"null": 1035, "str": 18382}` |
| `crawl_url_strategy` | 1035 | 18382 | 5.3304 | `{"null": 1035, "str": 18382}` |
| `name` | 1035 | 18382 | 5.3304 | `{"null": 1035, "str": 18382}` |
| `product_id` | 1035 | 18382 | 5.3304 | `{"null": 1035, "str": 18382}` |
| `product_name` | 1035 | 18382 | 5.3304 | `{"null": 1035, "str": 18382}` |
| `react_data_basic.attribute_set` | 1035 | 18382 | 5.3304 | `{"null": 1035, "str": 18382}` |
| `react_data_basic.attribute_set_id` | 1035 | 18382 | 5.3304 | `{"int": 18382, "null": 1035}` |
| `react_data_basic.category` | 1035 | 18382 | 5.3304 | `{"int": 4576, "null": 1035, "str": 13806}` |
| `react_data_basic.category_name` | 1035 | 18382 | 5.3304 | `{"null": 1035, "str": 18382}` |
| `react_data_basic.collection` | 1035 | 18382 | 5.3304 | `{"null": 1035, "str": 18382}` |
| `react_data_basic.fixed_silver_weight` | 1035 | 18382 | 5.3304 | `{"float": 3, "int": 18379, "null": 1035}` |
| `react_data_basic.max_price_format` | 1035 | 18382 | 5.3304 | `{"null": 1035, "str": 18382}` |
| `react_data_basic.min_price_format` | 1035 | 18382 | 5.3304 | `{"null": 1035, "str": 18382}` |
| `react_data_basic.name` | 1035 | 18382 | 5.3304 | `{"null": 1035, "str": 18382}` |
| `react_data_basic.none_metal_weight` | 1035 | 18382 | 5.3304 | `{"int": 18381, "null": 1035, "str": 1}` |
| `react_data_basic.product_id` | 1035 | 18382 | 5.3304 | `{"int": 18382, "null": 1035}` |
| `react_data_basic.product_type` | 1035 | 18382 | 5.3304 | `{"null": 1035, "str": 18382}` |
| `react_data_basic.qty` | 1035 | 18382 | 5.3304 | `{"int": 18382, "null": 1035}` |
| `react_data_basic.sku` | 1035 | 18382 | 5.3304 | `{"null": 1035, "str": 18382}` |
| `react_data_basic.store_code` | 1035 | 18382 | 5.3304 | `{"null": 1035, "str": 18382}` |
| `react_data_basic.type_id` | 1035 | 18382 | 5.3304 | `{"null": 1035, "str": 18382}` |
| `resolved_url` | 1035 | 18382 | 5.3304 | `{"null": 1035, "str": 18382}` |
| `sku` | 1035 | 18382 | 5.3304 | `{"null": 1035, "str": 18382}` |
| `store_code` | 1035 | 18382 | 5.3304 | `{"null": 1035, "str": 18382}` |
| `active` | 0 | 19417 | 0.0 | `{"bool": 19417}` |
| `attempts` | 0 | 19417 | 0.0 | `{"list": 19417}` |
| `original_url` | 0 | 19417 | 0.0 | `{"str": 19417}` |
| `requested_product_id` | 0 | 19417 | 0.0 | `{"str": 19417}` |
| `scraped_at` | 0 | 19417 | 0.0 | `{"str": 19417}` |
| `source_url` | 0 | 19417 | 0.0 | `{"str": 19417}` |
| `status` | 0 | 19417 | 0.0 | `{"str": 19417}` |
