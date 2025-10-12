// Screen Time Dashboard JavaScript

let dailyChart, hourlyChart, weeklyChart;

function initializeCharts(dailyData, hourlyData, weeklyData) {
    // Daily Chart
    const dailyCtx = document.getElementById('dailyChart').getContext('2d');
    dailyChart = new Chart(dailyCtx, {
        type: 'line',
        data: {
            labels: dailyData.map(d => d.date),
            datasets: [{
                label: 'Screen Time (hours)',
                data: dailyData.map(d => d.duration_hours),
                borderColor: 'rgb(75, 192, 192)',
                backgroundColor: 'rgba(75, 192, 192, 0.2)',
                tension: 0.1,
                fill: true
            }, {
                label: 'Log Entries',
                data: dailyData.map(d => d.entries),
                borderColor: 'rgb(255, 99, 132)',
                backgroundColor: 'rgba(255, 99, 132, 0.2)',
                tension: 0.1,
                yAxisID: 'y1'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    type: 'linear',
                    display: true,
                    position: 'left',
                    title: {
                        display: true,
                        text: 'Hours'
                    }
                },
                y1: {
                    type: 'linear',
                    display: true,
                    position: 'right',
                    title: {
                        display: true,
                        text: 'Entries'
                    },
                    grid: {
                        drawOnChartArea: false,
                    },
                }
            },
            plugins: {
                legend: {
                    position: 'top',
                },
                title: {
                    display: false
                }
            }
        }
    });

    // Hourly Chart
    const hourlyCtx = document.getElementById('hourlyChart').getContext('2d');
    hourlyChart = new Chart(hourlyCtx, {
        type: 'bar',
        data: {
            labels: hourlyData.map(h => h.hour + ':00'),
            datasets: [{
                label: 'Screen Time (hours)',
                data: hourlyData.map(h => h.duration_hours),
                backgroundColor: 'rgba(54, 162, 235, 0.6)',
                borderColor: 'rgba(54, 162, 235, 1)',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'Hours'
                    }
                },
                x: {
                    title: {
                        display: true,
                        text: 'Hour of Day'
                    }
                }
            },
            plugins: {
                legend: {
                    display: false
                }
            }
        }
    });

    // Weekly Chart
    const weeklyCtx = document.getElementById('weeklyChart').getContext('2d');
    weeklyChart = new Chart(weeklyCtx, {
        type: 'bar',
        data: {
            labels: weeklyData.map(w => w.day),
            datasets: [{
                label: 'Average Hours',
                data: weeklyData.map(w => w.avg_hours),
                backgroundColor: 'rgba(75, 192, 192, 0.6)',
                borderColor: 'rgba(75, 192, 192, 1)',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'Average Hours'
                    }
                }
            },
            plugins: {
                legend: {
                    display: false
                }
            }
        }
    });
}

function refreshData() {
    const days = document.getElementById('daysSelect').value;
    showStatus('Refreshing data...', 'info');
    
    // Fetch data from API endpoints instead of replacing entire page
    Promise.all([
        fetch(`/api/stats/summary?days=${days}`).then(r => r.json()),
        fetch(`/api/stats/daily?days=${days}`).then(r => r.json()),
        fetch(`/api/stats/hourly?days=${days}`).then(r => r.json()),
        fetch(`/api/stats/weekly?days=${days}`).then(r => r.json())
    ])
    .then(([summaryStats, dailyStats, hourlyStats, weeklyStats]) => {
        // Update summary cards
        updateSummaryCards(summaryStats);
        
        // Update charts with new data
        updateCharts(dailyStats, hourlyStats, weeklyStats);
        
        // Update data table
        updateDataTable(dailyStats);
        
        showStatus('Data refreshed successfully', 'success');
    })
    .catch(error => {
        console.error('Error refreshing data:', error);
        showStatus('Error refreshing data', 'error');
    });
}

function changeDays() {
    refreshData();
}

function updateSummaryCards(summaryStats) {
    // Update summary cards with new data
    const cards = document.querySelectorAll('.card-body h2');
    if (cards.length >= 4) {
        cards[0].textContent = summaryStats.total_entries;
        cards[1].textContent = summaryStats.total_hours;
        cards[2].textContent = summaryStats.avg_daily_hours;
        cards[3].textContent = summaryStats.days_analyzed;
    }
}

function updateCharts(dailyStats, hourlyStats, weeklyStats) {
    // Update daily chart
    if (dailyChart) {
        dailyChart.data.labels = dailyStats.map(d => d.date);
        dailyChart.data.datasets[0].data = dailyStats.map(d => d.duration_hours);
        dailyChart.data.datasets[1].data = dailyStats.map(d => d.entries);
        dailyChart.update();
    }
    
    // Update hourly chart
    if (hourlyChart) {
        hourlyChart.data.labels = hourlyStats.map(h => h.hour + ':00');
        hourlyChart.data.datasets[0].data = hourlyStats.map(h => h.duration_hours);
        hourlyChart.update();
    }
    
    // Update weekly chart
    if (weeklyChart) {
        weeklyChart.data.labels = weeklyStats.map(w => w.day);
        weeklyChart.data.datasets[0].data = weeklyStats.map(w => w.avg_hours);
        weeklyChart.update();
    }
}

function updateDataTable(dailyStats) {
    // Update the data table
    const tbody = document.querySelector('.table tbody');
    if (tbody) {
        tbody.innerHTML = dailyStats.map(stat => `
            <tr>
                <td>${stat.date}</td>
                <td>${stat.entries}</td>
                <td>${stat.duration_hours.toFixed(2)}</td>
            </tr>
        `).join('');
    }
}

function triggerSync() {
    showStatus('Syncing to git...', 'info');
    
    fetch('/api/sync', { method: 'POST' })
        .then(response => response.json())
        .then(data => {
            if (data.status === 'success') {
                showStatus('Data synced successfully', 'success');
            } else {
                showStatus('Sync failed: ' + data.message, 'error');
            }
        })
        .catch(error => {
            console.error('Error syncing:', error);
            showStatus('Error syncing data', 'error');
        });
}

function logActivity() {
    showStatus('Logging activity...', 'info');
    
    fetch('/api/log', { 
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            activity_type: 'screen_active',
            duration_seconds: null
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success') {
            showStatus('Activity logged successfully', 'success');
            // Refresh data after logging
            setTimeout(refreshData, 1000);
        } else {
            showStatus('Error logging activity', 'error');
        }
    })
    .catch(error => {
        console.error('Error logging activity:', error);
        showStatus('Error logging activity', 'error');
    });
}

function showStatus(message, type) {
    const statusElement = document.getElementById('statusIndicator');
    const lastUpdateElement = document.getElementById('lastUpdate');
    
    if (lastUpdateElement) {
        lastUpdateElement.textContent = message;
        lastUpdateElement.className = `text-${type === 'success' ? 'success' : type === 'error' ? 'danger' : 'info'} status-update`;
    }
    
    // Auto-hide success messages after 3 seconds
    if (type === 'success') {
        setTimeout(() => {
            if (lastUpdateElement) {
                lastUpdateElement.textContent = `Last updated: ${new Date().toLocaleTimeString()}`;
                lastUpdateElement.className = 'text-muted';
            }
        }, 3000);
    }
}

// Auto-refresh every 5 minutes
setInterval(() => {
    refreshData();
}, 5 * 60 * 1000);

// Initialize tooltips and set current time
document.addEventListener('DOMContentLoaded', function() {
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Set current time
    const currentTimeElement = document.getElementById('currentTime');
    if (currentTimeElement) {
        currentTimeElement.textContent = new Date().toLocaleTimeString();
    }
});
