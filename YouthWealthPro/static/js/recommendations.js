// Recommendations.js file for Youth Wealth Advisory Application

// Function to initialize the recommendations page
function initRecommendations() {
    // Fetch stock data for recommended stocks
    const stockCards = document.querySelectorAll('.stock-card[data-symbol]');
    
    stockCards.forEach(card => {
        const symbol = card.getAttribute('data-symbol');
        const chartContainer = card.querySelector('.stock-chart-container');
        
        if (symbol && chartContainer) {
            fetchStockDataForCard(symbol, chartContainer.id);
        }
    });
    
    // Initialize allocation chart if element exists
    const allocationChartEl = document.getElementById('allocation-chart');
    if (allocationChartEl) {
        // Get allocation data from the data attribute
        const allocationData = allocationChartEl.getAttribute('data-allocation');
        if (allocationData) {
            try {
                const allocations = JSON.parse(allocationData);
                createAllocationChart('allocation-chart', allocations);
            } catch (e) {
                console.error('Error parsing allocation data:', e);
                allocationChartEl.parentElement.innerHTML = '<div class="alert alert-danger">Error loading allocation data</div>';
            }
        }
    }
    
    // Fetch market sentiment if sentiment container exists
    const sentimentContainer = document.getElementById('market-sentiment-container');
    if (sentimentContainer) {
        fetchMarketSentiment('market-sentiment-container');
    }
    
    // Initialize filter controls
    initializeFilters();
}

// Function to fetch stock data for a single card
function fetchStockDataForCard(symbol, containerId) {
    const container = document.getElementById(containerId);
    
    if (!container) return;
    
    // Show loading state
    container.innerHTML = '<div class="d-flex justify-content-center"><div class="spinner-border spinner-border-sm text-primary" role="status"><span class="visually-hidden">Loading...</span></div></div>';
    
    // Fetch stock data from API
    fetch(`/api/stock_data/${symbol}`)
        .then(response => {
            if (!response.ok) {
                throw new Error('Network response was not ok');
            }
            return response.json();
        })
        .then(data => {
            container.innerHTML = ''; // Clear loading indicator
            
            if (data.error) {
                container.innerHTML = `<div class="alert alert-danger">${data.error}</div>`;
                return;
            }
            
            // Create a mini chart with limited data (last 10 data points)
            createMiniStockChart(container, data, 10);
            
            // Update price and performance information
            updateStockCardInfo(symbol, data);
        })
        .catch(error => {
            console.error('Error fetching stock data:', error);
            container.innerHTML = `<div class="alert alert-danger">Failed to load chart</div>`;
        });
}

// Function to create a mini stock chart
function createMiniStockChart(container, stockData, dataPoints = 10) {
    // Create canvas element
    const canvas = document.createElement('canvas');
    container.appendChild(canvas);
    
    // Get the last N data points
    const trimmedDates = stockData.dates.slice(-dataPoints);
    const trimmedPrices = stockData.prices.slice(-dataPoints);
    
    // Determine if the stock is trending up or down
    const firstPrice = trimmedPrices[0];
    const lastPrice = trimmedPrices[trimmedPrices.length - 1];
    const isUp = lastPrice > firstPrice;
    
    // Set colors based on trend
    const lineColor = isUp ? 'rgba(40, 167, 69, 1)' : 'rgba(220, 53, 69, 1)';
    const fillColor = isUp ? 'rgba(40, 167, 69, 0.1)' : 'rgba(220, 53, 69, 0.1)';
    
    // Create chart
    const chart = new Chart(canvas, {
        type: 'line',
        data: {
            labels: trimmedDates,
            datasets: [{
                label: `${stockData.symbol} Price`,
                data: trimmedPrices,
                borderColor: lineColor,
                backgroundColor: fillColor,
                borderWidth: 2,
                fill: true,
                tension: 0.1,
                pointRadius: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    enabled: true,
                    mode: 'index',
                    intersect: false,
                    callbacks: {
                        label: function(context) {
                            return `₹${context.parsed.y.toFixed(2)}`;
                        }
                    }
                }
            },
            scales: {
                x: {
                    display: false
                },
                y: {
                    display: false
                }
            }
        }
    });
}

// Function to update stock card information
function updateStockCardInfo(symbol, stockData) {
    const card = document.querySelector(`.stock-card[data-symbol="${symbol}"]`);
    if (!card) return;
    
    const priceEl = card.querySelector('.stock-price');
    const changeEl = card.querySelector('.stock-change');
    
    if (priceEl && stockData.prices.length > 0) {
        const currentPrice = stockData.prices[stockData.prices.length - 1];
        priceEl.textContent = `₹${currentPrice.toFixed(2)}`;
    }
    
    if (changeEl && stockData.prices.length > 1) {
        const currentPrice = stockData.prices[stockData.prices.length - 1];
        const previousPrice = stockData.prices[stockData.prices.length - 2];
        const change = ((currentPrice - previousPrice) / previousPrice) * 100;
        
        changeEl.textContent = `${change >= 0 ? '+' : ''}${change.toFixed(2)}%`;
        changeEl.className = change >= 0 ? 'stock-change text-success' : 'stock-change text-danger';
    }
}

// Function to initialize filter controls
function initializeFilters() {
    const stockTypeFilter = document.getElementById('stock-type-filter');
    const sectorFilter = document.getElementById('sector-filter');
    const sortBy = document.getElementById('sort-by');
    
    const filterHandler = () => applyFilters(stockTypeFilter, sectorFilter, sortBy);
    
    if (stockTypeFilter) stockTypeFilter.addEventListener('change', filterHandler);
    if (sectorFilter) sectorFilter.addEventListener('change', filterHandler);
    if (sortBy) sortBy.addEventListener('change', filterHandler);
}

// Function to apply filters to stock recommendations
function applyFilters(stockTypeFilter, sectorFilter, sortBy) {
    const stockCards = document.querySelectorAll('.stock-card');
    
    stockCards.forEach(card => {
        let visible = true;
        
        // Apply stock type filter
        if (stockTypeFilter && stockTypeFilter.value !== 'all') {
            const cardStockType = card.getAttribute('data-stock-type');
            if (cardStockType !== stockTypeFilter.value) {
                visible = false;
            }
        }
        
        // Apply sector filter
        if (sectorFilter && sectorFilter.value !== 'all' && visible) {
            const cardSector = card.getAttribute('data-sector');
            if (cardSector !== sectorFilter.value) {
                visible = false;
            }
        }
        
        // Toggle visibility
        card.style.display = visible ? '' : 'none';
    });
    
    // Apply sorting
    if (sortBy && sortBy.value !== 'default') {
        sortStockCards(sortBy.value);
    }
}

// Function to sort stock cards
function sortStockCards(sortCriteria) {
    const stockContainer = document.querySelector('.stock-cards-container');
    if (!stockContainer) return;
    
    const stockCards = Array.from(document.querySelectorAll('.stock-card'));
    
    stockCards.sort((a, b) => {
        if (sortCriteria === 'price-asc') {
            const priceA = parseFloat(a.getAttribute('data-price') || '0');
            const priceB = parseFloat(b.getAttribute('data-price') || '0');
            return priceA - priceB;
        } else if (sortCriteria === 'price-desc') {
            const priceA = parseFloat(a.getAttribute('data-price') || '0');
            const priceB = parseFloat(b.getAttribute('data-price') || '0');
            return priceB - priceA;
        } else if (sortCriteria === 'performance-asc') {
            const perfA = parseFloat(a.getAttribute('data-performance') || '0');
            const perfB = parseFloat(b.getAttribute('data-performance') || '0');
            return perfA - perfB;
        } else if (sortCriteria === 'performance-desc') {
            const perfA = parseFloat(a.getAttribute('data-performance') || '0');
            const perfB = parseFloat(b.getAttribute('data-performance') || '0');
            return perfB - perfA;
        } else if (sortCriteria === 'alphabetical') {
            const nameA = a.getAttribute('data-name') || '';
            const nameB = b.getAttribute('data-name') || '';
            return nameA.localeCompare(nameB);
        }
        return 0;
    });
    
    // Reappend sorted cards
    stockCards.forEach(card => {
        stockContainer.appendChild(card);
    });
}

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    // Initialize recommendations page if we're on that page
    if (document.querySelector('.recommendations-page')) {
        initRecommendations();
    }
});
