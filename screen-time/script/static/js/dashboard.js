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
    
    fetch(`/?days=${days}`)
        .then(response => response.text())
        .then(html => {
            document.body.innerHTML = html;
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
