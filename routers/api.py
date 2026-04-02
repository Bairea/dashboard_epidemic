from fastapi import APIRouter
from core.data_loader import get_dashboard_data, load_data, get_region_summary, get_daily_trend
import pandas as pd

router = APIRouter(prefix="/api", tags=["疫情数据"])

@router.get("/dashboard")
def dashboard():
    """获取完整仪表盘数据"""
    return get_dashboard_data()

@router.get("/regions")
def regions():
    """获取各地区对比数据（用于柱状图）"""
    df = load_data()
    df_sorted = df.sort_values("报告日期")
    latest = df_sorted.groupby("地区名称").last().reset_index()
    return {
        "regions": latest["地区名称"].tolist(),
        "confirmed": latest["累计确诊"].tolist(),
        "active": latest["现存确诊"].tolist(),
    }

@router.get("/daily")
def daily():
    """获取每日确诊趋势（用于折线图）"""
    df = load_data()
    daily_data = df.groupby("报告日期").agg({
        "新增确诊": "sum",
        "累计确诊": "sum",
    }).reset_index()
    return {
        "dates": daily_data["报告日期"].tolist(),
        "new_confirmed": daily_data["新增确诊"].tolist(),
        "total_confirmed": daily_data["累计确诊"].tolist(),
    }
