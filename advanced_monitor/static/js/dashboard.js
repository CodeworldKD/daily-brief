/**
 * 高级监控面板 - 实时数据可视化
 * 功能：实时图表、代码执行监控、自动截图展示
 */

class AdvancedDashboard {
    constructor() {
        this.charts = {};
        this.ws = null;
        this.updateInterval = null;
        this.init();
    }

    init() {
        this.initCharts();
        this.initWebSocket();
        this.startAutoUpdate();
        this.loadInitialData();
    }

    // 初始化Chart.js图表
    initCharts() {
        // 权益曲线图
        const equityCtx = document.getElementById('equityChart');
        if (equityCtx) {
            this.charts.equity = new Chart(equityCtx, {
                type: 'line',
                data: {
                    labels: [],
                    datasets: [{
                        label: '权益曲线',
                        data: [],
                        borderColor: '#00d9ff',
                        backgroundColor: 'rgba(0, 217, 255, 0.1)',
                        tension: 0.4,
                        fill: true
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { display: true, labels: { color: '#fff' } }
                    },
                    scales: {
                        x: { grid: { color: 'rgba(255,255,255,0.1)' }, ticks: { color: '#888' } },
                        y: { grid: { color: 'rgba(255,255,255,0.1)' }, ticks: { color: '#888' } }
                    }
                }
            });
        }

        // 指标对比图
        const metricsCtx = document.getElementById('metricsChart');
        if (metricsCtx) {
            this.charts.metrics = new Chart(metricsCtx, {
                type: 'radar',
                data: {
                    labels: ['夏普比率', '最大回撤', '总收益率', '胜率'],
                    datasets: [{
                        label: '当前指标',
                        data: [0, 0, 0, 0],
                        borderColor: '#00d9ff',
                        backgroundColor: 'rgba(0, 217, 255, 0.2)',
                    }, {
                        label: '目标值',
                        data: [1.5, 15, 10, 55],
                        borderColor: '#00ff88',
                        backgroundColor: 'rgba(0, 255, 136, 0.2)',
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { labels: { color: '#fff' } }
                    },
                    scales: {
                        r: {
                            grid: { color: 'rgba(255,255,255,0.1)' },
                            pointLabels: { color: '#888' },
                            ticks: { color: '#888', backdropColor: 'transparent' }
                        }
                    }
                }
            });
        }

        // 性能趋势图
        const performanceCtx = document.getElementById('performanceChart');
        if (performanceCtx) {
            this.charts.performance = new Chart(performanceCtx, {
                type: 'bar',
                data: {
                    labels: [],
                    datasets: [{
                        label: '交易收益',
                        data: [],
                        backgroundColor: '#00d9ff',
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { labels: { color: '#fff' } }
                    },
                    scales: {
                        x: { grid: { color: 'rgba(255,255,255,0.1)' }, ticks: { color: '#888' } },
                        y: { grid: { color: 'rgba(255,255,255,0.1)' }, ticks: { color: '#888' } }
                    }
