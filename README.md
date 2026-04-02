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
