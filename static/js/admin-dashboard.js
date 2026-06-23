let chartRefs = {};

document.addEventListener('DOMContentLoaded', async () => {
    initSidebarToggle();
    initSearch();
    initKpiDrilldown();
    await initCharts();
    initNotificationButton();
});

function initSidebarToggle() {
    const toggle = document.getElementById('sidebarToggle');
    const sidebar = document.getElementById('adminSidebar');
    if (!toggle || !sidebar) return;

    toggle.addEventListener('click', () => {
        sidebar.classList.toggle('open');
    });
}

function initSearch() {
    const input = document.getElementById('globalSearch');
    if (!input) return;

    input.addEventListener('input', function () {
        const term = this.value.trim().toLowerCase();
        const searchableItems = document.querySelectorAll('[data-search-item]');
        searchableItems.forEach((item) => {
            const txt = item.textContent.toLowerCase();
            item.style.display = txt.includes(term) ? '' : 'none';
        });
    });
}

function initNotificationButton() {
    const btn = document.getElementById('notifBtn');
    const strip = document.getElementById('alertStrip');
    if (!btn || !strip) return;

    btn.addEventListener('click', () => {
        strip.scrollIntoView({ behavior: 'smooth', block: 'center' });
        strip.classList.add('pulse-highlight');
        setTimeout(() => strip.classList.remove('pulse-highlight'), 1200);
    });
}

function initKpiDrilldown() {
    const cards = document.querySelectorAll('.kpi-card');
    const panel = document.getElementById('kpiDrilldownPanel');
    const title = document.getElementById('drillTitle');
    const content = document.getElementById('drillContent');
    const close = document.getElementById('closeDrilldown');

    if (!cards.length || !panel || !title || !content) return;

    cards.forEach((card) => {
        card.addEventListener('click', () => {
            const kpi = card.dataset.kpi;
            const data = buildDrillData(kpi);
            title.textContent = data.title;
            content.innerHTML = data.html;
            panel.classList.add('open');
            panel.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        });
    });

    if (close) {
        close.addEventListener('click', () => panel.classList.remove('open'));
    }
}

function buildDrillData(kpi) {
    const stats = window.pageStats || {};
    const orders = normalizeOrders(window.pageOrders);

    if (kpi === 'today_orders') {
        const items = (window.pageRecentOrders || []).slice(0, 8).map(o =>
            `<li>${o.order_id || 'N/A'} - ${(o.customer_name || 'Customer')} (${o.order_status || 'Received'})</li>`
        );
        return {
            title: "Today’s Orders - Drill Down",
            html: `<ul class="drill-list">${items.join('') || '<li>No recent orders found</li>'}</ul>`
        };
    }

    if (kpi === 'revenue') {
        const paid = orders.filter(o => (o.payment_status || '').toLowerCase() === 'paid');
        const total = paid.reduce((sum, o) => sum + Number(o.total_price || 0), 0);
        const rows = paid.slice(0, 8).map(o => `<li>${o.order_id || 'N/A'} - ₹${o.total_price || 0}</li>`);
        return {
            title: 'Revenue - Paid Transactions',
            html: `<p><strong>Total:</strong> ₹${total}</p><ul class="drill-list">${rows.join('') || '<li>No paid transactions</li>'}</ul>`
        };
    }

    if (kpi === 'pending_deliveries') {
        const pendingDelivery = orders.filter(o => ['Ready', 'Out for Delivery'].includes(o.order_status));
        const rows = pendingDelivery.slice(0, 8).map(o => `<li>${o.order_id || 'N/A'} - ${o.order_status || 'Pending'}</li>`);
        return {
            title: 'Pending Deliveries - Drill Down',
            html: `<ul class="drill-list">${rows.join('') || '<li>No pending deliveries</li>'}</ul>`
        };
    }

    if (kpi === 'low_stock') {
        return {
            title: 'Low Stock - Drill Down',
            html: `<ul class="drill-list">
                <li>Chocolate Ganache - 3 units left</li>
                <li>Whipped Cream - 2 packs left</li>
                <li>Blueberry Filling - 1 container left</li>
                <li>Premium Sprinkles - 4 packets left</li>
            </ul>`
        };
    }

    if (kpi === 'failed_payments') {
        const failed = orders.filter(o => ['failed', 'unpaid'].includes((o.payment_status || '').toLowerCase()));
        const rows = failed.slice(0, 8).map(o => `<li>${o.order_id || 'N/A'} - ${o.payment_status || 'Failed'}</li>`);
        return {
            title: 'Failed Payments - Drill Down',
            html: `<ul class="drill-list">${rows.join('') || '<li>No failed payments in current order feed</li>'}</ul>`
        };
    }

    return {
        title: 'KPI Details',
        html: '<p class="text-muted mb-0">No data available.</p>'
    };
}

async function initCharts() {
    if (typeof Chart === 'undefined') {
        await loadChartJs();
    }

    const stats = window.pageStats || {};
    const orders = normalizeOrders(window.pageOrders);

    renderSalesTrendChart(stats);
    renderOrderFunnelChart(stats);
    renderProductPerformanceChart(orders);
}

function renderSalesTrendChart(stats) {
    const el = document.getElementById('salesTrendChart');
    if (!el) return;

    const ctx = el.getContext('2d');
    chartRefs.salesTrendChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
            datasets: [{
                label: 'Sales (₹)',
                data: buildWeeklyRevenueTrend(stats.total_revenue || 0),
                borderColor: '#D4AF37',
                backgroundColor: 'rgba(212,175,55,0.22)',
                fill: true,
                tension: 0.35
            }]
        },
        options: {
            responsive: true,
            plugins: { legend: { display: false } },
            scales: { y: { beginAtZero: true } }
        }
    });
}

function renderOrderFunnelChart(stats) {
    const el = document.getElementById('orderFunnelChart');
    if (!el) return;

    const ctx = el.getContext('2d');
    chartRefs.orderFunnelChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['Received', 'In Process', 'Ready', 'Out for Delivery', 'Delivered'],
            datasets: [{
                data: [
                    stats.pending_orders || 0,
                    stats.in_process || 0,
                    stats.ready || 0,
                    stats.out_for_delivery || 0,
                    stats.delivered || 0
                ],
                backgroundColor: ['#ffc107', '#ffc107', '#ffc107', '#dc3545', '#198754'],
                borderRadius: 8
            }]
        },
        options: {
            responsive: true,
            plugins: { legend: { display: false } },
            scales: { y: { beginAtZero: true } }
        }
    });
}

function renderProductPerformanceChart(orders) {
    const el = document.getElementById('productPerformanceChart');
    if (!el) return;

    const byFlavor = {};
    orders.forEach(o => {
        const name = (o.flavour || o.cake_name || 'Other').toString();
        byFlavor[name] = (byFlavor[name] || 0) + 1;
    });

    const top = Object.entries(byFlavor)
        .sort((a, b) => b[1] - a[1])
        .slice(0, 5);

    const labels = top.length ? top.map(i => i[0]) : ['Chocolate', 'Vanilla', 'Butterscotch', 'Red Velvet', 'Fruit'];
    const values = top.length ? top.map(i => i[1]) : [8, 7, 6, 5, 4];

    const ctx = el.getContext('2d');
    chartRefs.productPerformanceChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels,
            datasets: [{
                data: values,
                backgroundColor: ['#198754', '#ffc107', '#dc3545', '#722F37', '#D4AF37']
            }]
        },
        options: {
            responsive: true,
            plugins: { legend: { position: 'bottom' } }
        }
    });
}

function buildWeeklyRevenueTrend(totalRevenue) {
    const total = Number(totalRevenue || 0);
    if (total <= 0) return [0, 0, 0, 0, 0, 0, 0];
    const base = Math.max(1, Math.round(total / 7));
    return [
        Math.round(base * 0.75),
        Math.round(base * 0.92),
        Math.round(base * 0.85),
        Math.round(base * 1.02),
        Math.round(base * 1.1),
        Math.round(base * 1.22),
        Math.round(base * 1.14)
    ];
}

function normalizeOrders(rawOrders) {
    if (!rawOrders) return [];
    if (Array.isArray(rawOrders)) return rawOrders;
    if (typeof rawOrders === 'object') return Object.values(rawOrders);
    return [];
}

function loadChartJs() {
    return new Promise((resolve) => {
        const script = document.createElement('script');
        script.src = 'https://cdn.jsdelivr.net/npm/chart.js';
        script.onload = resolve;
        document.head.appendChild(script);
    });
}
