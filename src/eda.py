"""Historical-only descriptive analysis and publication-ready Vietnamese figures."""
from dataclasses import asdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import json
import logging
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .config import HISTORY_END, KEYS, ROOT
from .data_audit import sha256
from .segmentation import SegmentationConfig, descriptive_segmentation, validate_history

LOGGER = logging.getLogger(__name__)
COLOR = "#136F63"
HIERARCHY = ["ProductGroup", "Division", "Department", "DepartmentGroup", "StoreFormat", "Format"]


def load_verified_history(path: Path | None = None, audit_path: Path | None = None) -> tuple[pd.DataFrame, dict]:
    """Read only the audited historical Parquet; verify its exact Phase 1 hash first."""
    path = Path(path) if path is not None else ROOT / "data/processed/historical_long.parquet"
    audit_path = Path(audit_path) if audit_path is not None else ROOT / "reports/data_audit/summary.json"
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    if sha256(path) != audit["outputs"]["historical_long.parquet"]["sha256"]:
        raise ValueError("Historical Parquet differs from Data Audit manifest; audit the change first")
    frame = pd.read_parquet(path)
    validate_history(frame)
    if (len(frame), frame[KEYS].drop_duplicates().shape[0], frame.date.nunique()) != (94043, 599, 157):
        raise ValueError("Audited historical shape mismatch")
    if not frame.date.max() == pd.Timestamp(HISTORY_END):
        raise ValueError("Historical cutoff mismatch")
    return frame, {"source_sha256": sha256(path), "audit_manifest_sha256": sha256(audit_path)}


def sample_acf(values: np.ndarray, max_lag: int = 52) -> np.ndarray:
    """Biased sample ACF with full-sample mean/denominator; missing stays undefined.

    r[k] = sum((x[t]-mean)*(x[t-k]-mean)) / sum((x-mean)**2).
    This is not Pearson correlation after separately centering truncated vectors.
    """
    x = np.asarray(values, dtype=float)
    if x.ndim != 1 or len(x) <= max_lag or max_lag < 0:
        raise ValueError("Need a one-dimensional series longer than max_lag")
    if not np.isfinite(x).all():
        return np.full(max_lag + 1, np.nan)
    centered = x - x.mean()
    denominator = np.dot(centered, centered)
    if denominator == 0:
        return np.full(max_lag + 1, np.nan)
    return np.array([np.dot(centered[k:], centered[:len(x) - k]) / denominator for k in range(max_lag + 1)])


def outlier_flags(history: pd.DataFrame) -> pd.DataFrame:
    """Report-only per-series upper Tukey fences; separately flag degenerate IQR.

    Fences use all historical sales including zeros, never change/delete observations,
    and must be refit inside a training fold if reused for preprocessing later.
    """
    pieces = []
    for _, group in history.groupby(KEYS, observed=True, sort=True):
        values = group.sales.astype(float)
        q1, q3 = values.quantile([.25, .75])
        iqr = q3 - q1
        piece = group[KEYS + ["date", "sales", "in_stock"]].copy()
        piece["q1"], piece["q3"], piece["iqr"] = q1, q3, iqr
        piece["upper_fence"] = q3 + 1.5 * iqr
        piece["upper_outlier"] = values.gt(q3 + 1.5 * iqr)
        piece["degenerate_iqr"] = iqr == 0
        pieces.append(piece)
    return pd.concat(pieces, ignore_index=True)


def analysis_tables(history: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """All tables use supplied historical rows only; no file or official-test reads."""
    validate_history(history)
    data = history.copy().sort_values(KEYS + ["date"])
    data["date"] = pd.to_datetime(data.date)
    if not set(HIERARCHY + ["in_stock"]) <= set(data.columns):
        raise ValueError("Need audited hierarchy and in_stock columns")
    sales = data.sales.astype(float)
    description = sales.describe(percentiles=[.01, .05, .25, .5, .75, .9, .95, .99]).rename("value").rename_axis("statistic").reset_index()
    weekly = data.groupby("date", observed=True).agg(
        total_sales=("sales", lambda s: s.sum(min_count=1)), mean_sales=("sales", "mean"),
        observed_sales=("sales", "count"), zero_sales=("sales", lambda s: int(s.eq(0).sum())),
        observed_flags=("in_stock", "count"), stockout_flags=("in_stock", lambda s: int(s.eq(False).sum())))
    weekly["zero_ratio"] = weekly.zero_sales / weekly.observed_sales.replace(0, np.nan)
    weekly["stockout_ratio"] = weekly.stockout_flags / weekly.observed_flags.replace(0, np.nan)
    weekly["rolling_mean_13"] = weekly.total_sales.rolling(13, min_periods=13).mean()
    weekly["year"] = weekly.index.year
    weekly["iso_week"] = weekly.index.isocalendar().week.astype(int)
    if weekly.total_sales.isna().any():
        slope, intercept = np.nan, np.nan
    else:
        slope, intercept = np.polyfit(np.arange(len(weekly)), weekly.total_sales.astype(float), 1)
    weekly["linear_trend"] = intercept + slope * np.arange(len(weekly))
    tables = {"descriptive_statistics": description, "weekly_sales": weekly.reset_index()}
    for dimension in ["Store", "Product", *HIERARCHY]:
        grouped = data.groupby(dimension, observed=True).agg(
            total_sales=("sales", lambda s: s.sum(min_count=1)),
            observations=("sales", "size"), mean_sales=("sales", "mean"),
            stores=("Store", "nunique"), products=("Product", "nunique"),
            zero_ratio=("sales", lambda s: float(s.eq(0).sum() / s.notna().sum()) if s.notna().any() else np.nan),
            stockout_ratio=("in_stock", lambda s: float(s.eq(False).sum() / s.notna().sum()) if s.notna().any() else np.nan))
        pairs = data[[dimension, *[k for k in KEYS if k != dimension]]].drop_duplicates().groupby(dimension, observed=True).size()
        grouped["series_count"] = pairs
        grouped["mean_per_series_week"] = grouped.total_sales / grouped.observations
        grouped["volume_share"] = grouped.total_sales / sales.sum(min_count=1)
        tables[f"by_{dimension}"] = grouped.sort_values("total_sales", ascending=False).reset_index()
    segments = descriptive_segmentation(data)
    tables["series_statistics_descriptive"] = segments
    ranked = segments.sort_values(["total_sales", *KEYS], ascending=[False, True, True])
    tables["top_10_series"] = ranked.head(10).reset_index(drop=True)
    tables["bottom_10_series"] = segments.sort_values(["total_sales", *KEYS]).head(10).reset_index(drop=True)
    for label in ["demand_segment", "xyz_segment", "abc_segment"]:
        groups = segments.groupby(label, observed=True).agg(series_count=("Store", "size"), total_sales=("total_sales", "sum"))
        groups["series_share"] = groups.series_count / len(segments)
        groups["volume_share"] = groups.total_sales / segments.total_sales.sum()
        tables[f"counts_{label}"] = groups.reset_index()
    tables["abc_xyz_cross"] = pd.crosstab(segments.abc_segment, segments.xyz_segment).reset_index()
    pareto = ranked[KEYS + ["total_sales", "abc_segment", "xyz_segment"]].copy().reset_index(drop=True)
    pareto["rank"] = np.arange(1, len(pareto) + 1)
    pareto["cumulative_volume_share"] = pareto.total_sales.cumsum() / pareto.total_sales.sum()
    tables["volume_pareto"] = pareto
    stock_rows = []
    for sale_label, mask in [("zero", data.sales.eq(0)), ("positive", data.sales.gt(0)), ("missing", data.sales.isna())]:
        for flag_label, flag_mask in [("True", data.in_stock.eq(True)), ("False", data.in_stock.eq(False)), ("missing", data.in_stock.isna())]:
            stock_rows.append({"sales_status": sale_label, "in_stock": flag_label, "observations": int((mask & flag_mask).sum())})
    tables["zero_stockout_cross"] = pd.DataFrame(stock_rows)
    byflag = data.groupby("in_stock", dropna=False, observed=True).agg(
        observations=("sales", "size"), observed_sales=("sales", "count"), mean_sales=("sales", "mean"),
        zero_sales=("sales", lambda s: int(s.eq(0).sum())))
    tables["sales_by_in_stock"] = byflag.reset_index()
    missing = pd.DataFrame({"column": data.columns, "missing_cells": [int(data[c].isna().sum()) for c in data]})
    missing["missing_ratio"] = missing.missing_cells / len(data)
    tables["missing_values"] = missing
    stock_series = data.groupby(KEYS, observed=True).agg(
        flag_observations=("in_stock", "count"), false_flags=("in_stock", lambda s: int(s.eq(False).sum())))
    stock_series["stockout_ratio"] = stock_series.false_flags / stock_series.flag_observations.replace(0, np.nan)
    tables["stockout_by_series"] = segments[KEYS + ["zero_ratio", "total_sales"]].merge(stock_series.reset_index(), on=KEYS, validate="one_to_one")
    season = weekly.groupby("iso_week").agg(mean_total_sales=("total_sales", "mean"), std_total_sales=("total_sales", "std"), weeks_observed=("total_sales", "count"))
    season["seasonal_index"] = season.mean_total_sales / season.mean_total_sales.mean()
    tables["seasonality_iso_week"] = season.reset_index()
    tables["seasonality_year_week"] = weekly[["year", "iso_week", "total_sales"]].reset_index()
    tables["yearly_exposure"] = weekly.groupby("year").agg(weeks=("total_sales", "size"), total_sales=("total_sales", "sum"), mean_weekly_sales=("total_sales", "mean")).reset_index()
    overall_acf = sample_acf(weekly.total_sales.astype(float).to_numpy(), 52)
    differenced = weekly.total_sales.astype(float).diff().dropna().to_numpy()
    diff_acf = sample_acf(differenced, 52)
    tables["aggregate_acf"] = pd.DataFrame({"lag": range(53), "acf_raw": overall_acf, "acf_first_difference": diff_acf})
    acf_rows = []
    trend_rows = []
    gaps = []
    for key, group in data.groupby(KEYS, observed=True, sort=True):
        values = group.sales.astype(float).to_numpy()
        correlations = sample_acf(values, 52)
        acf_rows.append({**dict(zip(KEYS, key)), **{f"acf_lag_{lag}": correlations[lag] for lag in [1, 2, 4, 13, 26, 52]}})
        local_slope = float(np.polyfit(np.arange(len(values)), values, 1)[0]) if np.isfinite(values).all() else np.nan
        trend_rows.append({**dict(zip(KEYS, key)), "ols_slope_units_per_week": local_slope,
                           "first_26_mean_sales": float(np.mean(values[:26])),
                           "last_26_mean_sales": float(np.mean(values[-26:])),
                           "scope": "descriptive_only_not_model_features"})
        positive_dates = group.loc[group.sales.gt(0), "date"]
        intervals = positive_dates.diff().dt.days.div(7).dropna()
        gaps.extend({**dict(zip(KEYS, key)), "event_gap_weeks": int(gap)} for gap in intervals)
    tables["series_acf"] = pd.DataFrame(acf_rows)
    tables["series_trends"] = pd.DataFrame(trend_rows)
    tables["observed_positive_event_gaps"] = pd.DataFrame(gaps)
    tables["trend_summary"] = pd.DataFrame([{
        "ols_slope_units_per_week": slope, "intercept": intercept,
        "first_26_mean_weekly_sales": float(weekly.total_sales.iloc[:26].mean()),
        "last_26_mean_weekly_sales": float(weekly.total_sales.iloc[-26:].mean()),
        "first_26_zero_ratio": float(weekly.zero_ratio.iloc[:26].mean()),
        "last_26_zero_ratio": float(weekly.zero_ratio.iloc[-26:].mean()),
    }])
    flagged = outlier_flags(data)
    tables["outlier_observations"] = flagged.loc[flagged.upper_outlier].reset_index(drop=True)
    outsummary = flagged.groupby(KEYS, observed=True).agg(
        upper_outlier_count=("upper_outlier", "sum"), degenerate_iqr=("degenerate_iqr", "first"),
        q1=("q1", "first"), q3=("q3", "first"), upper_fence=("upper_fence", "first"))
    tables["outlier_by_series"] = outsummary.reset_index()
    return tables


class FigureWriter:
    """Every figure embeds title, labels, legend, source, units and a Vietnamese finding."""

    def __init__(self, folder: Path) -> None:
        self.folder = Path(folder)
        self.folder.mkdir(parents=True, exist_ok=True)
        self.catalog: list[dict] = []
        plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False,
                             "axes.spines.right": False, "axes.titlesize": 13,
                             "axes.labelsize": 10, "figure.dpi": 110})

    def save(self, name: str, fig, title: str, finding: str, implication: str, table: str) -> None:
        """Create exportable PNG/SVG and a record with a traceable numeric source."""
        fig.suptitle(title, fontweight="bold", y=.97)
        footer = "Nhận xét: " + finding + "\nHàm ý: " + implication
        footer += "\nNguồn: lịch sử VN2 12/04/2021–08/04/2024; chỉ mô tả, không dùng nhãn toàn kỳ cho modeling."
        fig.text(.06, .025, "\n".join(textwrap.fill(line, 135) for line in footer.splitlines()),
                 va="bottom", fontsize=8, color="#334155")
        fig.tight_layout(rect=(0, .25, 1, .92))
        for extension in ["png", "svg"]:
            fig.savefig(self.folder / f"{name}.{extension}", bbox_inches="tight")
        plt.close(fig)
        self.catalog.append({"figure": name, "title_vi": title, "finding_vi": finding,
                             "forecast_inventory_implication_vi": implication, "source_table": table,
                             "scope": "descriptive_only"})


def make_figures(history: pd.DataFrame, tables: dict[str, pd.DataFrame], folder: Path) -> list[dict]:
    """Render static research figures, all based on exported table values."""
    w = FigureWriter(folder)
    series = tables["series_statistics_descriptive"]
    weekly = tables["weekly_sales"]
    total = series.total_sales.sum()
    fig, axes = plt.subplots(1, 2, figsize=(13, 7))
    values = history.sales.dropna().astype(float)
    axes[0].hist(values, bins=60, color=COLOR, label="Sales gốc, gồm số 0")
    axes[0].set(xlabel="Đơn vị bán / SKU-tuần", ylabel="Số quan sát (ô)", yscale="log")
    axes[1].hist(np.log1p(values), bins=50, color="#D99227", label="log(1 + sales)")
    axes[1].set(xlabel="log(1 + đơn vị bán / SKU-tuần)", ylabel="Số quan sát (ô)")
    for ax in axes:
        ax.legend()
    d = tables["descriptive_statistics"].set_index("statistic").value
    w.save("01_distribution", fig, "Phân phối doanh số quan sát lịch sử",
           f"Median {d['50%']:.1f}, mean {d['mean']:.2f}, P99 {d['99%']:.1f}, max {d['max']:.0f} đơn vị/SKU-tuần.",
           "So sánh loss/scale phù hợp với phân phối lệch; không đồng nhất doanh số với cầu tiềm ẩn.", "descriptive_statistics.csv")
    fig, ax = plt.subplots(figsize=(13, 7))
    ax.plot(weekly.date, weekly.total_sales, color="#94A3B8", label="Tổng sales tuần")
    ax.plot(weekly.date, weekly.rolling_mean_13, color=COLOR, lw=2, label="Mean trượt 13 tuần, chỉ trailing")
    ax.plot(weekly.date, weekly.linear_trend, color="#D99227", ls="--", label="OLS toàn lịch sử, chỉ mô tả")
    ax.set(xlabel="Tuần bắt đầu thứ Hai", ylabel="Tổng đơn vị bán / tuần")
    ax.legend()
    trend = tables["trend_summary"].iloc[0]
    w.save("02_weekly_trend", fig, "Tổng doanh số tuần và xu hướng lịch sử",
           f"Tổng {total:,.0f} đơn vị; hệ số OLS {trend.ols_slope_units_per_week:.2f} đơn vị/tuần mỗi bước tuần.",
           "Kiểm tra độ thích nghi bằng rolling validation; không dùng đường OLS toàn kỳ như feature quá khứ.", "weekly_sales.csv; trend_summary.csv")
    for number, dim, vi in [(3, "Store", "cửa hàng"), (4, "Product", "sản phẩm")]:
        table = tables[f"by_{dim}"]
        top = table.head(15)
        fig, ax = plt.subplots(figsize=(13, 7))
        ax.bar(top[dim].astype(str), top.total_sales, color=COLOR, label="15 mã có sản lượng cao nhất")
        ax.set(xlabel=f"Mã {vi} ẩn danh", ylabel="Đơn vị bán / toàn kỳ")
        ax.legend()
        w.save(f"{number:02d}_by_{dim}", fig, f"Sản lượng theo {vi}: 15 mã đứng đầu",
               f"Mã {table.iloc[0][dim]:.0f} chiếm {table.iloc[0].volume_share:.2%}; top 15 chiếm {top.volume_share.sum():.2%}.",
               "Chuẩn hóa theo số series để tránh nhầm quy mô danh mục với năng suất; đánh giá sai số theo nhóm.", f"by_{dim}.csv")
    fig, axes = plt.subplots(1, 2, figsize=(13, 7))
    for ax, dim, vi in zip(axes, ["DepartmentGroup", "StoreFormat"], ["DepartmentGroup", "StoreFormat"]):
        t = tables[f"by_{dim}"]
        ax.bar(t[dim].astype(str), t.total_sales, color=COLOR, label="Sales quan sát")
        ax.set(xlabel=f"Mã {vi} ẩn danh", ylabel="Đơn vị bán / toàn kỳ")
        ax.legend()
    w.save("05_hierarchy", fig, "Sản lượng theo phân cấp sản phẩm và loại cửa hàng",
           f"Có {len(tables['by_ProductGroup'])} ProductGroup và {len(tables['by_StoreFormat'])} StoreFormat; mã không có nhãn giải mã.",
           "Có thể kiểm thử học chéo hierarchy; chưa có bằng chứng hierarchy giúp giảm forecast error hoặc chi phí.", "by_DepartmentGroup.csv; by_StoreFormat.csv")
    fig, axes = plt.subplots(1, 2, figsize=(13, 7))
    for ax, label, vi in zip(axes, ["top", "bottom"], ["10 chuỗi cao nhất", "10 chuỗi thấp nhất"]):
        t = tables[f"{label}_10_series"]
        labels = t.Store.astype(str) + "/" + t.Product.astype(str)
        ax.barh(labels.iloc[::-1], t.total_sales.iloc[::-1], color=COLOR, label=vi)
        ax.set(xlabel="Đơn vị bán / toàn kỳ", ylabel="Store / Product")
        ax.legend()
    w.save("06_top_bottom_series", fig, "Chuỗi có sản lượng cao nhất và thấp nhất",
           f"Tổng mỗi series từ {series.total_sales.min():.0f} đến {series.total_sales.max():.0f} đơn vị trong 157 tuần.",
           "So mô hình global với baseline, báo cáo theo scale; series thấp vẫn cần theo dõi lost sales, không tự loại.", "top_10_series.csv; bottom_10_series.csv")
    fig, ax = plt.subplots(figsize=(13, 7))
    ax.plot(weekly.date, weekly.zero_ratio * 100, label="Sales = 0", color="#D99227")
    ax.plot(weekly.date, weekly.stockout_ratio * 100, label="In Stock = False", color=COLOR)
    ax.set(xlabel="Tuần bắt đầu thứ Hai", ylabel="Tỷ lệ trên các ô có quan sát (%)")
    ax.legend()
    w.save("07_zero_stockout_time", fig, "Tỷ lệ doanh số bằng 0 và cờ hết hàng theo tuần",
           f"Sales=0: {history.sales.eq(0).mean():.2%}; cờ False: {history.in_stock.eq(False).mean():.2%} toàn lịch sử.",
           "Tách intermittency khỏi censoring; không thay mọi sales=0 bằng missing hoặc nhu cầu ước lượng.", "weekly_sales.csv")
    cross = tables["zero_stockout_cross"].query("sales_status != 'missing' and in_stock != 'missing'")
    matrix = cross.pivot(index="sales_status", columns="in_stock", values="observations").reindex(index=["zero", "positive"], columns=["True", "False"])
    fig, ax = plt.subplots(figsize=(11, 7))
    image = ax.imshow(matrix.to_numpy(dtype=float), cmap="YlGnBu", aspect="auto")
    for i in range(2):
        for j in range(2):
            ax.text(j, i, f"{matrix.iloc[i, j]:,}", ha="center", va="center", color="black",
                    bbox={"facecolor": "white", "alpha": .8, "edgecolor": "none"})
    ax.set(xticks=[0, 1], xticklabels=["True: còn hàng cuối tuần", "False: hết hàng cuối tuần"],
           yticks=[0, 1], yticklabels=["Sales = 0", "Sales > 0"], xlabel="Cờ In Stock", ylabel="Trạng thái sales")
    fig.colorbar(image, ax=ax, label="Số quan sát SKU-tuần (ô)")
    w.save("08_zero_stockout_cross", fig, "Doanh số bằng 0 khác cờ hết hàng",
           f"Có {matrix.loc['zero','True']:,} ô sales=0 dù In Stock=True; {matrix.loc['positive','False']:,} ô sales>0 với cờ False.",
           "Cờ không đo lượng cầu mất; cần thí nghiệm stockout-aware riêng và tránh feature cờ chưa biết.", "zero_stockout_cross.csv")
    fig, ax = plt.subplots(figsize=(13, 7))
    seasonal = tables["seasonality_year_week"]
    for year, group in seasonal.groupby("year"):
        ax.plot(group.iso_week, group.total_sales, marker=".", label=f"Năm {year} ({len(group)} tuần)")
    ax.set(xlabel="Số tuần ISO trong năm", ylabel="Đơn vị bán / tuần")
    ax.legend(ncol=2)
    s = tables["seasonality_iso_week"]
    w.save("09_seasonality", fig, "Mẫu doanh số theo tuần ISO và năm",
           f"Mỗi tuần ISO có {s.weeks_observed.min()}–{s.weeks_observed.max()} quan sát; seasonal index mô tả từ {s.seasonal_index.min():.2f} đến {s.seasonal_index.max():.2f}.",
           "Chỉ khoảng ba chu kỳ năm và năm biên không đầy đủ; kiểm thử seasonal baseline, không khẳng định mẫu mùa vụ ổn định.", "seasonality_year_week.csv; seasonality_iso_week.csv")
    fig, ax = plt.subplots(figsize=(13, 7))
    a = tables["aggregate_acf"]
    ax.plot(a.lag, a.acf_raw, marker=".", color=COLOR, label="ACF sales tổng")
    ax.plot(a.lag, a.acf_first_difference, marker=".", color="#D99227", label="ACF sai phân bậc 1 (mô tả)")
    ax.axhline(0, color="gray", lw=.8)
    ax.set(xlabel="Độ trễ (tuần)", ylabel="Hệ số ACF (không đơn vị)")
    ax.legend()
    w.save("10_autocorrelation", fig, "Tự tương quan sales tổng: raw và sai phân",
           f"Raw ACF lag 1={a.acf_raw.iloc[1]:.3f}, lag 52={a.acf_raw.iloc[52]:.3f}; sau sai phân lag 1={a.acf_first_difference.iloc[1]:.3f}.",
           "Trend có thể làm ACF cao; lag/seasonal feature phải được kiểm chứng trên validation, không suy từ tổng sang mọi SKU.", "aggregate_acf.csv; series_acf.csv")
    fig, ax = plt.subplots(figsize=(12, 7))
    colors = {"Smooth": "#136F63", "Erratic": "#277DA1", "Intermittent": "#D99227", "Lumpy": "#9D4EDD"}
    for label, group in series.groupby("demand_segment"):
        ax.scatter(group.adi, group.cv2_positive, s=22, alpha=.6, label=f"{label} ({len(group)})", color=colors.get(label, "gray"))
    ax.axvline(1.32, color="gray", ls="--", label="Ngưỡng ADI = 1,32")
    ax.axhline(.49, color="gray", ls=":", label="Ngưỡng CV² = 0,49")
    ax.set(xlabel="ADI (tuần / lần bán dương)", ylabel="CV² của lượng bán dương (không đơn vị)", xscale="log", yscale="symlog", ylim=(0, max(1, series.cv2_positive.max()*1.1)))
    ax.legend(ncol=2, fontsize=8)
    w.save("11_demand_segments", fig, "Phân nhóm ADI và CV²: toàn lịch sử, chỉ mô tả",
           "; ".join(f"{row.demand_segment}: {row.series_count} chuỗi" for row in tables["counts_demand_segment"].itertuples()) + ".",
           "Đối chiếu Croston/SBA và global ML theo nhóm; nhãn cho modeling phải fit lại trong từng training fold.", "series_statistics_descriptive.csv; counts_demand_segment.csv")
    fig, axes = plt.subplots(1, 2, figsize=(13, 7))
    for ax, label, vi in zip(axes, ["xyz_segment", "abc_segment"], ["XYZ theo CV toàn sales", "ABC theo sản lượng"]):
        t = tables[f"counts_{label}"]
        ax.bar(t[label], t.series_count, color=COLOR, label=vi)
        ax.set(xlabel="Nhãn phân nhóm mô tả", ylabel="Số chuỗi (Store–Product)")
        ax.legend()
    w.save("12_xyz_abc", fig, "Biến động XYZ và mức tập trung ABC theo sản lượng",
           "; ".join(f"{row.abc_segment}: {row.series_count} chuỗi / {row.volume_share:.2%} sản lượng" for row in tables["counts_abc_segment"].itertuples()) + ".",
           "ABC không phải giá trị doanh thu/lợi nhuận; không tự tăng safety stock theo nhãn khi chưa mô phỏng validation.", "counts_xyz_segment.csv; counts_abc_segment.csv")
    fig, ax = plt.subplots(figsize=(12, 7))
    p = tables["volume_pareto"]
    ax.plot(p["rank"], p.cumulative_volume_share * 100, color=COLOR, label="Sản lượng tích lũy theo thứ hạng")
    ax.axhline(80, color="#D99227", ls="--", label="Mốc 80% sản lượng")
    ax.set(xlabel="Số chuỗi, xếp theo sản lượng giảm dần", ylabel="Sản lượng tích lũy (%)")
    ax.legend()
    n80 = int(p.loc[p.cumulative_volume_share.ge(.8), "rank"].iloc[0])
    w.save("13_volume_concentration", fig, "Mức tập trung sản lượng trong các chuỗi",
           f"{n80}/{len(series)} chuỗi đầu tiên đạt ít nhất 80% tổng sản lượng quan sát.",
           "Báo cáo cả weighted và per-series errors; tránh để nhóm quy mô lớn che khuất chuỗi nhỏ.", "volume_pareto.csv")
    fig, axes = plt.subplots(1, 2, figsize=(13, 7))
    axes[0].hist(series.max_zero_run, bins=25, color=COLOR, label="Chuỗi 0 liên tục dài nhất mỗi series")
    axes[0].set(xlabel="Số tuần liên tiếp sales=0", ylabel="Số chuỗi")
    axes[1].hist(series.adi, bins=30, color="#D99227", label="ADI = 157 / số tuần bán dương")
    axes[1].set(xlabel="ADI (tuần / lần bán dương)", ylabel="Số chuỗi")
    for ax in axes:
        ax.legend(fontsize=8)
    w.save("14_intermittency", fig, "Gián đoạn doanh số: ADI và chuỗi số 0 liên tục",
           f"Median ADI={series.adi.median():.2f}; max zero-run={series.max_zero_run.max()} tuần; median leading-zero={series.leading_zero_weeks.median():.0f} tuần.",
           "Không loại zero đầu chuỗi để làm đẹp ADI; chưa biết ngày listing nên không gán chắc chắn là chưa kinh doanh.", "series_statistics_descriptive.csv; observed_positive_event_gaps.csv")
    fig, ax = plt.subplots(figsize=(12, 7))
    out = tables["outlier_by_series"]
    ax.hist(out.upper_outlier_count, bins=25, color=COLOR, label="Số ô vượt upper Tukey fence / series")
    ax.set(xlabel="Số tuần gắn cờ outlier (ô/chuỗi)", ylabel="Số chuỗi")
    ax.legend()
    w.save("15_outliers", fig, "Điểm bất thường theo ngưỡng IQR từng chuỗi",
           f"{int(out.upper_outlier_count.sum()):,} ô vượt Q3+1,5×IQR; {int(out.degenerate_iqr.sum())} chuỗi IQR=0.",
           "Đây là cờ thống kê, có thể là sales hợp lệ; giữ nguyên, không tự cắt đỉnh hoặc kết luận khuyến mãi.", "outlier_by_series.csv; outlier_observations.csv")
    fig, ax = plt.subplots(figsize=(13, 7))
    missing = tables["missing_values"]
    ax.bar(missing.column, missing.missing_cells, color=COLOR, label="Missing quan sát, không gồm sales=0")
    ax.tick_params(axis="x", rotation=60)
    ax.set(xlabel="Cột lịch sử đã chuẩn hóa", ylabel="Số ô missing")
    if missing.missing_cells.sum() == 0:
        ax.set_ylim(0, 1)
    ax.legend()
    w.save("16_missing_values", fig, "Dữ liệu thiếu trong lịch sử",
           f"Tổng {int(missing.missing_cells.sum())} ô thiếu trong {len(missing)} cột; không điền thiếu và không đổi zero thành missing.",
           "Không cần imputation dữ liệu gốc hiện tại; NaN do lag/mask sau này là vấn đề riêng cần fit trong fold.", "missing_values.csv")
    return w.catalog
