/**
 * Personal Expense and Budget Tracker - Interactive Chart.js Initializer
 */

let monthlyTrendChart = null;
let categorySpendingChart = null;
let incomeVsExpenseChart = null;
let budgetVsActualChart = null;

function getChartColors() {
    const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
    return {
        textColor: isDark ? '#94a3b8' : '#64748b',
        gridColor: isDark ? 'rgba(255, 255, 255, 0.06)' : 'rgba(15, 23, 42, 0.06)',
        tooltipBg: isDark ? '#1e293b' : '#0f172a',
        tooltipText: '#ffffff'
    };
}

// 1. Monthly Expense Trend (Line Chart)
async function renderMonthlyTrendChart(year, month) {
    const canvas = document.getElementById('monthlyTrendChart');
    if (!canvas) return;

    try {
        const res = await fetch(`/analytics/api/monthly-trend?year=${year}&month=${month}`);
        const data = await res.json();
        const colors = getChartColors();
        const ctx = canvas.getContext('2d');

        // Create gradient fill
        const gradient = ctx.createLinearGradient(0, 0, 0, 300);
        gradient.addColorStop(0, 'rgba(79, 70, 229, 0.35)');
        gradient.addColorStop(1, 'rgba(79, 70, 229, 0.0)');

        if (monthlyTrendChart) {
            monthlyTrendChart.destroy();
        }

        monthlyTrendChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: data.labels.map(d => `Day ${d}`),
                datasets: [{
                    label: 'Daily Expenses',
                    data: data.data,
                    borderColor: '#4f46e5',
                    borderWidth: 2.5,
                    backgroundColor: gradient,
                    fill: true,
                    tension: 0.35,
                    pointBackgroundColor: '#4f46e5',
                    pointBorderColor: '#ffffff',
                    pointBorderWidth: 2,
                    pointRadius: 3,
                    pointHoverRadius: 6
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        backgroundColor: colors.tooltipBg,
                        titleColor: colors.tooltipText,
                        bodyColor: colors.tooltipText,
                        padding: 10,
                        cornerRadius: 8,
                        displayColors: false,
                        callbacks: {
                            label: (ctx) => `Spent: ${window.userCurrency || '$'}${Number(ctx.raw).toFixed(2)}`
                        }
                    }
                },
                scales: {
                    x: {
                        grid: { display: false },
                        ticks: { color: colors.textColor, font: { size: 11 } }
                    },
                    y: {
                        beginAtZero: true,
                        grid: { color: colors.gridColor },
                        ticks: {
                            color: colors.textColor,
                            font: { size: 11 },
                            callback: (v) => `${window.userCurrency || '$'}${v}`
                        }
                    }
                }
            }
        });
    } catch (err) {
        console.error('Error rendering monthly trend chart:', err);
    }
}

// 2. Category-wise Spending (Doughnut Chart)
async function renderCategorySpendingChart(year, month) {
    const canvas = document.getElementById('categorySpendingChart');
    if (!canvas) return;

    try {
        const res = await fetch(`/analytics/api/category-spending?year=${year}&month=${month}`);
        const data = await res.json();
        const colors = getChartColors();
        const ctx = canvas.getContext('2d');

        if (categorySpendingChart) {
            categorySpendingChart.destroy();
        }

        if (!data.labels || data.labels.length === 0) {
            // Empty placeholder
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            ctx.font = '14px Inter, sans-serif';
            ctx.fillStyle = colors.textColor;
            ctx.textAlign = 'center';
            ctx.fillText('No expenses recorded for this month', canvas.width / 2, canvas.height / 2);
            return;
        }

        categorySpendingChart = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: data.labels,
                datasets: [{
                    data: data.data,
                    backgroundColor: data.colors,
                    borderWidth: 2,
                    borderColor: document.documentElement.getAttribute('data-theme') === 'dark' ? '#1e293b' : '#ffffff',
                    hoverOffset: 6
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                cutout: '72%',
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: {
                            color: colors.textColor,
                            boxWidth: 12,
                            padding: 14,
                            font: { size: 12 }
                        }
                    },
                    tooltip: {
                        backgroundColor: colors.tooltipBg,
                        titleColor: colors.tooltipText,
                        bodyColor: colors.tooltipText,
                        padding: 10,
                        cornerRadius: 8,
                        callbacks: {
                            label: (ctx) => {
                                const val = Number(ctx.raw);
                                const total = data.total || 1;
                                const pct = ((val / total) * 100).toFixed(1);
                                return ` ${ctx.label}: ${window.userCurrency || '$'}${val.toFixed(2)} (${pct}%)`;
                            }
                        }
                    }
                }
            }
        });
    } catch (err) {
        console.error('Error rendering category spending chart:', err);
    }
}

// 3. Income vs Expense (Bar Chart - 6 Months)
async function renderIncomeVsExpenseChart() {
    const canvas = document.getElementById('incomeVsExpenseChart');
    if (!canvas) return;

    try {
        const res = await fetch('/analytics/api/income-vs-expense');
        const data = await res.json();
        const colors = getChartColors();
        const ctx = canvas.getContext('2d');

        if (incomeVsExpenseChart) {
            incomeVsExpenseChart.destroy();
        }

        incomeVsExpenseChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: data.labels,
                datasets: [
                    {
                        label: 'Income',
                        data: data.income,
                        backgroundColor: '#10b981',
                        borderRadius: 6,
                        barPercentage: 0.6,
                        categoryPercentage: 0.65
                    },
                    {
                        label: 'Expense',
                        data: data.expense,
                        backgroundColor: '#ef4444',
                        borderRadius: 6,
                        barPercentage: 0.6,
                        categoryPercentage: 0.65
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'top',
                        labels: { color: colors.textColor, boxWidth: 12, font: { size: 12 } }
                    },
                    tooltip: {
                        backgroundColor: colors.tooltipBg,
                        padding: 10,
                        cornerRadius: 8,
                        callbacks: {
                            label: (ctx) => ` ${ctx.dataset.label}: ${window.userCurrency || '$'}${Number(ctx.raw).toFixed(2)}`
                        }
                    }
                },
                scales: {
                    x: {
                        grid: { display: false },
                        ticks: { color: colors.textColor }
                    },
                    y: {
                        beginAtZero: true,
                        grid: { color: colors.gridColor },
                        ticks: {
                            color: colors.textColor,
                            callback: (v) => `${window.userCurrency || '$'}${v}`
                        }
                    }
                }
            }
        });
    } catch (err) {
        console.error('Error rendering income vs expense chart:', err);
    }
}

// 4. Budget vs Actual Spending (Bar Chart)
async function renderBudgetVsActualChart(year, month) {
    const canvas = document.getElementById('budgetVsActualChart');
    if (!canvas) return;

    try {
        const res = await fetch(`/analytics/api/budget-vs-actual?year=${year}&month=${month}`);
        const data = await res.json();
        const colors = getChartColors();
        const ctx = canvas.getContext('2d');

        if (budgetVsActualChart) {
            budgetVsActualChart.destroy();
        }

        if (!data.labels || data.labels.length === 0) {
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            ctx.font = '14px Inter, sans-serif';
            ctx.fillStyle = colors.textColor;
            ctx.textAlign = 'center';
            ctx.fillText('No category budgets configured for this month', canvas.width / 2, canvas.height / 2);
            return;
        }

        budgetVsActualChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: data.labels,
                datasets: [
                    {
                        label: 'Budget Limit',
                        data: data.budget,
                        backgroundColor: '#6366f1',
                        borderRadius: 6,
                        barPercentage: 0.6,
                        categoryPercentage: 0.7
                    },
                    {
                        label: 'Actual Spent',
                        data: data.actual,
                        backgroundColor: '#f59e0b',
                        borderRadius: 6,
                        barPercentage: 0.6,
                        categoryPercentage: 0.7
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'top',
                        labels: { color: colors.textColor, boxWidth: 12, font: { size: 12 } }
                    },
                    tooltip: {
                        backgroundColor: colors.tooltipBg,
                        padding: 10,
                        cornerRadius: 8,
                        callbacks: {
                            label: (ctx) => ` ${ctx.dataset.label}: ${window.userCurrency || '$'}${Number(ctx.raw).toFixed(2)}`
                        }
                    }
                },
                scales: {
                    x: {
                        grid: { display: false },
                        ticks: { color: colors.textColor }
                    },
                    y: {
                        beginAtZero: true,
                        grid: { color: colors.gridColor },
                        ticks: {
                            color: colors.textColor,
                            callback: (v) => `${window.userCurrency || '$'}${v}`
                        }
                    }
                }
            }
        });
    } catch (err) {
        console.error('Error rendering budget vs actual chart:', err);
    }
}

// Function to refresh all charts (e.g., when month selector changes or theme toggles)
window.refreshAllCharts = function(year, month) {
    const y = year || window.selectedAnalyticsYear || (new Date()).getFullYear();
    const m = month || window.selectedAnalyticsMonth || (new Date()).getMonth() + 1;

    renderMonthlyTrendChart(y, m);
    renderCategorySpendingChart(y, m);
    renderIncomeVsExpenseChart();
    renderBudgetVsActualChart(y, m);
};
