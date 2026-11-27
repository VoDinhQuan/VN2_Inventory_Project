"""Independent expected values for parsing, unpivoting, joins and temporal isolation."""
from pathlib import Path
import shutil

import pandas as pd
import pytest

from src.config import DataConfig, KEYS
from src.data_loader import (DataValidationError, VN2DataLoader, convert_table,
                             join_history, read_raw, to_long, validate_calendar)


def test_missing_and_zero_stay_distinct(tmp_path):
    path = tmp_path / "small.csv"
    path.write_text("Store,Product,2024-04-01,2024-04-08\n1,2,0,\n3,4,2,1\n", encoding="utf-8")
    wide = convert_table(read_raw(path), "sales")
    long = to_long(wide, "sales")
    assert len(long) == 4
    assert long.sales.tolist()[:1] == [0]
    assert pd.isna(long.sales.iloc[1])
    assert long.sales.tolist()[2:] == [2, 1]
    assert wide["2024-04-08"].dtype == pd.Int64Dtype()


@pytest.mark.parametrize("text", [
    "Store,Product,2024-04-08,2024-04-08\n1,2,3,4\n",
    "Store,Product,2024-04-08\n1,2\n",
    "Store,Product,2024-04-08\n1,2,3,4\n",
])
def test_malformed_csv_rejected(tmp_path, text):
    path = tmp_path / "invalid.csv"
    path.write_text(text, encoding="utf-8")
    with pytest.raises(DataValidationError):
        read_raw(path)


@pytest.mark.parametrize("value", ["-1", "1.5", "text", "inf", "NA"])
def test_bad_sales_rejected(value):
    raw = pd.DataFrame({"Store": ["1"], "Product": ["2"], "2024-04-08": [value]}, dtype="string")
    with pytest.raises(DataValidationError):
        convert_table(raw, "sales")


def test_flags_false_and_missing_are_not_true():
    raw = pd.DataFrame({"Store": ["1", "2", "3"], "Product": ["4", "5", "6"],
                        "2024-04-08": ["True", "False", pd.NA]}, dtype="string")
    flags = convert_table(raw, "in_stock")
    assert flags["2024-04-08"].iloc[0] == True
    assert flags["2024-04-08"].iloc[1] == False
    assert pd.isna(flags["2024-04-08"].iloc[2])
    raw.loc[0, "2024-04-08"] = "0"
    with pytest.raises(DataValidationError, match="boolean"):
        convert_table(raw, "in_stock")


@pytest.mark.parametrize("columns", [["2024-04-02"], ["2024-04-08", "2024-04-01"],
                                      ["2024-04-01", "2024-04-15"], ["bad"]])
def test_calendar_rejects_nonweekly(columns):
    with pytest.raises(DataValidationError):
        validate_calendar(columns)


def test_join_uses_keys_not_row_positions():
    dates = pd.to_datetime(["2024-04-08", "2024-04-08"])
    sales = pd.DataFrame({"Store": [2, 1], "Product": [20, 10], "date": dates, "sales": [7, 0]})
    flags = pd.DataFrame({"Store": [1, 2], "Product": [10, 20], "date": dates, "in_stock": [False, True]})
    master = pd.DataFrame({"Store": [1, 2], "Product": [10, 20], "Division": [80, 90]})
    joined = join_history(sales, flags, master)
    assert joined.Store.tolist() == [1, 2]
    assert joined.sales.tolist() == [0, 7]
    assert joined.in_stock.tolist() == [False, True]
    assert joined.Division.tolist() == [80, 90]


def test_join_rejects_orphans_and_duplicates():
    sales = pd.DataFrame({"Store": [1], "Product": [2], "date": pd.to_datetime(["2024-04-08"]), "sales": [0]})
    flags = sales.drop(columns="sales").assign(in_stock=True)
    master = pd.DataFrame({"Store": [1], "Product": [2]})
    with pytest.raises(DataValidationError):
        join_history(sales, pd.concat([flags, flags]), master)
    with pytest.raises(DataValidationError):
        join_history(sales, flags.assign(Product=3), master)
    with pytest.raises(DataValidationError):
        join_history(sales, flags, master.assign(Product=3))


def test_test_access_denied_by_default():
    with pytest.raises(PermissionError):
        VN2DataLoader().load_official_test()
    with pytest.raises(ValueError):
        VN2DataLoader().load_history("2024-04-15")


def test_portable_configuration(tmp_path, monkeypatch):
    monkeypatch.setenv("VN2_DATA_DIR", str(tmp_path))
    config = DataConfig.from_env()
    assert config.data_dir == tmp_path
    with pytest.raises(FileNotFoundError):
        VN2DataLoader(config).load_history()


def test_history_does_not_need_test_files_and_ignores_future_flag_values(tmp_path, history):
    original = DataConfig().data_dir
    # Copy real files; no fabricated dataset is used to replace missing inputs.
    for path in original.glob("Week 0*.csv"):
        shutil.copy2(path, tmp_path / path.name)
    path = tmp_path / "Week 0 - In Stock.csv"
    flags = read_raw(path)
    flags.loc[:, "2024-04-15"] = "deliberately_invalid_future_flag"
    flags.to_csv(path, index=False)
    loader = VN2DataLoader(DataConfig(data_dir=tmp_path))
    actual = loader.load_history()
    pd.testing.assert_frame_equal(actual.long, history.long)
    assert not list(tmp_path.glob("Week 1*.csv"))


def test_earlier_cutoff_does_not_expose_week0_state():
    data = VN2DataLoader().load_history("2024-04-01")
    assert data.initial_state is None
    assert len(data.long) == 599 * 156
    assert data.long.date.max() == pd.Timestamp("2024-04-01")


def test_wide_long_roundtrip(history):
    rebuilt = history.long.pivot(index=KEYS, columns="date", values="sales")
    rebuilt.columns = rebuilt.columns.strftime("%Y-%m-%d")
    expected = history.sales.set_index(KEYS).sort_index()
    pd.testing.assert_frame_equal(rebuilt, expected, check_names=False)
