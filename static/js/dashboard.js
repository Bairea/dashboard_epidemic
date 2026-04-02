async function fetchDashboard() {
    const [dashboard, regions, daily] = await Promise.all([
        fetch('/api/dashboard').then(r => r.json()),
        fetch('/api/regions').then(r => r.json()),
        fetch('/api/daily').then(r => r.json()),
    ]);

    document.getElementById('total-confirmed').textContent = dashboard.total_confirmed.toLocaleString();
    document.getElementById('total-active').textContent = dashboard.total_active.toLocaleString();
    document.getElementById('total-recovered').textContent = dashboard.total_recovered.toLocaleString();
    document.getElementById('total-deaths').textContent = dashboard.total_deaths.toLocaleString();
    document.getElementById('update-time').textContent = `数据更新: ${new Date().toLocaleString()}`;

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