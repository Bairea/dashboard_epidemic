import pandas as pd
from pathlib import Path
from datetime import datetime
from schemas.epidemic import RegionSummary, DailyStats, DashboardData

DATA_PATH = Path(__file__).parent.parent / "data" / "香港各区疫情数据_20250322.xlsx"

def load_data() -> pd.DataFrame:
    """加载疫情数据"""
    df = pd.read_excel(DATA_PATH)
    df["报告日期"] = pd.to_datetime(df["报告日期"]).dt.strftime("%Y-%m-%d")
    return df

def get_region_summary(df: pd.DataFrame) -> list[RegionSummary]:
    """获取各地区最新汇总"""
    # Sort by date to ensure .last() returns the latest
    df_sorted = df.sort_values("报告日期")
    latest = df_sorted.groupby("地区名称").last().reset_index()
    return [
        RegionSummary(
            region=row["地区名称"],
            total_confirmed=int(row["累计确诊"]),
            active_cases=int(row["现存确诊"]),
            total_recovered=int(row["累计康复"]),
            total_deaths=int(row["累计死亡"]),
            risk_level=row["风险等级"],
        )
        for _, row in latest.iterrows()
    ]

def get_daily_trend(df: pd.DataFrame) -> list[DailyStats]:
    """获取每日趋势数据（全港汇总）"""
    daily = df.groupby("报告日期").agg({
        "新增确诊": "sum",
        "累计确诊": "sum",
        "现存确诊": "sum",
        "新增康复": "sum",
        "累计康复": "sum",
        "新增死亡": "sum",
        "累计死亡": "sum",
    }).reset_index()

    return [
        DailyStats(
            date=row["报告日期"],
            new_confirmed=int(row["新增确诊"]),
            total_confirmed=int(row["累计确诊"]),
            active_cases=int(row["现存确诊"]),
            new_recovered=int(row["新增康复"]),
            total_recovered=int(row["累计康复"]),
            new_deaths=int(row["新增死亡"]),
            total_deaths=int(row["累计死亡"]),
        )
        for _, row in daily.iterrows()
    ]

def get_dashboard_data() -> DashboardData:
    """获取完整仪表盘数据"""
    df = load_data()
    latest_day = df["报告日期"].max()
    latest_df = df[df["报告日期"] == latest_day]

    totals = {
        "total_confirmed": int(latest_df["累计确诊"].sum()),
        "total_active": int(latest_df["现存确诊"].sum()),
        "total_recovered": int(latest_df["累计康复"].sum()),
        "total_deaths": int(latest_df["累计死亡"].sum()),
    }

    risk_high = latest_df[latest_df["风险等级"] == "高风险"]["地区名称"].tolist()

    return DashboardData(
        **totals,
        risk_high_regions=risk_high,
        region_summary=get_region_summary(df),
        daily_trend=get_daily_trend(df),
    )
