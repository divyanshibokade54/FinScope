document.addEventListener("DOMContentLoaded", function () {
    const form = document.getElementById("retirementForm");
    const predictButton = document.getElementById("predictButton");
    const stockSymbolInput = document.getElementById("stockSymbol");
    const marketRegion = document.getElementById("marketRegion");
    const loadingIndicator = document.getElementById("loadingIndicator");
    const resultsContainer = document.getElementById("results");

    const API_BASE_URL = window.location.origin;

    let projectionChart, stockChart, allocationChart, stockHistoryChart;
    let stockValidationTimer;

    /**
     * Validate form inputs and enable/disable the predict button
     */
    function validateForm() {
        const age = parseInt(document.getElementById("age").value, 10);
        const savings = parseFloat(document.getElementById("savings").value);
        const income = parseFloat(document.getElementById("income").value);
        const savingRate = parseFloat(document.getElementById("savingRate").value);
        const retirementAge = parseInt(document.getElementById("retirementAge").value, 10);
        const riskTolerance = document.getElementById("riskTolerance").value;

        if (
            marketRegion.value &&
            stockSymbolInput.value.trim() !== "" &&
            !isNaN(age) && age >= 10 && age <= 100 &&
            !isNaN(savings) && savings > 0 &&
            !isNaN(income) && income > 0 &&
            !isNaN(savingRate) && savingRate >= 0 && savingRate <= 100 &&
            !isNaN(retirementAge) && retirementAge >= 10 && retirementAge <= 100 &&
            riskTolerance
        ) {
            predictButton.disabled = false;
        } else {
            predictButton.disabled = true;
        }
    }

    /**
     * Validate stock symbol against the API
     */
    async function validateStockSymbol() {
        const stockSymbol = stockSymbolInput.value.trim().toUpperCase();
        const region = marketRegion.value;
        if (!stockSymbol || !region) return;

        // Show validation loading
        document.getElementById("stockValidationIndicator").classList.remove("d-none");

        try {
            const url = `${API_BASE_URL}/validate_stock?symbol=${stockSymbol}`;
            const response = await fetch(url);
            const data = await response.json();

            // Hide validation loading
            document.getElementById("stockValidationIndicator").classList.add("d-none");

            if (!data.valid) {
                document.getElementById("stockSymbolFeedback").textContent = "Invalid stock symbol";
                document.getElementById("stockSymbolFeedback").classList.remove("d-none");
                stockSymbolInput.classList.add("is-invalid");
            } else {
                document.getElementById("stockSymbolFeedback").classList.add("d-none");
                stockSymbolInput.classList.remove("is-invalid");
                stockSymbolInput.classList.add("is-valid");
                
                // Fetch stock history for chart
                fetchStockHistory(stockSymbol);
            }
        } catch (error) {
            console.error("Error validating stock symbol:", error);
            document.getElementById("stockValidationIndicator").classList.add("d-none");
            document.getElementById("stockSymbolFeedback").textContent = "Error connecting to validation service";
            document.getElementById("stockSymbolFeedback").classList.remove("d-none");
            stockSymbolInput.classList.add("is-invalid");
        }
    }

    /**
     * Fetch historical stock data and display in chart
     */
    async function fetchStockHistory(symbol) {
        try {
            const response = await fetch(`${API_BASE_URL}/stock_history?symbol=${symbol}&period=1y`);
            const data = await response.json();
            
            if (response.ok) {
                // Show the stock history chart container
                document.getElementById("stockHistoryContainer").classList.remove("d-none");
                
                // Draw stock history chart
                if (stockHistoryChart) stockHistoryChart.destroy();
                const ctx = document.getElementById("stockHistoryGraph").getContext("2d");
                
                stockHistoryChart = new Chart(ctx, {
                    type: "line",
                    data: {
                        labels: data.dates,
                        datasets: [{
                            label: `${symbol} Historical Prices`,
                            data: data.prices,
                            borderColor: "#4bc0c0",
                            backgroundColor: "rgba(75, 192, 192, 0.1)",
                            borderWidth: 2,
                            fill: true,
                            tension: 0.1
                        }]
                    },
                    options: {
                        responsive: true,
                        plugins: {
                            title: {
                                display: true,
                                text: `${symbol} Historical Price Data`
                            },
                            tooltip: {
                                mode: 'index',
                                intersect: false
                            }
                        },
                        scales: {
                            x: {
                                title: {
                                    display: true,
                                    text: 'Date'
                                }
                            },
                            y: {
                                title: {
                                    display: true,
                                    text: 'Price'
                                }
                            }
                        }
                    }
                });
            } else {
                document.getElementById("stockHistoryContainer").classList.add("d-none");
            }
        } catch (error) {
            console.error("Error fetching stock history:", error);
            document.getElementById("stockHistoryContainer").classList.add("d-none");
        }
    }

    /**
     * Fetch prediction results from API
     */
    async function fetchResults() {
        loadingIndicator.classList.remove("d-none");
        predictButton.disabled = true;
        resultsContainer.classList.add("d-none");

        const params = new URLSearchParams({
            marketRegion: marketRegion.value,
            stockSymbol: stockSymbolInput.value.trim().toUpperCase(),
            age: document.getElementById("age").value,
            savings: document.getElementById("savings").value,
            income: document.getElementById("income").value,
            savingRate: document.getElementById("savingRate").value,
            retirementAge: document.getElementById("retirementAge").value,
            riskTolerance: document.getElementById("riskTolerance").value,
        });

        try {
            const response = await fetch(`${API_BASE_URL}/predict?${params.toString()}`, { method: "GET" });
            const result = await response.json();

            if (response.ok) {
                displayResults(result, params);
                
                // Track successful predictions
                if (window.gtag) {
                    window.gtag('event', 'prediction_success', {
                        'stock_symbol': params.get("stockSymbol"),
                        'risk_tolerance': params.get("riskTolerance")
                    });
                }
            } else {
                showError(result.error || "An error occurred while processing your request.");
                
                // Track prediction errors
                if (window.gtag) {
                    window.gtag('event', 'prediction_error', {
                        'error_message': result.error || "Unknown error",
                        'stock_symbol': params.get("stockSymbol")
                    });
                }
            }
        } catch (error) {
            console.error("Error fetching prediction:", error);
            showError("Failed to connect to the server. Please try again later.");
            
            // Track connection errors
            if (window.gtag) {
                window.gtag('event', 'connection_error', {
                    'error_message': error.message
                });
            }
        } finally {
            loadingIndicator.classList.add("d-none");
            predictButton.disabled = false;
        }
    }

    /**
     * Display fetched results in the UI
     */
    function displayResults(result, params) {
        resultsContainer.classList.remove("d-none");
        document.getElementById("errorContainer").classList.add("d-none");

        // Update text content for result sections
        document.getElementById("projectedSavings").textContent = result.savings;
        document.getElementById("monthlyIncome").textContent = result.monthlyIncome;
        document.getElementById("stockSymbolResult").textContent = params.get("stockSymbol");
        document.getElementById("currentPrice").textContent = result.currentPrice;
        document.getElementById("predictedPrice").textContent = result.predictedPrice;
        document.getElementById("expectedRetirementValue").textContent = result.expectedStockValueAtRetirement;
        document.getElementById("investmentAdvice").textContent = result.investmentAdvice;
        document.getElementById("portfolio").textContent = result.portfolio;
        
        // Update suggested stocks with better formatting
        const stocksList = document.getElementById("suggestedStocks");
        stocksList.innerHTML = "";
        result.suggestedStocks.forEach(stock => {
            const badge = document.createElement("span");
            badge.classList.add("badge", "bg-info", "me-2", "mb-2");
            badge.textContent = stock;
            stocksList.appendChild(badge);
        });

        // Draw charts
        drawRetirementProjectionChart(result.yearlyProjections);
        drawStockAnalysisChart(
            params.get("stockSymbol"), 
            result.raw_current_price, 
            result.raw_predicted_price,
            result.raw_expected_stock_value,
            parseInt(params.get("retirementAge")) - parseInt(params.get("age"))
        );
        drawInvestmentAllocationChart(params.get("riskTolerance"));
        
        // Scroll to results
        resultsContainer.scrollIntoView({ behavior: 'smooth' });
    }

    /**
     * Show error message
     */
    function showError(message) {
        resultsContainer.classList.add("d-none");
        const errorContainer = document.getElementById("errorContainer");
        const errorMessage = document.getElementById("errorMessage");
        
        errorMessage.textContent = message;
        errorContainer.classList.remove("d-none");
        errorContainer.scrollIntoView({ behavior: 'smooth' });
    }

    /**
     * Draw retirement projection chart
     */
    function drawRetirementProjectionChart(yearlyData) {
        if (projectionChart) projectionChart.destroy();
        
        const ctx = document.getElementById("projectionGraph").getContext("2d");
        
        // Extract years and savings from yearly projections
        const years = yearlyData.map(entry => entry.age);
        const savings = yearlyData.map(entry => entry.savings);
        
        projectionChart = new Chart(ctx, {
            type: "line",
            data: {
                labels: years,
                datasets: [{
                    label: "Projected Savings",
                    data: savings,
                    borderColor: "#4bc0c0",
                    backgroundColor: "rgba(75, 192, 192, 0.1)",
                    borderWidth: 2,
                    fill: true,
                    tension: 0.1
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    title: {
                        display: true,
                        text: 'Retirement Savings Projection'
                    },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                return `Age ${context.label}: $${context.raw.toLocaleString()}`;
                            }
                        }
                    }
                },
                scales: {
                    x: {
                        title: {
                            display: true,
                            text: 'Age'
                        }
                    },
                    y: {
                        title: {
                            display: true,
                            text: 'Savings ($)'
                        }
                    }
                }
            }
        });
    }

    /**
     * Draw stock analysis chart
     */
    function drawStockAnalysisChart(symbol, currentPrice, predictedPrice, retirementPrice, yearsToRetirement) {
        if (stockChart) stockChart.destroy();
        
        const ctx = document.getElementById("stockGraph").getContext("2d");
        
        // Use a gradient from green to orange to red based on price change
        const priceChange = predictedPrice > currentPrice ? 1 : -1;
        
        stockChart = new Chart(ctx, {
            type: "bar",
            data: {
                labels: ["Current Price", "Predicted Price (Next Day)", `Estimated at Retirement (${yearsToRetirement} years)`],
                datasets: [{
                    label: `Stock Price for ${symbol}`,
                    data: [
                        currentPrice, 
                        predictedPrice, 
                        retirementPrice
                    ],
                    backgroundColor: [
                        "#36a2eb", 
                        predictedPrice > currentPrice ? "#4bc0c0" : "#ff6384",
                        "#ff9f40"
                    ],
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    title: {
                        display: true,
                        text: `${symbol} Price Analysis`
                    },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                return `$${context.raw.toLocaleString()}`;
                            }
                        }
                    }
                },
                scales: {
                    y: {
                        beginAtZero: false,
                        title: {
                            display: true,
                            text: 'Price ($)'
                        }
                    }
                }
            }
        });
    }

    /**
     * Draw investment allocation chart
     */
    function drawInvestmentAllocationChart(riskTolerance) {
        let allocations, labels, colors;
        
        if (riskTolerance === "High") {
            allocations = [80, 15, 5];
            labels = ["Stocks", "Bonds", "Cash"];
            colors = ["#36a2eb", "#ff9f40", "#ffcd56"];
        } else if (riskTolerance === "Medium") {
            allocations = [60, 30, 10];
            labels = ["Stocks", "Bonds", "Cash"];
            colors = ["#36a2eb", "#ff9f40", "#ffcd56"];
        } else {
            allocations = [30, 60, 10];
            labels = ["Stocks", "Bonds", "Cash"];
            colors = ["#36a2eb", "#ff9f40", "#ffcd56"];
        }

        if (allocationChart) allocationChart.destroy();
        
        const ctx = document.getElementById("allocationGraph").getContext("2d");
        
        allocationChart = new Chart(ctx, {
            type: "doughnut",
            data: {
                labels: labels,
                datasets: [{
                    data: allocations,
                    backgroundColor: colors,
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    title: {
                        display: true,
                        text: 'Recommended Asset Allocation'
                    },
                    legend: {
                        position: 'bottom'
                    },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                return `${context.label}: ${context.raw}%`;
                            }
                        }
                    }
                }
            }
        });
    }

    // Event listeners
    stockSymbolInput.addEventListener("blur", function() {
        if (stockSymbolInput.value.trim()) {
            validateStockSymbol();
        }
    });
    
    stockSymbolInput.addEventListener("input", function() {
        // Clear previous timer
        if (stockValidationTimer) clearTimeout(stockValidationTimer);
        
        // Remove validation styles
        stockSymbolInput.classList.remove("is-invalid", "is-valid");
        document.getElementById("stockSymbolFeedback").classList.add("d-none");
        
        // Start new timer for validation after user stops typing
        if (stockSymbolInput.value.trim()) {
            stockValidationTimer = setTimeout(validateStockSymbol, 800);
        }
    });

    form.addEventListener("input", validateForm);

    form.addEventListener("submit", function (event) {
        event.preventDefault();
        fetchResults();
    });

    // Initialize tooltips
    const tooltipTriggerList = document.querySelectorAll('[data-bs-toggle="tooltip"]');
    [...tooltipTriggerList].map(tooltipTriggerEl => new bootstrap.Tooltip(tooltipTriggerEl));

    // Initialize form validation
    validateForm();
});
