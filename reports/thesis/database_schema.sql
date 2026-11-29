-- SQLite >= 3.37 (STRICT). Dates are business-week Mondays, not ingestion times.
CREATE TABLE IF NOT EXISTS SchemaInfo (
    singleton INTEGER PRIMARY KEY CHECK(singleton=1),
    version INTEGER NOT NULL,
    schema_sha256 TEXT NOT NULL
) STRICT;
CREATE TABLE IF NOT EXISTS ImportBatches (
    batch_id TEXT PRIMARY KEY,
    fingerprint TEXT NOT NULL UNIQUE,
    imported_at TEXT NOT NULL,
    options_json TEXT NOT NULL CHECK(json_valid(options_json)),
    summary_json TEXT NOT NULL CHECK(json_valid(summary_json))
) STRICT;
CREATE TABLE IF NOT EXISTS Artifacts (
    artifact_id INTEGER PRIMARY KEY,
    relative_path TEXT NOT NULL,
    sha256 TEXT NOT NULL CHECK(length(sha256)=64),
    kind TEXT NOT NULL CHECK(kind IN ('raw','processed','generated','model','protocol','source')),
    batch_id TEXT NOT NULL REFERENCES ImportBatches(batch_id),
    UNIQUE(relative_path,sha256)
) STRICT;
CREATE TABLE IF NOT EXISTS Weeks (
    week_start TEXT PRIMARY KEY CHECK(length(week_start)=10 AND date(week_start,'+0 days') IS week_start AND strftime('%w',week_start)='1'),
    split TEXT NOT NULL CHECK(split IN ('historical','official_test','projection')),
    UNIQUE(week_start,split)
) STRICT;
CREATE TABLE IF NOT EXISTS Stores (
    store_id INTEGER PRIMARY KEY,
    store_format INTEGER NOT NULL,
    format_code INTEGER NOT NULL,
    source_artifact_id INTEGER NOT NULL REFERENCES Artifacts(artifact_id)
) STRICT;
CREATE TABLE IF NOT EXISTS Products (
    product_id INTEGER PRIMARY KEY,
    product_group INTEGER NOT NULL,
    division INTEGER NOT NULL,
    department INTEGER NOT NULL,
    department_group INTEGER NOT NULL,
    source_artifact_id INTEGER NOT NULL REFERENCES Artifacts(artifact_id)
) STRICT;
CREATE TABLE IF NOT EXISTS StoreProducts (
    store_id INTEGER NOT NULL REFERENCES Stores(store_id),
    product_id INTEGER NOT NULL REFERENCES Products(product_id),
    template_ordinal INTEGER NOT NULL UNIQUE CHECK(template_ordinal>=0),
    source_artifact_id INTEGER NOT NULL REFERENCES Artifacts(artifact_id),
    PRIMARY KEY(store_id,product_id)
) STRICT;
CREATE TABLE IF NOT EXISTS WeeklySales (
    store_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    week_start TEXT NOT NULL,
    split TEXT NOT NULL CHECK(split IN ('historical','official_test')),
    units INTEGER CHECK(units>=0), -- NULL = missing; 0 = observed zero
    source_artifact_id INTEGER NOT NULL REFERENCES Artifacts(artifact_id),
    PRIMARY KEY(store_id,product_id,week_start),
    FOREIGN KEY(store_id,product_id) REFERENCES StoreProducts(store_id,product_id),
    FOREIGN KEY(week_start,split) REFERENCES Weeks(week_start,split)
) STRICT;
CREATE TABLE IF NOT EXISTS StockAvailability (
    store_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    week_start TEXT NOT NULL,
    split TEXT NOT NULL CHECK(split IN ('historical','official_test')),
    in_stock INTEGER CHECK(in_stock IN (0,1)), -- NULL = unknown, not False
    source_artifact_id INTEGER NOT NULL REFERENCES Artifacts(artifact_id),
    PRIMARY KEY(store_id,product_id,week_start),
    FOREIGN KEY(store_id,product_id) REFERENCES StoreProducts(store_id,product_id),
    FOREIGN KEY(week_start,split) REFERENCES Weeks(week_start,split)
) STRICT;
CREATE TABLE IF NOT EXISTS RawInitialStates (
    store_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    as_of_week TEXT NOT NULL REFERENCES Weeks(week_start),
    start_inventory INTEGER NOT NULL CHECK(start_inventory>=0),
    served INTEGER NOT NULL CHECK(served>=0),
    missed_sales INTEGER NOT NULL CHECK(missed_sales>=0),
    end_inventory INTEGER NOT NULL CHECK(end_inventory>=0),
    transit_w1 INTEGER NOT NULL CHECK(transit_w1>=0),
    transit_w2 INTEGER NOT NULL CHECK(transit_w2>=0),
    holding_cost REAL NOT NULL CHECK(holding_cost>=0 AND holding_cost<=1e308),
    shortage_cost REAL NOT NULL CHECK(shortage_cost>=0 AND shortage_cost<=1e308),
    cumulative_holding REAL NOT NULL CHECK(cumulative_holding>=0 AND cumulative_holding<=1e308),
    cumulative_shortage REAL NOT NULL CHECK(cumulative_shortage>=0 AND cumulative_shortage<=1e308),
    source_artifact_id INTEGER NOT NULL REFERENCES Artifacts(artifact_id),
    PRIMARY KEY(store_id,product_id,as_of_week),
    FOREIGN KEY(store_id,product_id) REFERENCES StoreProducts(store_id,product_id)
    -- Do not impose start-served=end on source initialization placeholders.
) STRICT;
CREATE TABLE IF NOT EXISTS Models (
    model_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    family TEXT NOT NULL,
    version_scope TEXT NOT NULL CHECK(version_scope IN ('algorithm','final','rolling_oof')),
    training_cutoff TEXT REFERENCES Weeks(week_start),
    config_json TEXT NOT NULL CHECK(json_valid(config_json)),
    source_artifact_id INTEGER NOT NULL REFERENCES Artifacts(artifact_id)
) STRICT;
CREATE TABLE IF NOT EXISTS ModelArtifacts (
    model_id TEXT NOT NULL REFERENCES Models(model_id),
    artifact_id INTEGER NOT NULL REFERENCES Artifacts(artifact_id),
    horizon INTEGER NOT NULL CHECK(horizon BETWEEN 1 AND 3),
    fit_cutoff TEXT NOT NULL REFERENCES Weeks(week_start),
    PRIMARY KEY(model_id,artifact_id)
) STRICT;
CREATE TABLE IF NOT EXISTS InventoryPolicies (
    policy_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    parameters_json TEXT NOT NULL CHECK(json_valid(parameters_json)),
    source_artifact_id INTEGER NOT NULL REFERENCES Artifacts(artifact_id)
) STRICT;
CREATE TABLE IF NOT EXISTS SimulationRuns (
    run_id TEXT PRIMARY KEY,
    source_run_id TEXT NOT NULL,
    experiment_id TEXT NOT NULL,
    primary_model_id TEXT NOT NULL REFERENCES Models(model_id),
    policy_id TEXT NOT NULL REFERENCES InventoryPolicies(policy_id),
    scope TEXT NOT NULL CHECK(scope IN ('official_test','historical_oof')),
    flags_mode TEXT NOT NULL CHECK(flags_mode IN ('updated','frozen_week0','historical')),
    lead_time INTEGER CHECK(lead_time>=0),
    review_period INTEGER CHECK(review_period>0),
    holding_rate REAL CHECK(holding_rate>=0 AND holding_rate<=1e308),
    shortage_rate REAL CHECK(shortage_rate>=0 AND shortage_rate<=1e308),
    score_start TEXT NOT NULL REFERENCES Weeks(week_start),
    score_end TEXT NOT NULL REFERENCES Weeks(week_start),
    seed INTEGER,
    git_commit TEXT,
    source_artifact_id INTEGER NOT NULL REFERENCES Artifacts(artifact_id),
    batch_id TEXT NOT NULL REFERENCES ImportBatches(batch_id),
    CHECK(score_start<=score_end),
    UNIQUE(source_run_id,experiment_id),
    UNIQUE(run_id,policy_id)
) STRICT;
CREATE TABLE IF NOT EXISTS RunModels (
    run_id TEXT NOT NULL,
    model_id TEXT NOT NULL REFERENCES Models(model_id),
    policy_id TEXT NOT NULL,
    role TEXT NOT NULL CHECK(role IN ('primary','quantile_auxiliary')),
    PRIMARY KEY(run_id,model_id,policy_id),
    FOREIGN KEY(run_id,policy_id) REFERENCES SimulationRuns(run_id,policy_id)
) STRICT;
CREATE TABLE IF NOT EXISTS RunArtifacts (
    run_id TEXT NOT NULL REFERENCES SimulationRuns(run_id),
    artifact_id INTEGER NOT NULL REFERENCES Artifacts(artifact_id),
    PRIMARY KEY(run_id,artifact_id)
) STRICT;
CREATE TABLE IF NOT EXISTS Forecasts (
    run_id TEXT NOT NULL,
    model_id TEXT NOT NULL,
    policy_id TEXT NOT NULL,
    store_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    forecast_origin TEXT NOT NULL REFERENCES Weeks(week_start),
    target_week TEXT NOT NULL REFERENCES Weeks(week_start),
    horizon INTEGER NOT NULL CHECK(horizon BETWEEN 1 AND 3),
    quantile REAL NOT NULL CHECK(quantile=-1 OR (quantile>0 AND quantile<1)),
    prediction REAL CHECK(prediction>=0 AND prediction<=1e308),
    prediction_raw REAL CHECK(prediction_raw>=0 AND prediction_raw<=1e308),
    fit_cutoff TEXT REFERENCES Weeks(week_start),
    flags_available_through TEXT NOT NULL REFERENCES Weeks(week_start),
    generated_at TEXT, -- Actual event timestamp if recorded; never invent one for OOF.
    source_artifact_id INTEGER NOT NULL REFERENCES Artifacts(artifact_id),
    CHECK(julianday(target_week)-julianday(forecast_origin)=7*horizon),
    CHECK(fit_cutoff IS NULL OR fit_cutoff<=forecast_origin),
    CHECK(flags_available_through<=forecast_origin),
    PRIMARY KEY(run_id,model_id,policy_id,store_id,product_id,forecast_origin,horizon,quantile),
    FOREIGN KEY(run_id,model_id,policy_id) REFERENCES RunModels(run_id,model_id,policy_id),
    FOREIGN KEY(store_id,product_id) REFERENCES StoreProducts(store_id,product_id)
) STRICT;
CREATE TABLE IF NOT EXISTS InventoryStates (
    run_id TEXT NOT NULL,
    model_id TEXT NOT NULL,
    policy_id TEXT NOT NULL,
    store_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    as_of_week TEXT NOT NULL REFERENCES Weeks(week_start),
    end_inventory INTEGER NOT NULL CHECK(end_inventory>=0),
    cumulative_holding REAL NOT NULL CHECK(cumulative_holding>=0 AND cumulative_holding<=1e308),
    cumulative_shortage REAL NOT NULL CHECK(cumulative_shortage>=0 AND cumulative_shortage<=1e308),
    source_artifact_id INTEGER NOT NULL REFERENCES Artifacts(artifact_id),
    PRIMARY KEY(run_id,store_id,product_id,as_of_week),
    FOREIGN KEY(run_id,model_id,policy_id) REFERENCES RunModels(run_id,model_id,policy_id),
    FOREIGN KEY(store_id,product_id) REFERENCES StoreProducts(store_id,product_id)
) STRICT;
CREATE TABLE IF NOT EXISTS InventoryPipeline (
    run_id TEXT NOT NULL,
    store_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    as_of_week TEXT NOT NULL,
    arrival_week TEXT NOT NULL REFERENCES Weeks(week_start),
    quantity INTEGER NOT NULL CHECK(quantity>=0),
    CHECK(arrival_week>as_of_week),
    PRIMARY KEY(run_id,store_id,product_id,as_of_week,arrival_week),
    FOREIGN KEY(run_id,store_id,product_id,as_of_week) REFERENCES InventoryStates(run_id,store_id,product_id,as_of_week)
) STRICT;
CREATE TABLE IF NOT EXISTS PurchaseOrders (
    run_id TEXT NOT NULL,
    model_id TEXT NOT NULL,
    policy_id TEXT NOT NULL,
    store_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    decision_week TEXT NOT NULL REFERENCES Weeks(week_start),
    forecast_origin TEXT NOT NULL REFERENCES Weeks(week_start),
    arrival_week TEXT NOT NULL REFERENCES Weeks(week_start),
    quantity INTEGER NOT NULL CHECK(quantity>=0),
    recorded_at TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status='simulated'),
    source_artifact_id INTEGER NOT NULL REFERENCES Artifacts(artifact_id),
    CHECK(julianday(decision_week)-julianday(forecast_origin)=7),
    CHECK(arrival_week>=decision_week),
    PRIMARY KEY(run_id,store_id,product_id,decision_week),
    FOREIGN KEY(run_id,model_id,policy_id) REFERENCES RunModels(run_id,model_id,policy_id),
    FOREIGN KEY(store_id,product_id) REFERENCES StoreProducts(store_id,product_id)
) STRICT;
CREATE TABLE IF NOT EXISTS SimulationResults (
    run_id TEXT NOT NULL,
    model_id TEXT NOT NULL,
    policy_id TEXT NOT NULL,
    store_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    week_start TEXT NOT NULL,
    simulation_week INTEGER NOT NULL CHECK(simulation_week BETWEEN 1 AND 8),
    receipts INTEGER NOT NULL CHECK(receipts>=0),
    start_inventory INTEGER NOT NULL CHECK(start_inventory>=0),
    demand INTEGER NOT NULL CHECK(demand>=0),
    served INTEGER NOT NULL CHECK(served>=0),
    lost_sales INTEGER NOT NULL CHECK(lost_sales>=0),
    holding_cost REAL NOT NULL CHECK(holding_cost>=0 AND holding_cost<=1e308),
    shortage_cost REAL NOT NULL CHECK(shortage_cost>=0 AND shortage_cost<=1e308),
    source_artifact_id INTEGER NOT NULL REFERENCES Artifacts(artifact_id),
    CHECK(served+lost_sales=demand AND served<=start_inventory),
    PRIMARY KEY(run_id,store_id,product_id,week_start),
    FOREIGN KEY(run_id,model_id,policy_id) REFERENCES RunModels(run_id,model_id,policy_id),
    FOREIGN KEY(run_id,store_id,product_id,week_start) REFERENCES InventoryStates(run_id,store_id,product_id,as_of_week)
) STRICT;
CREATE TABLE IF NOT EXISTS ExperimentMetrics (
    run_id TEXT NOT NULL,
    model_id TEXT NOT NULL,
    policy_id TEXT NOT NULL,
    metric_name TEXT NOT NULL,
    scope TEXT NOT NULL CHECK(scope IN ('official_score','setup','forecast','quantile','historical_oof')),
    horizon INTEGER NOT NULL CHECK(horizon BETWEEN 0 AND 3), -- 0 = pooled/not applicable
    quantile REAL NOT NULL CHECK(quantile=-1 OR (quantile>0 AND quantile<1)),
    period_start TEXT NOT NULL REFERENCES Weeks(week_start),
    period_end TEXT NOT NULL REFERENCES Weeks(week_start),
    value REAL CHECK(abs(value)<=1e308),
    unit TEXT NOT NULL,
    sample_count INTEGER CHECK(sample_count>=0),
    source_artifact_id INTEGER NOT NULL REFERENCES Artifacts(artifact_id),
    CHECK(period_start<=period_end),
    PRIMARY KEY(run_id,model_id,policy_id,metric_name,scope,horizon,quantile),
    FOREIGN KEY(run_id,model_id,policy_id) REFERENCES RunModels(run_id,model_id,policy_id)
) STRICT;
CREATE INDEX IF NOT EXISTS ix_storeproducts_product ON StoreProducts(product_id,store_id);
CREATE INDEX IF NOT EXISTS ix_sales_split_week ON WeeklySales(split,week_start,store_id,product_id);
CREATE INDEX IF NOT EXISTS ix_stock_split_week ON StockAvailability(split,week_start,store_id,product_id);
CREATE INDEX IF NOT EXISTS ix_forecasts_lookup ON Forecasts(run_id,store_id,product_id,target_week,horizon);
CREATE INDEX IF NOT EXISTS ix_forecasts_model ON Forecasts(model_id,forecast_origin);
CREATE INDEX IF NOT EXISTS ix_states_week ON InventoryStates(run_id,as_of_week);
CREATE INDEX IF NOT EXISTS ix_results_week ON SimulationResults(run_id,week_start);
CREATE INDEX IF NOT EXISTS ix_orders_arrival ON PurchaseOrders(run_id,arrival_week);
CREATE INDEX IF NOT EXISTS ix_metrics_compare ON ExperimentMetrics(scope,metric_name,horizon,run_id);
CREATE VIEW IF NOT EXISTS HistoricalObservations AS
SELECT s.store_id,s.product_id,s.week_start,s.units,a.in_stock
FROM WeeklySales s LEFT JOIN StockAvailability a USING(store_id,product_id,week_start)
WHERE s.split='historical';
CREATE VIEW IF NOT EXISTS InventoryPositions AS
SELECT s.*,s.end_inventory+COALESCE((SELECT SUM(p.quantity) FROM InventoryPipeline p
 WHERE p.run_id=s.run_id AND p.store_id=s.store_id AND p.product_id=s.product_id AND p.as_of_week=s.as_of_week),0) AS inventory_position
FROM InventoryStates s;
CREATE VIEW IF NOT EXISTS RunCostSummary AS
SELECT r.run_id,r.primary_model_id AS model_id,r.policy_id,
 SUM(v.holding_cost+v.shortage_cost) AS total_cost,
 SUM(v.holding_cost) AS holding_cost,SUM(v.shortage_cost) AS shortage_cost,
 SUM(v.lost_sales) AS lost_sales,1.0*SUM(v.served)/NULLIF(SUM(v.demand),0) AS fill_rate,
 AVG(s.end_inventory) AS average_inventory
FROM SimulationRuns r JOIN SimulationResults v ON v.run_id=r.run_id
JOIN InventoryStates s ON s.run_id=v.run_id AND s.store_id=v.store_id AND s.product_id=v.product_id AND s.as_of_week=v.week_start
WHERE v.week_start BETWEEN r.score_start AND r.score_end
GROUP BY r.run_id,r.primary_model_id,r.policy_id;
