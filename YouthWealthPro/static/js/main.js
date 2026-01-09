// Main JavaScript file for the Youth Wealth Advisory Application

// Wait for DOM to be fully loaded
document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    const tooltipTriggerList = document.querySelectorAll('[data-bs-toggle="tooltip"]');
    const tooltipList = [...tooltipTriggerList].map(tooltipTriggerEl => new bootstrap.Tooltip(tooltipTriggerEl));
    
    // Initialize popovers
    const popoverTriggerList = document.querySelectorAll('[data-bs-toggle="popover"]');
    const popoverList = [...popoverTriggerList].map(popoverTriggerEl => new bootstrap.Popover(popoverTriggerEl));
    
    // Add active class to current nav item
    const currentLocation = window.location.pathname;
    const navLinks = document.querySelectorAll('.nav-link');
    
    navLinks.forEach(link => {
        const linkPath = link.getAttribute('href');
        if (linkPath === currentLocation) {
            link.classList.add('active');
        }
    });
    
    // Financial profile form validation
    const profileForm = document.getElementById('financial-profile-form');
    if (profileForm) {
        profileForm.addEventListener('submit', function(event) {
            if (!profileForm.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            
            profileForm.classList.add('was-validated');
        });
    }
    
    // Initialize risk appetite slider if it exists
    const riskSlider = document.getElementById('risk-appetite-slider');
    if (riskSlider) {
        riskSlider.addEventListener('input', updateRiskLevel);
    }
    
    // Add scroll to top button behavior
    const scrollToTopBtn = document.getElementById('scroll-to-top');
    if (scrollToTopBtn) {
        window.addEventListener('scroll', function() {
            if (window.pageYOffset > 300) {
                scrollToTopBtn.classList.add('show');
            } else {
                scrollToTopBtn.classList.remove('show');
            }
        });
        
        scrollToTopBtn.addEventListener('click', function() {
            window.scrollTo({
                top: 0,
                behavior: 'smooth'
            });
        });
    }
    
    // Handle sector focus selection with "Select All" option
    const selectAllSectors = document.getElementById('select-all-sectors');
    const sectorCheckboxes = document.querySelectorAll('.sector-checkbox');
    
    if (selectAllSectors && sectorCheckboxes.length) {
        selectAllSectors.addEventListener('change', function() {
            sectorCheckboxes.forEach(checkbox => {
                checkbox.checked = this.checked;
            });
        });
        
        sectorCheckboxes.forEach(checkbox => {
            checkbox.addEventListener('change', function() {
                let allChecked = true;
                sectorCheckboxes.forEach(cb => {
                    if (!cb.checked) allChecked = false;
                });
                selectAllSectors.checked = allChecked;
            });
        });
    }
    
    // Handle learning mode selection
    const learningModeRadios = document.querySelectorAll('input[name="learning_mode"]');
    const contentSections = document.querySelectorAll('.learning-content-section');
    
    if (learningModeRadios.length && contentSections.length) {
        learningModeRadios.forEach(radio => {
            radio.addEventListener('change', function() {
                const selectedMode = this.value;
                
                contentSections.forEach(section => {
                    if (section.dataset.mode === selectedMode || selectedMode === 'all') {
                        section.classList.remove('d-none');
                    } else {
                        section.classList.add('d-none');
                    }
                });
            });
        });
    }
});

// Function to update risk level display
function updateRiskLevel() {
    const slider = document.getElementById('risk-appetite-slider');
    const riskDisplay = document.getElementById('risk-level-display');
    
    if (!slider || !riskDisplay) return;
    
    const value = slider.value;
    let riskLevel, riskColor;
    
    if (value <= 3) {
        riskLevel = 'Low';
        riskColor = 'var(--bs-success)';
    } else if (value <= 7) {
        riskLevel = 'Medium';
        riskColor = 'var(--bs-warning)';
    } else {
        riskLevel = 'High';
        riskColor = 'var(--bs-danger)';
    }
    
    riskDisplay.textContent = riskLevel;
    riskDisplay.style.color = riskColor;
    
    // Update hidden input
    const riskInput = document.getElementById('risk_appetite');
    if (riskInput) {
        riskInput.value = riskLevel;
    }
}

// Function to toggle visibility of sections
function toggleSection(sectionId) {
    const section = document.getElementById(sectionId);
    if (section) {
        section.classList.toggle('d-none');
        
        // Update button text
        const button = document.querySelector(`[data-target="${sectionId}"]`);
        if (button) {
            const isHidden = section.classList.contains('d-none');
            button.innerHTML = isHidden ? 'Show Details <i class="fas fa-chevron-down"></i>' : 'Hide Details <i class="fas fa-chevron-up"></i>';
        }
    }
}

// Function to handle stock data fetching for a specific symbol
function fetchStockData(symbol, containerId) {
    const container = document.getElementById(containerId);
    
    if (!container) return;
    
    // Show loading state
    container.innerHTML = '<div class="text-center"><div class="spinner-border" role="status"><span class="visually-hidden">Loading...</span></div></div>';
    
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
            
            // Create a canvas for the chart
            const canvas = document.createElement('canvas');
            canvas.id = `chart-${symbol}`;
            container.appendChild(canvas);
            
            // Create the chart
            createStockChart(canvas.id, data);
        })
        .catch(error => {
            console.error('Error fetching stock data:', error);
            container.innerHTML = `<div class="alert alert-danger">Failed to fetch stock data: ${error.message}</div>`;
        });
}

// Function to fetch market sentiment data
function fetchMarketSentiment(containerId) {
    const container = document.getElementById(containerId);
    
    if (!container) return;
    
    // Show loading state
    container.innerHTML = '<div class="text-center"><div class="spinner-border" role="status"><span class="visually-hidden">Loading...</span></div></div>';
    
    // Fetch market sentiment data from API
    fetch('/api/market_sentiment')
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
            
            // Create sentiment display
            displayMarketSentiment(container, data);
        })
        .catch(error => {
            console.error('Error fetching market sentiment data:', error);
            container.innerHTML = `<div class="alert alert-danger">Failed to fetch market sentiment: ${error.message}</div>`;
        });
}

// Function to display market sentiment data
function displayMarketSentiment(container, data) {
    // Create sentiment indicator
    const sentimentLabel = data.sentiment.label;
    let sentimentClass = 'bg-secondary';
    
    if (sentimentLabel === 'Positive') {
        sentimentClass = 'bg-success';
    } else if (sentimentLabel === 'Negative') {
        sentimentClass = 'bg-danger';
    } else if (sentimentLabel === 'Neutral') {
        sentimentClass = 'bg-warning';
    }
    
    // Create sentiment display
    const sentimentDiv = document.createElement('div');
    sentimentDiv.className = 'mb-4';
    sentimentDiv.innerHTML = `
        <h5>Current Market Sentiment: <span class="badge ${sentimentClass}">${sentimentLabel}</span></h5>
        <div class="progress mb-3">
            <div class="progress-bar bg-success" role="progressbar" style="width: ${data.sentiment.positive}%" 
                aria-valuenow="${data.sentiment.positive}" aria-valuemin="0" aria-valuemax="100">
                Positive ${data.sentiment.positive}%
            </div>
            <div class="progress-bar bg-warning" role="progressbar" style="width: ${data.sentiment.neutral}%" 
                aria-valuenow="${data.sentiment.neutral}" aria-valuemin="0" aria-valuemax="100">
                Neutral ${data.sentiment.neutral}%
            </div>
            <div class="progress-bar bg-danger" role="progressbar" style="width: ${data.sentiment.negative}%" 
                aria-valuenow="${data.sentiment.negative}" aria-valuemin="0" aria-valuemax="100">
                Negative ${data.sentiment.negative}%
            </div>
        </div>
    `;
    container.appendChild(sentimentDiv);
    
    // Display recent news articles
    const newsDiv = document.createElement('div');
    newsDiv.className = 'mt-4';
    newsDiv.innerHTML = '<h5>Recent Market News</h5>';
    
    const newsList = document.createElement('div');
    newsList.className = 'list-group';
    
    data.articles.forEach(article => {
        let sentimentBadge = '';
        
        if (article.sentiment === 'positive') {
            sentimentBadge = '<span class="badge bg-success ms-2">Positive</span>';
        } else if (article.sentiment === 'negative') {
            sentimentBadge = '<span class="badge bg-danger ms-2">Negative</span>';
        } else {
            sentimentBadge = '<span class="badge bg-warning ms-2">Neutral</span>';
        }
        
        const newsItem = document.createElement('a');
        newsItem.href = article.url;
        newsItem.target = '_blank';
        newsItem.className = 'list-group-item list-group-item-action';
        newsItem.innerHTML = `
            <div class="d-flex w-100 justify-content-between">
                <h6 class="mb-1">${article.title} ${sentimentBadge}</h6>
                <small>${new Date(article.publishedAt).toLocaleDateString()}</small>
            </div>
            <p class="mb-1">${article.description || 'No description available'}</p>
            <small>Source: ${article.source.name}</small>
        `;
        newsList.appendChild(newsItem);
    });
    
    newsDiv.appendChild(newsList);
    container.appendChild(newsDiv);
}
