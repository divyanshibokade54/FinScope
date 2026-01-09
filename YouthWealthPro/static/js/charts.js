// Charts.js file for Youth Wealth Advisory Application

// Function to create a stock price chart using Chart.js
function createStockChart(canvasId, stockData) {
    const ctx = document.getElementById(canvasId).getContext('2d');
    
    // Format data for Chart.js
    const labels = stockData.dates;
    const priceData = stockData.prices;
    const volumeData = stockData.volumes;
    
    // Create gradient for price line
    const priceGradient = ctx.createLinearGradient(0, 0, 0, 400);
    priceGradient.addColorStop(0, 'rgba(54, 162, 235, 0.8)');
    priceGradient.addColorStop(1, 'rgba(54, 162, 235, 0.1)');
    
    // Create chart
    const chart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [
                {
                    label: `${stockData.symbol} Price`,
                    data: priceData,
                    borderColor: 'rgba(54, 162, 235, 1)',
                    backgroundColor: priceGradient,
                    borderWidth: 2,
                    fill: true,
                    tension: 0.1,
                    yAxisID: 'y'
                },
                {
                    label: 'Volume',
                    data: volumeData,
                    type: 'bar',
                    backgroundColor: 'rgba(75, 192, 192, 0.2)',
                    borderColor: 'rgba(75, 192, 192, 1)',
                    borderWidth: 1,
                    yAxisID: 'y1'
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: {
                mode: 'index',
                intersect: false
            },
            scales: {
                x: {
                    display: true,
                    title: {
                        display: true,
                        text: 'Date'
                    },
                    ticks: {
                        maxTicksLimit: 10
                    }
                },
                y: {
                    display: true,
                    position: 'left',
                    title: {
                        display: true,
                        text: 'Price'
                    }
                },
                y1: {
                    display: true,
                    position: 'right',
                    title: {
                        display: true,
                        text: 'Volume'
                    },
                    grid: {
                        drawOnChartArea: false
                    }
                }
            },
            plugins: {
                legend: {
                    position: 'top'
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            let label = context.dataset.label || '';
                            if (label) {
                                label += ': ';
                            }
                            if (context.dataset.yAxisID === 'y') {
                                label += '₹' + context.parsed.y.toFixed(2);
                            } else {
                                label += context.parsed.y.toLocaleString();
                            }
                            return label;
                        }
                    }
                }
            }
        }
    });
    
    // Add SMA lines if available
    if (stockData.sma_20 && stockData.sma_20.length > 0) {
        chart.data.datasets.push({
            label: '20-day SMA',
            data: stockData.sma_20,
            borderColor: 'rgba(255, 159, 64, 1)',
            backgroundColor: 'transparent',
            borderWidth: 1.5,
            borderDash: [5, 5],
            fill: false,
            tension: 0.1,
            yAxisID: 'y'
        });
    }
    
    if (stockData.sma_50 && stockData.sma_50.length > 0) {
        chart.data.datasets.push({
            label: '50-day SMA',
            data: stockData.sma_50,
            borderColor: 'rgba(153, 102, 255, 1)',
            backgroundColor: 'transparent',
            borderWidth: 1.5,
            borderDash: [3, 3],
            fill: false,
            tension: 0.1,
            yAxisID: 'y'
        });
    }
    
    chart.update();
    
    return chart;
}

// Function to create a donut chart for portfolio allocation
function createAllocationChart(canvasId, allocations) {
    const ctx = document.getElementById(canvasId).getContext('2d');
    
    // Extract data from allocations
    const labels = Object.keys(allocations);
    const data = labels.map(label => {
        // Remove the % sign and convert to number
        return parseFloat(allocations[label].replace('%', ''));
    });
    
    // Generate colors for each segment
    const colors = generateChartColors(labels.length);
    
    // Create chart
    const chart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: colors,
                borderColor: colors.map(color => color.replace('0.7', '1')),
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'right'
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const label = context.label || '';
                            const value = context.formattedValue;
                            return `${label}: ${value}%`;
                        }
                    }
                }
            }
        }
    });
    
    return chart;
}

// Function to create a bar chart for asset allocation
function createAssetAllocationChart(canvasId, assetAllocation) {
    const ctx = document.getElementById(canvasId).getContext('2d');
    
    // Extract data from asset allocation
    const labels = Object.keys(assetAllocation);
    const data = labels.map(label => assetAllocation[label]);
    
    // Generate colors for each segment
    const colors = [
        'rgba(54, 162, 235, 0.7)',  // Stocks - blue
        'rgba(75, 192, 192, 0.7)',  // Bonds - green
        'rgba(255, 159, 64, 0.7)',  // Fixed Deposits - orange
        'rgba(255, 205, 86, 0.7)'   // Gold - yellow
    ];
    
    // Create chart
    const chart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Allocation (%)',
                data: data,
                backgroundColor: colors,
                borderColor: colors.map(color => color.replace('0.7', '1')),
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            indexAxis: 'y',
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const value = context.formattedValue;
                            return `Allocation: ${value}%`;
                        }
                    }
                }
            },
            scales: {
                x: {
                    beginAtZero: true,
                    max: 100,
                    title: {
                        display: true,
                        text: 'Percentage (%)'
                    }
                }
            }
        }
    });
    
    return chart;
}

// Function to create sentiment analysis pie chart
function createSentimentChart(canvasId, sentimentData) {
    const ctx = document.getElementById(canvasId).getContext('2d');
    
    // Create chart
    const chart = new Chart(ctx, {
        type: 'pie',
        data: {
            labels: ['Positive', 'Neutral', 'Negative'],
            datasets: [{
                data: [
                    sentimentData.sentiment.positive,
                    sentimentData.sentiment.neutral,
                    sentimentData.sentiment.negative
                ],
                backgroundColor: [
                    'rgba(75, 192, 192, 0.7)',  // Positive - green
                    'rgba(255, 205, 86, 0.7)',  // Neutral - yellow
                    'rgba(255, 99, 132, 0.7)'   // Negative - red
                ],
                borderColor: [
                    'rgba(75, 192, 192, 1)',
                    'rgba(255, 205, 86, 1)',
                    'rgba(255, 99, 132, 1)'
                ],
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'right'
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const label = context.label || '';
                            const value = context.formattedValue;
                            return `${label}: ${value}%`;
                        }
                    }
                }
            }
        }
    });
    
    return chart;
}

// Helper function to generate chart colors
function generateChartColors(count) {
    const baseColors = [
        'rgba(54, 162, 235, 0.7)',   // blue
        'rgba(255, 99, 132, 0.7)',   // red
        'rgba(75, 192, 192, 0.7)',   // green
        'rgba(255, 159, 64, 0.7)',   // orange
        'rgba(153, 102, 255, 0.7)',  // purple
        'rgba(255, 205, 86, 0.7)',   // yellow
        'rgba(201, 203, 207, 0.7)'   // grey
    ];
    
    // If we need more colors than in our base set, generate them
    if (count <= baseColors.length) {
        return baseColors.slice(0, count);
    } else {
        const colors = [...baseColors];
        for (let i = baseColors.length; i < count; i++) {
            const r = Math.floor(Math.random() * 255);
            const g = Math.floor(Math.random() * 255);
            const b = Math.floor(Math.random() * 255);
            colors.push(`rgba(${r}, ${g}, ${b}, 0.7)`);
        }
        return colors;
    }
}
