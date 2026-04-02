from datetime import date
from pydantic import BaseModel
from typing import Literal

class RegionSummary(BaseModel):
    """地区疫情汇总"""
    region: str
    total_confirmed: int
    active_cases: int
    total_recovered: int
    total_deaths: int
    risk_level: Literal["低风险", "中风险", "高风险"]

class DailyStats(BaseModel):
    """每日疫情统计"""
    date: str
    new_confirmed: int
    total_confirmed: int
    active_cases: int
    new_recovered: int
    total_recovered: int
    new_deaths: int
    total_deaths: int

class DashboardData(BaseModel):
    """仪表盘完整数据"""
    total_confirmed: int
    total_active: int
    total_recovered: int
    total_deaths: int
    risk_high_regions: list[str]
    region_summary: list[RegionSummary]
    daily_trend: list[DailyStats]
