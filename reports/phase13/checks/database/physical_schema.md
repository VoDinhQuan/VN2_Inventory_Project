# Physical schema inventory — introspected SQLite

Schema PK ordinal >0 là thành phần khóa chính; INTEGER PRIMARY KEY cũng không nullable dù PRAGMA notnull có thể là 0. Composite FK đọc theo id/seq trong JSON.

## Artifacts

| Column | Type | NOT NULL flag | PK ordinal | Default |
|---|---|---|---|---|
| artifact_id | INTEGER | 0 | 1 | None |
| relative_path | TEXT | 1 | 0 | None |
| sha256 | TEXT | 1 | 0 | None |
| kind | TEXT | 1 | 0 | None |
| batch_id | TEXT | 1 | 0 | None |

Foreign keys: `[{"id": 0, "seq": 0, "table": "ImportBatches", "from": "batch_id", "to": "batch_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}]`

## ExperimentMetrics

| Column | Type | NOT NULL flag | PK ordinal | Default |
|---|---|---|---|---|
| run_id | TEXT | 1 | 1 | None |
| model_id | TEXT | 1 | 2 | None |
| policy_id | TEXT | 1 | 3 | None |
| metric_name | TEXT | 1 | 4 | None |
| scope | TEXT | 1 | 5 | None |
| horizon | INTEGER | 1 | 6 | None |
| quantile | REAL | 1 | 7 | None |
| period_start | TEXT | 1 | 0 | None |
| period_end | TEXT | 1 | 0 | None |
| value | REAL | 0 | 0 | None |
| unit | TEXT | 1 | 0 | None |
| sample_count | INTEGER | 0 | 0 | None |
| source_artifact_id | INTEGER | 1 | 0 | None |

Foreign keys: `[{"id": 0, "seq": 0, "table": "RunModels", "from": "run_id", "to": "run_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 0, "seq": 1, "table": "RunModels", "from": "model_id", "to": "model_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 0, "seq": 2, "table": "RunModels", "from": "policy_id", "to": "policy_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 1, "seq": 0, "table": "Artifacts", "from": "source_artifact_id", "to": "artifact_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 2, "seq": 0, "table": "Weeks", "from": "period_end", "to": "week_start", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 3, "seq": 0, "table": "Weeks", "from": "period_start", "to": "week_start", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}]`

## Forecasts

| Column | Type | NOT NULL flag | PK ordinal | Default |
|---|---|---|---|---|
| run_id | TEXT | 1 | 1 | None |
| model_id | TEXT | 1 | 2 | None |
| policy_id | TEXT | 1 | 3 | None |
| store_id | INTEGER | 1 | 4 | None |
| product_id | INTEGER | 1 | 5 | None |
| forecast_origin | TEXT | 1 | 6 | None |
| target_week | TEXT | 1 | 0 | None |
| horizon | INTEGER | 1 | 7 | None |
| quantile | REAL | 1 | 8 | None |
| prediction | REAL | 0 | 0 | None |
| prediction_raw | REAL | 0 | 0 | None |
| fit_cutoff | TEXT | 0 | 0 | None |
| flags_available_through | TEXT | 1 | 0 | None |
| generated_at | TEXT | 0 | 0 | None |
| source_artifact_id | INTEGER | 1 | 0 | None |

Foreign keys: `[{"id": 0, "seq": 0, "table": "StoreProducts", "from": "store_id", "to": "store_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 0, "seq": 1, "table": "StoreProducts", "from": "product_id", "to": "product_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 1, "seq": 0, "table": "RunModels", "from": "run_id", "to": "run_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 1, "seq": 1, "table": "RunModels", "from": "model_id", "to": "model_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 1, "seq": 2, "table": "RunModels", "from": "policy_id", "to": "policy_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 2, "seq": 0, "table": "Artifacts", "from": "source_artifact_id", "to": "artifact_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 3, "seq": 0, "table": "Weeks", "from": "flags_available_through", "to": "week_start", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 4, "seq": 0, "table": "Weeks", "from": "fit_cutoff", "to": "week_start", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 5, "seq": 0, "table": "Weeks", "from": "target_week", "to": "week_start", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 6, "seq": 0, "table": "Weeks", "from": "forecast_origin", "to": "week_start", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}]`

## ImportBatches

| Column | Type | NOT NULL flag | PK ordinal | Default |
|---|---|---|---|---|
| batch_id | TEXT | 1 | 1 | None |
| fingerprint | TEXT | 1 | 0 | None |
| imported_at | TEXT | 1 | 0 | None |
| options_json | TEXT | 1 | 0 | None |
| summary_json | TEXT | 1 | 0 | None |

Foreign keys: `[]`

## InventoryPipeline

| Column | Type | NOT NULL flag | PK ordinal | Default |
|---|---|---|---|---|
| run_id | TEXT | 1 | 1 | None |
| store_id | INTEGER | 1 | 2 | None |
| product_id | INTEGER | 1 | 3 | None |
| as_of_week | TEXT | 1 | 4 | None |
| arrival_week | TEXT | 1 | 5 | None |
| quantity | INTEGER | 1 | 0 | None |

Foreign keys: `[{"id": 0, "seq": 0, "table": "InventoryStates", "from": "run_id", "to": "run_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 0, "seq": 1, "table": "InventoryStates", "from": "store_id", "to": "store_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 0, "seq": 2, "table": "InventoryStates", "from": "product_id", "to": "product_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 0, "seq": 3, "table": "InventoryStates", "from": "as_of_week", "to": "as_of_week", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 1, "seq": 0, "table": "Weeks", "from": "arrival_week", "to": "week_start", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}]`

## InventoryPolicies

| Column | Type | NOT NULL flag | PK ordinal | Default |
|---|---|---|---|---|
| policy_id | TEXT | 1 | 1 | None |
| name | TEXT | 1 | 0 | None |
| parameters_json | TEXT | 1 | 0 | None |
| source_artifact_id | INTEGER | 1 | 0 | None |

Foreign keys: `[{"id": 0, "seq": 0, "table": "Artifacts", "from": "source_artifact_id", "to": "artifact_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}]`

## InventoryStates

| Column | Type | NOT NULL flag | PK ordinal | Default |
|---|---|---|---|---|
| run_id | TEXT | 1 | 1 | None |
| model_id | TEXT | 1 | 0 | None |
| policy_id | TEXT | 1 | 0 | None |
| store_id | INTEGER | 1 | 2 | None |
| product_id | INTEGER | 1 | 3 | None |
| as_of_week | TEXT | 1 | 4 | None |
| end_inventory | INTEGER | 1 | 0 | None |
| cumulative_holding | REAL | 1 | 0 | None |
| cumulative_shortage | REAL | 1 | 0 | None |
| source_artifact_id | INTEGER | 1 | 0 | None |

Foreign keys: `[{"id": 0, "seq": 0, "table": "StoreProducts", "from": "store_id", "to": "store_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 0, "seq": 1, "table": "StoreProducts", "from": "product_id", "to": "product_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 1, "seq": 0, "table": "RunModels", "from": "run_id", "to": "run_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 1, "seq": 1, "table": "RunModels", "from": "model_id", "to": "model_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 1, "seq": 2, "table": "RunModels", "from": "policy_id", "to": "policy_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 2, "seq": 0, "table": "Artifacts", "from": "source_artifact_id", "to": "artifact_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 3, "seq": 0, "table": "Weeks", "from": "as_of_week", "to": "week_start", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}]`

## ModelArtifacts

| Column | Type | NOT NULL flag | PK ordinal | Default |
|---|---|---|---|---|
| model_id | TEXT | 1 | 1 | None |
| artifact_id | INTEGER | 1 | 2 | None |
| horizon | INTEGER | 1 | 0 | None |
| fit_cutoff | TEXT | 1 | 0 | None |

Foreign keys: `[{"id": 0, "seq": 0, "table": "Weeks", "from": "fit_cutoff", "to": "week_start", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 1, "seq": 0, "table": "Artifacts", "from": "artifact_id", "to": "artifact_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 2, "seq": 0, "table": "Models", "from": "model_id", "to": "model_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}]`

## Models

| Column | Type | NOT NULL flag | PK ordinal | Default |
|---|---|---|---|---|
| model_id | TEXT | 1 | 1 | None |
| name | TEXT | 1 | 0 | None |
| family | TEXT | 1 | 0 | None |
| version_scope | TEXT | 1 | 0 | None |
| training_cutoff | TEXT | 0 | 0 | None |
| config_json | TEXT | 1 | 0 | None |
| source_artifact_id | INTEGER | 1 | 0 | None |

Foreign keys: `[{"id": 0, "seq": 0, "table": "Artifacts", "from": "source_artifact_id", "to": "artifact_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 1, "seq": 0, "table": "Weeks", "from": "training_cutoff", "to": "week_start", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}]`

## Products

| Column | Type | NOT NULL flag | PK ordinal | Default |
|---|---|---|---|---|
| product_id | INTEGER | 0 | 1 | None |
| product_group | INTEGER | 1 | 0 | None |
| division | INTEGER | 1 | 0 | None |
| department | INTEGER | 1 | 0 | None |
| department_group | INTEGER | 1 | 0 | None |
| source_artifact_id | INTEGER | 1 | 0 | None |

Foreign keys: `[{"id": 0, "seq": 0, "table": "Artifacts", "from": "source_artifact_id", "to": "artifact_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}]`

## PurchaseOrders

| Column | Type | NOT NULL flag | PK ordinal | Default |
|---|---|---|---|---|
| run_id | TEXT | 1 | 1 | None |
| model_id | TEXT | 1 | 0 | None |
| policy_id | TEXT | 1 | 0 | None |
| store_id | INTEGER | 1 | 2 | None |
| product_id | INTEGER | 1 | 3 | None |
| decision_week | TEXT | 1 | 4 | None |
| forecast_origin | TEXT | 1 | 0 | None |
| arrival_week | TEXT | 1 | 0 | None |
| quantity | INTEGER | 1 | 0 | None |
| recorded_at | TEXT | 1 | 0 | None |
| status | TEXT | 1 | 0 | None |
| source_artifact_id | INTEGER | 1 | 0 | None |

Foreign keys: `[{"id": 0, "seq": 0, "table": "StoreProducts", "from": "store_id", "to": "store_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 0, "seq": 1, "table": "StoreProducts", "from": "product_id", "to": "product_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 1, "seq": 0, "table": "RunModels", "from": "run_id", "to": "run_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 1, "seq": 1, "table": "RunModels", "from": "model_id", "to": "model_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 1, "seq": 2, "table": "RunModels", "from": "policy_id", "to": "policy_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 2, "seq": 0, "table": "Artifacts", "from": "source_artifact_id", "to": "artifact_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 3, "seq": 0, "table": "Weeks", "from": "arrival_week", "to": "week_start", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 4, "seq": 0, "table": "Weeks", "from": "forecast_origin", "to": "week_start", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 5, "seq": 0, "table": "Weeks", "from": "decision_week", "to": "week_start", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}]`

## RawInitialStates

| Column | Type | NOT NULL flag | PK ordinal | Default |
|---|---|---|---|---|
| store_id | INTEGER | 1 | 1 | None |
| product_id | INTEGER | 1 | 2 | None |
| as_of_week | TEXT | 1 | 3 | None |
| start_inventory | INTEGER | 1 | 0 | None |
| served | INTEGER | 1 | 0 | None |
| missed_sales | INTEGER | 1 | 0 | None |
| end_inventory | INTEGER | 1 | 0 | None |
| transit_w1 | INTEGER | 1 | 0 | None |
| transit_w2 | INTEGER | 1 | 0 | None |
| holding_cost | REAL | 1 | 0 | None |
| shortage_cost | REAL | 1 | 0 | None |
| cumulative_holding | REAL | 1 | 0 | None |
| cumulative_shortage | REAL | 1 | 0 | None |
| source_artifact_id | INTEGER | 1 | 0 | None |

Foreign keys: `[{"id": 0, "seq": 0, "table": "StoreProducts", "from": "store_id", "to": "store_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 0, "seq": 1, "table": "StoreProducts", "from": "product_id", "to": "product_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 1, "seq": 0, "table": "Artifacts", "from": "source_artifact_id", "to": "artifact_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 2, "seq": 0, "table": "Weeks", "from": "as_of_week", "to": "week_start", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}]`

## RunArtifacts

| Column | Type | NOT NULL flag | PK ordinal | Default |
|---|---|---|---|---|
| run_id | TEXT | 1 | 1 | None |
| artifact_id | INTEGER | 1 | 2 | None |

Foreign keys: `[{"id": 0, "seq": 0, "table": "Artifacts", "from": "artifact_id", "to": "artifact_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 1, "seq": 0, "table": "SimulationRuns", "from": "run_id", "to": "run_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}]`

## RunModels

| Column | Type | NOT NULL flag | PK ordinal | Default |
|---|---|---|---|---|
| run_id | TEXT | 1 | 1 | None |
| model_id | TEXT | 1 | 2 | None |
| policy_id | TEXT | 1 | 3 | None |
| role | TEXT | 1 | 0 | None |

Foreign keys: `[{"id": 0, "seq": 0, "table": "SimulationRuns", "from": "run_id", "to": "run_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 0, "seq": 1, "table": "SimulationRuns", "from": "policy_id", "to": "policy_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 1, "seq": 0, "table": "Models", "from": "model_id", "to": "model_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}]`

## SchemaInfo

| Column | Type | NOT NULL flag | PK ordinal | Default |
|---|---|---|---|---|
| singleton | INTEGER | 0 | 1 | None |
| version | INTEGER | 1 | 0 | None |
| schema_sha256 | TEXT | 1 | 0 | None |

Foreign keys: `[]`

## SimulationResults

| Column | Type | NOT NULL flag | PK ordinal | Default |
|---|---|---|---|---|
| run_id | TEXT | 1 | 1 | None |
| model_id | TEXT | 1 | 0 | None |
| policy_id | TEXT | 1 | 0 | None |
| store_id | INTEGER | 1 | 2 | None |
| product_id | INTEGER | 1 | 3 | None |
| week_start | TEXT | 1 | 4 | None |
| simulation_week | INTEGER | 1 | 0 | None |
| receipts | INTEGER | 1 | 0 | None |
| start_inventory | INTEGER | 1 | 0 | None |
| demand | INTEGER | 1 | 0 | None |
| served | INTEGER | 1 | 0 | None |
| lost_sales | INTEGER | 1 | 0 | None |
| holding_cost | REAL | 1 | 0 | None |
| shortage_cost | REAL | 1 | 0 | None |
| source_artifact_id | INTEGER | 1 | 0 | None |

Foreign keys: `[{"id": 0, "seq": 0, "table": "InventoryStates", "from": "run_id", "to": "run_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 0, "seq": 1, "table": "InventoryStates", "from": "store_id", "to": "store_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 0, "seq": 2, "table": "InventoryStates", "from": "product_id", "to": "product_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 0, "seq": 3, "table": "InventoryStates", "from": "week_start", "to": "as_of_week", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 1, "seq": 0, "table": "RunModels", "from": "run_id", "to": "run_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 1, "seq": 1, "table": "RunModels", "from": "model_id", "to": "model_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 1, "seq": 2, "table": "RunModels", "from": "policy_id", "to": "policy_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 2, "seq": 0, "table": "Artifacts", "from": "source_artifact_id", "to": "artifact_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}]`

## SimulationRuns

| Column | Type | NOT NULL flag | PK ordinal | Default |
|---|---|---|---|---|
| run_id | TEXT | 1 | 1 | None |
| source_run_id | TEXT | 1 | 0 | None |
| experiment_id | TEXT | 1 | 0 | None |
| primary_model_id | TEXT | 1 | 0 | None |
| policy_id | TEXT | 1 | 0 | None |
| scope | TEXT | 1 | 0 | None |
| flags_mode | TEXT | 1 | 0 | None |
| lead_time | INTEGER | 0 | 0 | None |
| review_period | INTEGER | 0 | 0 | None |
| holding_rate | REAL | 0 | 0 | None |
| shortage_rate | REAL | 0 | 0 | None |
| score_start | TEXT | 1 | 0 | None |
| score_end | TEXT | 1 | 0 | None |
| seed | INTEGER | 0 | 0 | None |
| git_commit | TEXT | 0 | 0 | None |
| source_artifact_id | INTEGER | 1 | 0 | None |
| batch_id | TEXT | 1 | 0 | None |

Foreign keys: `[{"id": 0, "seq": 0, "table": "ImportBatches", "from": "batch_id", "to": "batch_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 1, "seq": 0, "table": "Artifacts", "from": "source_artifact_id", "to": "artifact_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 2, "seq": 0, "table": "Weeks", "from": "score_end", "to": "week_start", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 3, "seq": 0, "table": "Weeks", "from": "score_start", "to": "week_start", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 4, "seq": 0, "table": "InventoryPolicies", "from": "policy_id", "to": "policy_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 5, "seq": 0, "table": "Models", "from": "primary_model_id", "to": "model_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}]`

## StockAvailability

| Column | Type | NOT NULL flag | PK ordinal | Default |
|---|---|---|---|---|
| store_id | INTEGER | 1 | 1 | None |
| product_id | INTEGER | 1 | 2 | None |
| week_start | TEXT | 1 | 3 | None |
| split | TEXT | 1 | 0 | None |
| in_stock | INTEGER | 0 | 0 | None |
| source_artifact_id | INTEGER | 1 | 0 | None |

Foreign keys: `[{"id": 0, "seq": 0, "table": "Weeks", "from": "week_start", "to": "week_start", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 0, "seq": 1, "table": "Weeks", "from": "split", "to": "split", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 1, "seq": 0, "table": "StoreProducts", "from": "store_id", "to": "store_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 1, "seq": 1, "table": "StoreProducts", "from": "product_id", "to": "product_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 2, "seq": 0, "table": "Artifacts", "from": "source_artifact_id", "to": "artifact_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}]`

## StoreProducts

| Column | Type | NOT NULL flag | PK ordinal | Default |
|---|---|---|---|---|
| store_id | INTEGER | 1 | 1 | None |
| product_id | INTEGER | 1 | 2 | None |
| template_ordinal | INTEGER | 1 | 0 | None |
| source_artifact_id | INTEGER | 1 | 0 | None |

Foreign keys: `[{"id": 0, "seq": 0, "table": "Artifacts", "from": "source_artifact_id", "to": "artifact_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 1, "seq": 0, "table": "Products", "from": "product_id", "to": "product_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 2, "seq": 0, "table": "Stores", "from": "store_id", "to": "store_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}]`

## Stores

| Column | Type | NOT NULL flag | PK ordinal | Default |
|---|---|---|---|---|
| store_id | INTEGER | 0 | 1 | None |
| store_format | INTEGER | 1 | 0 | None |
| format_code | INTEGER | 1 | 0 | None |
| source_artifact_id | INTEGER | 1 | 0 | None |

Foreign keys: `[{"id": 0, "seq": 0, "table": "Artifacts", "from": "source_artifact_id", "to": "artifact_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}]`

## WeeklySales

| Column | Type | NOT NULL flag | PK ordinal | Default |
|---|---|---|---|---|
| store_id | INTEGER | 1 | 1 | None |
| product_id | INTEGER | 1 | 2 | None |
| week_start | TEXT | 1 | 3 | None |
| split | TEXT | 1 | 0 | None |
| units | INTEGER | 0 | 0 | None |
| source_artifact_id | INTEGER | 1 | 0 | None |

Foreign keys: `[{"id": 0, "seq": 0, "table": "Weeks", "from": "week_start", "to": "week_start", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 0, "seq": 1, "table": "Weeks", "from": "split", "to": "split", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 1, "seq": 0, "table": "StoreProducts", "from": "store_id", "to": "store_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 1, "seq": 1, "table": "StoreProducts", "from": "product_id", "to": "product_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}, {"id": 2, "seq": 0, "table": "Artifacts", "from": "source_artifact_id", "to": "artifact_id", "on_update": "NO ACTION", "on_delete": "NO ACTION", "match": "NONE"}]`

## Weeks

| Column | Type | NOT NULL flag | PK ordinal | Default |
|---|---|---|---|---|
| week_start | TEXT | 1 | 1 | None |
| split | TEXT | 1 | 0 | None |

Foreign keys: `[]`
