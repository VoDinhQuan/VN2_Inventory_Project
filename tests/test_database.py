"""Independent constraint examples plus reconciliation against real frozen VN2 results."""
import json
from pathlib import Path
import sqlite3

import pandas as pd
import pytest

from src.config import ROOT
from src.database import connect, database_path, initialize, transaction
from src.repositories import ObservationRepository, ExperimentRepository
from src.repositories.importer import import_project, insert_frame


@pytest.fixture
def tiny_db(tmp_path):
    """One explicitly synthetic constraint fixture, never a replacement production dataset."""
    path=initialize(tmp_path/'constraints.sqlite3')
    with connect(path) as c, transaction(c):
        c.execute("INSERT INTO ImportBatches VALUES('b','fingerprint','2026-11-28T00:00:00Z','{}','{}')")
        c.execute("INSERT INTO Artifacts VALUES(1,'unit-test-fixture',?,'generated','b')",('a'*64,))
        c.executemany('INSERT INTO Weeks VALUES(?,?)',[(d,'historical' if d<='2024-04-08' else 'official_test') for d in ['2024-04-01','2024-04-08','2024-04-15','2024-04-22','2024-04-29']])
        c.execute('INSERT INTO Stores VALUES(10,1,13,1)')
        c.execute('INSERT INTO Products VALUES(20,30,3,2,1,1)')
        c.execute('INSERT INTO StoreProducts VALUES(10,20,0,1)')
        c.execute("INSERT INTO Models VALUES('m','test','baseline','algorithm',NULL,'{}',1)")
        c.execute("INSERT INTO InventoryPolicies VALUES('p','test','{}',1)")
        c.execute("INSERT INTO SimulationRuns(run_id,source_run_id,experiment_id,primary_model_id,policy_id,scope,flags_mode,lead_time,review_period,holding_rate,shortage_rate,score_start,score_end,source_artifact_id,batch_id) VALUES('r','source','E','m','p','official_test','updated',2,1,0.2,1,'2024-04-15','2024-04-29',1,'b')")
        c.execute("INSERT INTO RunModels VALUES('r','m','p','primary')")
    return path


def forecast_row(**overrides):
    row=dict(run_id='r',model_id='m',policy_id='p',store_id=10,product_id=20,
             forecast_origin='2024-04-08',target_week='2024-04-15',horizon=1,quantile=-1.,prediction=3.,
             fit_cutoff='2024-04-08',flags_available_through='2024-04-08',source_artifact_id=1)
    row.update(overrides)
    return pd.DataFrame([row])


def test_schema_idempotent_and_foreign_keys(tiny_db):
    assert initialize(tiny_db)==tiny_db
    with connect(tiny_db) as c:
        assert c.execute('PRAGMA foreign_keys').fetchone()[0]==1
        with pytest.raises(sqlite3.IntegrityError):
            c.execute("INSERT INTO WeeklySales VALUES(10,999,'2024-04-08','historical',2,1)")


def test_missing_zero_and_false_remain_distinct(tiny_db):
    with connect(tiny_db) as c, transaction(c):
        c.executemany('INSERT INTO WeeklySales VALUES(10,20,?,?,?,1)',[
            ('2024-04-01','historical',None),('2024-04-08','historical',0),('2024-04-15','official_test',7)])
        c.executemany('INSERT INTO StockAvailability VALUES(10,20,?,?,?,1)',[
            ('2024-04-01','historical',None),('2024-04-08','historical',0),('2024-04-15','official_test',1)])
        repo=ObservationRepository(c)
        rows=repo.history()
        assert [(r['units'],r['in_stock']) for r in rows]==[(None,None),(0,0)]
        with pytest.raises(PermissionError):repo.history('2024-04-15')
        test=repo.history('2024-04-15',include_official_test=True,flags_available_through='2024-04-08')
        assert test[-1]['units']==7 and test[-1]['in_stock'] is None
        with pytest.raises(ValueError):repo.history('2024-04-08',flags_available_through='2024-04-15')


@pytest.mark.parametrize('overrides',[
    {'prediction':-1.}, {'prediction':float('inf')}, {'horizon':2},
    {'fit_cutoff':'2024-04-15'}, {'flags_available_through':'2024-04-15'},
    {'model_id':'wrong'}, {'policy_id':'wrong'}, {'product_id':999}, {'quantile':0.},
])
def test_forecast_constraints(tiny_db,overrides):
    with connect(tiny_db) as c:
        with pytest.raises(sqlite3.IntegrityError):
            insert_frame(c,'Forecasts',forecast_row(**overrides))


def test_duplicate_and_bad_calendar_rejected(tiny_db):
    with connect(tiny_db) as c, transaction(c):
        insert_frame(c,'Forecasts',forecast_row())
        with pytest.raises(sqlite3.IntegrityError):insert_frame(c,'Forecasts',forecast_row())
        for invalid in ['2024-04-09','2024-02-30','not-a-date']:
            with pytest.raises(sqlite3.IntegrityError):c.execute('INSERT INTO Weeks VALUES(?,?)',(invalid,'historical'))


def test_transaction_rolls_back_and_no_cartesian_pairs(tiny_db):
    with connect(tiny_db) as c:
        with pytest.raises(sqlite3.IntegrityError):
            with transaction(c):
                c.execute('INSERT INTO Stores VALUES(99,1,13,1)')
                c.execute("INSERT INTO StoreProducts VALUES(99,999,1,1)")
        assert c.execute('SELECT COUNT(*) FROM Stores WHERE store_id=99').fetchone()[0]==0
        assert c.execute('SELECT COUNT(*) FROM StoreProducts').fetchone()[0]==1


def test_inventory_position_and_source_initial_exception(tiny_db):
    with connect(tiny_db) as c, transaction(c):
        # Independent arithmetic: 5 on hand + receipts scheduled 2 and 3 = position 10.
        c.execute("INSERT INTO InventoryStates VALUES('r','m','p',10,20,'2024-04-15',5,1,0,1)")
        c.execute("INSERT INTO InventoryPipeline VALUES('r',10,20,'2024-04-15','2024-04-22',2)")
        c.execute("INSERT INTO InventoryPipeline VALUES('r',10,20,'2024-04-15','2024-04-29',3)")
        assert ExperimentRepository(c).inventory_position('r','2024-04-15')[0]['inventory_position']==10
        c.execute("INSERT INTO RawInitialStates VALUES(10,20,'2024-04-08',0,0,0,5,0,3,0,0,0,0,1)")
        assert ObservationRepository(c).initial_state('2024-04-01')==[]
        assert ObservationRepository(c).initial_state('2024-04-08')[0]['end_inventory']==5


def test_integer_orders_and_no_write_readonly(tiny_db):
    with connect(tiny_db) as c:
        with pytest.raises(sqlite3.IntegrityError):
            c.execute("INSERT INTO PurchaseOrders VALUES('r','m','p',10,20,'2024-04-15','2024-04-08','2024-04-29',1.5,'2026-11-28T00:00Z','simulated',1)")
    with connect(tiny_db,readonly=True) as c:
        assert ExperimentRepository(c).orders("r' OR 1=1 --",'2024-04-15')==[]
        with pytest.raises(sqlite3.OperationalError):c.execute('DELETE FROM Stores')


def test_version_guard_and_paths(tiny_db,monkeypatch):
    monkeypatch.setenv('VN2_DB_PATH','database/example.sqlite3')
    assert database_path()==ROOT/'database/example.sqlite3'
    with connect(tiny_db) as c:
        c.execute('PRAGMA user_version=99')
    with pytest.raises(ValueError,match='version'):initialize(tiny_db)


@pytest.fixture(scope='module')
def real_db(tmp_path_factory):
    path=tmp_path_factory.mktemp('real-vn2')/'real.sqlite3'
    audit=import_project(path)
    return path,audit


def test_real_import_values_costs_and_idempotence(real_db):
    path,audit=real_db
    assert audit['status']=='passed' and audit['reference_unchanged']
    assert audit['counts']['WeeklySales']==98835
    assert audit['counts']['Forecasts']==204858
    assert audit['counts']['PurchaseOrders']==57504
    repeated=import_project(path)
    assert repeated['idempotent_reuse'] and repeated['counts']==audit['counts']
    with connect(path,readonly=True) as c:
        rows=ExperimentRepository(c).costs(audit['source_run_id'])
        by_exp={r['run_id'].rsplit('/',1)[1]:r for r in rows}
        assert by_exp['EXP01']['total_cost']==pytest.approx(4334.)
        assert by_exp['EXP03']['total_cost']==pytest.approx(4012.4)
        assert len(ObservationRepository(c).history())==94043
        orders=ExperimentRepository(c).orders(audit['source_run_id']+'/EXP01','2024-04-15')
        source=pd.read_csv(ROOT/'results/official_test'/audit['source_run_id']/'orders/EXP01/Week 1 - 2024-04-15 - Order.csv')
        assert [tuple(r) for r in orders]==list(source.itertuples(index=False,name=None))


def test_failed_import_rolls_back(tmp_path,monkeypatch):
    import src.repositories.importer as module
    def fail(*args,**kwargs):
        raise RuntimeError('Injected failure before metrics; rollback all imported rows')
    monkeypatch.setattr(module,'_import_metrics',fail)
    path=tmp_path/'failed.sqlite3'
    with pytest.raises(RuntimeError,match='Injected failure'):import_project(path)
    with connect(path,readonly=True) as c:
        assert c.execute('SELECT COUNT(*) FROM WeeklySales').fetchone()[0]==0
        assert c.execute('SELECT COUNT(*) FROM ImportBatches').fetchone()[0]==0
        assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
