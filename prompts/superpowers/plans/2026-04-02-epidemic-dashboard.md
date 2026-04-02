# 疫情可视化监控大屏 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 使用 FastAPI + ECharts 实现香港疫情可视化监控大屏，包含4个核心图表

**Architecture:** 基于 FastAPI 提供数据 API，前端使用 ECharts 渲染可视化图表，数据存储在 Excel 文件中

**Tech Stack:** FastAPI, Uvicorn, Pandas, ECharts 5, PureCSS

---

## File Structure

```
/pipeline/proj/ll/ai_api/5-dashboard_epidemic/
├── app.py                      # FastAPI 应用入口
├── core/
│   └── data_loader.py          # 数据加载模块
├── routers/
│   └── api.py                  # API 路由
├── schemas/
│   └── epidemic.py             # Pydantic 数据模型
├── static/
│   ├── css/
│   │   └── dashboard.css       # 大屏样式
│   └── js/
│       └── dashboard.js        # 图表渲染逻辑
├── templates/
│   └── index.html              # 主页面
├── data/
│   └── 香港各区疫情数据_20250322.xlsx  # 疫情数据文件
├── pyproject.toml              # uv 项目配置
└── README.md                    # 运行说明
```

---

### Task 1: 项目初始化配置

**Files:**
- Create: `pyproject.toml`
- Create: `data/` (目录)

- [ ] **Step 1: 创建 pyproject.toml**

```toml
[project]
name = "epidemic-dashboard"
version = "0.1.0"
description = "香港疫情实时监控大屏"
requires-python = ">=3.12"
dependencies = [
    "fastapi>=0.115.0",
    "uvicorn>=0.30.0",
    "pandas>=2.0.0",
    "openpyxl>=3.1.0",
]

[tool.uv]
dev-dependencies = []
```

- [ ] **Step 2: 移动数据文件到 data/ 目录**

将 `香港各区疫情数据_20250322.xlsx` 移动到 `data/` 目录

- [ ] **Step 3: 提交代码**

```bash
git add pyproject.toml data/
git commit -m "feat: initialize project structure with uv config"
```

---

### Task 2: 数据层实现

**Files:**
- Create: `schemas/epidemic.py`
- Create: `core/data_loader.py`

- [ ] **Step 1: 创建 Pydantic 数据模型**

```python
# schemas/epidemic.py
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
```

- [ ] **Step 2: 创建数据加载模块**

```python
# core/data_loader.py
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
    latest = df.groupby("地区名称").last().reset_index()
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
```

- [ ] **Step 3: 提交代码**

```bash
git add schemas/epidemic.py core/data_loader.py
git commit -m "feat: add data models and loader"
```

---

### Task 3: API 层实现

**Files:**
- Create: `routers/api.py`
- Modify: `app.py`

- [ ] **Step 1: 创建 API 路由**

```python
# routers/api.py
from fastapi import APIRouter, Query
from typing import Optional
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
    latest = df.groupby("地区名称").last().reset_index()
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
```

- [ ] **Step 2: 创建 FastAPI 应用入口**

```python
# app.py
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pathlib import Path
from routers.api import router as api_router

app = FastAPI(title="香港疫情监控大屏", version="1.0.0")

app.include_router(api_router)

STATIC_PATH = Path(__file__).parent / "static"
TEMPLATE_PATH = Path(__file__).parent / "templates"

@app.get("/", response_class=HTMLResponse)
def index():
    """主页"""
    with open(TEMPLATE_PATH / "index.html", encoding="utf-8") as f:
        return f.read()

@app.get("/health")
def health():
    """健康检查"""
    return {"status": "ok"}
```

- [ ] **Step 3: 提交代码**

```bash
git add routers/api.py app.py
git commit -m "feat: add API routes and FastAPI app"
```

---

### Task 4: 前端页面实现

**Files:**
- Create: `templates/index.html`
- Create: `static/css/dashboard.css`
- Create: `static/js/dashboard.js`

- [ ] **Step 1: 创建 HTML 模板**

```html
<!-- templates/index.html -->
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>香港疫情实时监控大屏</title>
    <script src="https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js"></script>
    <link rel="stylesheet" href="/static/css/dashboard.css">
</head>
<body>
    <header>
        <h1>香港疫情实时监控大屏</h1>
        <span id="update-time"></span>
    </header>

    <main>
        <section class="stats-cards">
            <div class="card">
                <h3>累计确诊</h3>
                <p id="total-confirmed" class="number">-</p>
            </div>
            <div class="card">
                <h3>现存确诊</h3>
                <p id="total-active" class="number">-</p>
            </div>
            <div class="card">
                <h3>累计康复</h3>
                <p id="total-recovered" class="number">-</p>
            </div>
            <div class="card">
                <h3>累计死亡</h3>
                <p id="total-deaths" class="number">-</p>
            </div>
        </section>

        <section class="charts-grid">
            <div class="chart-container" id="chart-region" data-title="各地区确诊病例对比">
                <div class="chart"></div>
            </div>
            <div class="chart-container" id="chart-active" data-title="活跃病例数据统计">
                <div class="chart"></div>
            </div>
            <div class="chart-container wide" id="chart-daily" data-title="每日确诊数据统计">
                <div class="chart"></div>
            </div>
            <div class="chart-container wide" id="chart-overview" data-title="疫情数据综合统计">
                <div class="chart"></div>
            </div>
        </section>
    </main>

    <script src="/static/js/dashboard.js"></script>
</body>
</html>
```

- [ ] **Step 2: 创建 CSS 样式**

```css
/* static/css/dashboard.css */
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
    color: #fff;
    min-height: 100vh;
}

header {
    text-align: center;
    padding: 20px;
    background: rgba(0, 0, 0, 0.3);
}

header h1 {
    font-size: 28px;
    font-weight: 600;
    margin-bottom: 8px;
}

header #update-time {
    font-size: 14px;
    color: #888;
}

main {
    padding: 20px;
    max-width: 1600px;
    margin: 0 auto;
}

.stats-cards {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 20px;
    margin-bottom: 20px;
}

.card {
    background: rgba(255, 255, 255, 0.1);
    border-radius: 12px;
    padding: 20px;
    text-align: center;
}

.card h3 {
    font-size: 14px;
    color: #888;
    margin-bottom: 8px;
    text-transform: uppercase;
}

.card .number {
    font-size: 36px;
    font-weight: 700;
    color: #4ade80;
}

.card:nth-child(2) .number { color: #60a5fa; }
.card:nth-child(3) .number { color: #34d399; }
.card:nth-child(4) .number { color: #f87171; }

.charts-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 20px;
}

.chart-container {
    background: rgba(255, 255, 255, 0.05);
    border-radius: 12px;
    padding: 16px;
}

.chart-container.wide {
    grid-column: span 2;
}

.chart-container h2 {
    font-size: 16px;
    margin-bottom: 12px;
    color: #ccc;
}

.chart {
    height: 300px;
}

.chart-container.wide .chart {
    height: 250px;
}

@media (max-width: 768px) {
    .stats-cards {
        grid-template-columns: repeat(2, 1fr);
    }
    .charts-grid {
        grid-template-columns: 1fr;
    }
    .chart-container.wide {
        grid-column: span 1;
    }
}
```

- [ ] **Step 3: 创建 JavaScript 图表渲染**

```javascript
// static/js/dashboard.js
async function fetchDashboard() {
    const [dashboard, regions, daily] = await Promise.all([
        fetch('/api/dashboard').then(r => r.json()),
        fetch('/api/regions').then(r => r.json()),
        fetch('/api/daily').then(r => r.json()),
    ]);

    // 更新统计卡片
    document.getElementById('total-confirmed').textContent = dashboard.total_confirmed.toLocaleString();
    document.getElementById('total-active').textContent = dashboard.total_active.toLocaleString();
    document.getElementById('total-recovered').textContent = dashboard.total_recovered.toLocaleString();
    document.getElementById('total-deaths').textContent = dashboard.total_deaths.toLocaleString();

    document.getElementById('update-time').textContent = `数据更新: ${new Date().toLocaleString()}`;

    // 渲染图表
    renderRegionChart(regions);
    renderActiveChart(regions);
    renderDailyChart(daily);
    renderOverviewChart(dashboard);
}

function renderRegionChart(data) {
    const chart = echarts.init(document.querySelector('#chart-region .chart'));
    chart.setOption({
        tooltip: { trigger: 'axis' },
        xAxis: { type: 'category', data: data.regions, axisLabel: { rotate: 45 } },
        yAxis: { type: 'value' },
        series: [{
            name: '累计确诊',
            type: 'bar',
            data: data.confirmed,
            itemStyle: { color: '#4ade80' }
        }]
    });
}

function renderActiveChart(data) {
    const chart = echarts.init(document.querySelector('#chart-active .chart'));
    chart.setOption({
        tooltip: { trigger: 'item' },
        series: [{
            name: '活跃病例',
            type: 'pie',
            radius: ['40%', '70%'],
            data: data.regions.map((r, i) => ({ name: r, value: data.active[i] })),
            itemStyle: { color: (p) => ['#4ade80', '#60a5fa', '#f87171', '#fbbf24', '#a78bfa'][p.dataIndex % 5] }
        }]
    });
}

function renderDailyChart(data) {
    const chart = echarts.init(document.querySelector('#chart-daily .chart'));
    chart.setOption({
        tooltip: { trigger: 'axis' },
        legend: { data: ['新增确诊', '累计确诊'], textStyle: { color: '#ccc' } },
        xAxis: { type: 'category', data: data.dates, axisLabel: { rotate: 45 } },
        yAxis: [
            { type: 'value', name: '新增', axisLabel: { color: '#ccc' } },
            { type: 'value', name: '累计', axisLabel: { color: '#ccc' } }
        ],
        series: [
            { name: '新增确诊', type: 'line', data: data.new_confirmed, itemStyle: { color: '#4ade80' } },
            { name: '累计确诊', type: 'line', yAxisIndex: 1, data: data.total_confirmed, itemStyle: { color: '#60a5fa' } }
        ]
    });
}

function renderOverviewChart(dashboard) {
    const chart = echarts.init(document.querySelector('#chart-overview .chart'));
    const regions = dashboard.region_summary.slice(0, 10);
    chart.setOption({
        tooltip: { trigger: 'axis' },
        legend: { data: ['累计确诊', '活跃病例', '累计康复', '累计死亡'], textStyle: { color: '#ccc' } },
        xAxis: { type: 'category', data: regions.map(r => r.region), axisLabel: { rotate: 45 } },
        yAxis: { type: 'value' },
        series: [
            { name: '累计确诊', type: 'bar', data: regions.map(r => r.total_confirmed), itemStyle: { color: '#4ade80' } },
            { name: '活跃病例', type: 'bar', data: regions.map(r => r.active_cases), itemStyle: { color: '#60a5fa' } },
            { name: '累计康复', type: 'bar', data: regions.map(r => r.total_recovered), itemStyle: { color: '#34d399' } },
            { name: '累计死亡', type: 'bar', data: regions.map(r => r.total_deaths), itemStyle: { color: '#f87171' } }
        ]
    });
}

document.addEventListener('DOMContentLoaded', fetchDashboard);
```

- [ ] **Step 4: 提交代码**

```bash
git add templates/index.html static/css/dashboard.css static/js/dashboard.js
git commit -m "feat: add frontend dashboard with ECharts"
```

---

### Task 5: 项目文档

**Files:**
- Modify: `README.md`

- [ ] **Step 1: 更新 README**

```markdown
# 香港疫情实时监控大屏

基于 FastAPI 和 ECharts 的香港疫情可视化监控大屏，实时展示疫情数据和趋势分析。

## 功能特点

- **核心指标展示**：累计确诊、现存确诊、累计康复、累计死亡
- **地区对比**：各地区确诊病例柱状图对比
- **活跃病例分布**：饼图展示各区域活跃病例占比
- **每日趋势**：折线图展示新增和累计确诊趋势
- **综合统计**：多维度柱状图展示各地区疫情详情

## 项目结构

```
├── app.py                 # FastAPI 应用主文件
├── core/
│   └── data_loader.py     # 数据加载模块
├── routers/
│   └── api.py             # API 路由
├── schemas/
│   └── epidemic.py        # Pydantic 数据模型
├── static                 # 静态文件目录
│   ├── css/
│   │   └── dashboard.css  # 大屏样式
│   └── js/
│       └── dashboard.js   # 图表渲染逻辑
├── templates/
│   └── index.html        # 主页面
├── data/
│   └── 香港各区疫情数据_20250322.xlsx  # 疫情数据文件
└── pyproject.toml         # uv 项目配置
```

## 运行指南

### 1. 安装依赖

```bash
uv sync
```

### 2. 启动应用

```bash
uv run uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

启动后，在浏览器中访问 http://127.0.0.1:8000/ 即可查看疫情监控大屏。

## API 接口

- `GET /api/dashboard` - 获取完整仪表盘数据
- `GET /api/regions` - 获取各地区对比数据
- `GET /api/daily` - 获取每日确诊趋势

## 技术栈

- **后端**：FastAPI (Python)
- **数据处理**：Pandas, OpenPyXL
- **前端可视化**：ECharts 5.4.3
- **样式**：PureCSS 风格的自定义 CSS
```

- [ ] **Step 2: 提交代码**

```bash
git add README.md
git commit -m "docs: update README with FastAPI version"
```

---

## Self-Review Checklist

1. **Spec coverage:** 确认所有需求都已覆盖
   - 各地区确诊病例对比图 ✓
   - 活跃病例数据统计图 ✓
   - 疫情数据统计图 ✓
   - 每日确诊数据统计图 ✓

2. **Placeholder scan:** 无 placeholder

3. **Type consistency:** 类型一致

---

**Plan complete.** 保存于 `docs/superpowers/plans/2026-04-02-epidemic-dashboard.md`

**Two execution options:**

**1. Subagent-Driven (recommended)** - I dispatch a fresh subagent per task, review between tasks, fast iteration

**2. Inline Execution** - Execute tasks in this session using executing-plans, batch execution with checkpoints

**Which approach?**
