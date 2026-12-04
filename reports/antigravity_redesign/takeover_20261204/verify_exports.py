"""Independent SQL checks on actual Playwright downloads for this evidence run."""
from pathlib import Path
import hashlib
import json
import sqlite3

import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]


def main() -> None:
    downloads = OUT/'browser_acceptance/downloads'
    connection = sqlite3.connect(f'file:{(ROOT/"database/vn2.sqlite3").as_posix()}?mode=ro', uri=True)
    def query(sql, params=()):
        return pd.read_sql_query(sql, connection, params=params)
    rows = []
    for path in sorted(downloads.glob('*.csv')):
        frame = pd.read_csv(path)
        assert not frame.empty
        rows.append({'file':path.name,'rows':len(frame),'columns':list(frame.columns),
                     'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
    for filename, experiment in [('orders_original.csv','EXP02'),('orders_empty_view.csv','EXP02'),('advanced_orders.csv','EXP01')]:
        frame = pd.read_csv(downloads/filename)
        rid = query('SELECT run_id FROM SimulationRuns WHERE experiment_id=? AND scope=?',(experiment,'official_test')).iloc[0,0]
        expected = query('SELECT store_id,product_id,quantity FROM PurchaseOrders WHERE run_id=? '
                         'AND decision_week=(SELECT MIN(decision_week) FROM PurchaseOrders WHERE run_id=?)',(rid,rid))
        matched = frame.merge(expected,left_on=['Store','Product'],right_on=['store_id','product_id'],validate='one_to_one')
        assert len(matched)==len(expected)==len(frame)
        np.testing.assert_array_equal(matched.Orders,matched.quantity)
        assert frame.Orders.ge(0).all() and np.equal(frame.Orders,np.floor(frame.Orders)).all()
    assert (downloads/'orders_original.csv').read_bytes()==(downloads/'orders_empty_view.csv').read_bytes()
    history = pd.read_csv(downloads/'history_filtered.csv')
    expected = query("SELECT week_start,units FROM WeeklySales WHERE store_id=? AND product_id=? AND split='historical' ORDER BY week_start",(0,182))
    assert history.store_id.eq(0).all() and history.product_id.eq(182).all()
    np.testing.assert_array_equal(history.sort_values('week_start').units,expected.units)
    forecast = pd.read_csv(downloads/'forecast.csv')
    assert set(forecast.horizon)=={1,2,3}
    for row in forecast.itertuples():
        expected = query('SELECT prediction FROM Forecasts f JOIN SimulationRuns s USING(run_id) WHERE s.experiment_id=? '
                         'AND f.store_id=? AND f.product_id=? AND target_week=? AND horizon=? AND quantile=-1',
                         ('EXP06S',0,182,str(row.target_week),int(row.horizon)))
        assert len(expected)==1
        np.testing.assert_allclose(row.prediction,expected.iloc[0,0],rtol=0,atol=1e-10)
    for name in ['all_models.csv','comparison.csv']:
        frame = pd.read_csv(downloads/name)
        assert len(frame)==query("SELECT COUNT(*) FROM SimulationRuns WHERE scope='official_test'").iloc[0,0]
        for row in frame.itertuples():
            expected = query('SELECT SUM(holding_cost+shortage_cost) cost FROM SimulationResults v JOIN SimulationRuns s USING(run_id) '
                             'WHERE s.experiment_id=? AND s.scope=? AND week_start BETWEEN s.score_start AND s.score_end',
                             (row.experiment_id,'official_test')).iloc[0,0]
            np.testing.assert_allclose(row.total_cost,expected,rtol=0,atol=1e-8)
    inventory = pd.read_csv(downloads/'inventory.csv')
    rid = query("SELECT run_id FROM SimulationRuns WHERE experiment_id='EXP05S' AND scope='official_test'").iloc[0,0]
    expected = query('SELECT v.store_id,v.product_id,i.end_inventory,v.lost_sales,v.holding_cost,v.shortage_cost '
                     'FROM SimulationResults v JOIN InventoryStates i ON i.run_id=v.run_id AND i.store_id=v.store_id '
                     'AND i.product_id=v.product_id AND i.as_of_week=v.week_start WHERE v.run_id=? AND v.week_start=?',
                     (rid,'2024-04-15'))
    matched = inventory.merge(expected,on=['store_id','product_id'],suffixes=('_csv','_sql'),validate='one_to_one')
    for field in ['end_inventory','lost_sales','holding_cost','shortage_cost']:
        np.testing.assert_allclose(matched[field+'_csv'],matched[field+'_sql'],rtol=0,atol=1e-10)
    connection.close()
    result = {'status':'passed','files':rows,'checks':['all downloads nonempty','three submissions match SQL',
              'empty view export unchanged','history selection and values match SQL','forecast H1-H3 match SQL',
              'two full comparison costs match SQL','inventory values and component costs match SQL']}
    with (OUT/'csv_verification.json').open('x',encoding='utf-8') as handle:
        json.dump(result,handle,ensure_ascii=False,indent=2)
    print('Verified browser CSV files:',len(rows))


if __name__=='__main__':
    main()
