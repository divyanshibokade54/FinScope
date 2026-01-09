/**
 * Youth Wealth Advisory - Single Page Application JavaScript
 */

document.addEventListener('DOMContentLoaded', function() {
    // Form validation
    const form = document.querySelector('form');
    if (form) {
        form.addEventListener('submit', function(event) {
            // Check if at least one stock type is selected
            const stockTypeInputs = document.querySelectorAll('input[name="stock_type"]:checked');
            if (stockTypeInputs.length === 0) {
                event.preventDefault();
                alert('Please select at least one stock type');
                return false;
            }
            
            // Check if at least one sector is selected
            const sectorInputs = document.querySelectorAll('input[name="sector_focus"]:checked');
            if (sectorInputs.length === 0) {
                event.preventDefault();
                alert('Please select at least one sector preference');
                return false;
            }
            
            return true;
        });
    }
    
    // Risk appetite slider interactions
    const riskAppetiteSelect = document.getElementById('risk_appetite');
    if (riskAppetiteSelect) {
        riskAppetiteSelect.addEventListener('change', function() {
            updateStockTypesByRisk(this.value);
        });
        
        // Initial update based on default value
        updateStockTypesByRisk(riskAppetiteSelect.value);
    }
    
    // Time horizon interactions
    const timeHorizonSelect = document.getElementById('time_horizon');
    if (timeHorizonSelect) {
        timeHorizonSelect.addEventListener('change', function() {
            updateTipsByTimeHorizon(this.value);
        });
    }
});

/**
 * Updates stock type checkbox selections based on risk appetite
 * @param {string} riskLevel - The selected risk level (Low, Medium, High)
 */
function updateStockTypesByRisk(riskLevel) {
    // Reset all checkboxes
    document.querySelectorAll('input[name="stock_type"]').forEach(checkbox => {
        checkbox.checked = false;
    });
    
    // Set appropriate checkboxes based on risk level
    if (riskLevel === 'Low') {
        document.getElementById('stock_type_large').checked = true;
        document.getElementById('stock_type_dividend').checked = true;
    } else if (riskLevel === 'Medium') {
        document.getElementById('stock_type_large').checked = true;
        document.getElementById('stock_type_mid').checked = true;
    } else { // High
        document.getElementById('stock_type_mid').checked = true;
        document.getElementById('stock_type_small').checked = true;
    }
}

/**
 * Shows relevant tips based on time horizon
 * @param {string} timeHorizon - The selected time horizon (Short, Medium, Long)
 */
function updateTipsByTimeHorizon(timeHorizon) {
    // This could be expanded to show different UI elements based on time horizon
    console.log(`Time horizon changed to: ${timeHorizon}`);
}

/**
 * Fetches detailed stock data for a specific symbol
 * @param {string} symbol - Stock symbol to fetch data for
 * @param {string} containerId - ID of the container to render the chart in
 */
function fetchStockData(symbol, containerId) {
    fetch(`/api/stock_data/${symbol}`)
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                console.error('Error fetching stock data:', data.error);
                return;
            }
            
            createStockChart(containerId, data);
        })
        .catch(error => {
            console.error('Error fetching stock data:', error);
        });
}

/**
 * Creates a stock price chart
 * @param {string} canvasId - Canvas element ID to render the chart on
 * @param {object} stockData - Stock data from the API
 */
function createStockChart(canvasId, stockData) {
    const ctx = document.getElementById(canvasId).getContext('2d');
    
    // Only take the last 30 data points for better visualization
    const dataPoints = 30;
    const dates = stockData.dates.slice(-dataPoints);
    const prices = stockData.prices.slice(-dataPoints);
    
    new Chart(ctx, {
        type: 'line',
        data: {
            labels: dates,
            datasets: [{
                label: `${stockData.symbol} Price`,
                data: prices,
                borderColor: '#2196F3',
                backgroundColor: 'rgba(33, 150, 243, 0.1)',
                borderWidth: 2,
                fill: true,
                tension: 0.1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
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
                    title: {
                        display: true,
                        text: 'Price'
                    }
                }
            },
            plugins: {
                legend: {
                    display: true,
                    position: 'top'
                },
                tooltip: {
                    mode: 'index',
                    intersect: false
                }
            }
        }
    });
}