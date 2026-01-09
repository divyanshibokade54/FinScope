document.addEventListener("DOMContentLoaded", function () {
    const form = document.getElementById("retirementForm");
    const predictButton = document.getElementById("predictButton");
    const stockSymbolInput = document.getElementById("stockSymbol");
    const marketRegion = document.getElementById("marketRegion");

    const API_BASE_URL = "http://127.0.0.1:5000";

    let projectionChart, stockChart, allocationChart;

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

    async function validateStockSymbol() {
        const stockSymbol = stockSymbolInput.value.trim();
        const region = marketRegion.value;
        if (!stockSymbol || !region) return;

        const url = `${API_BASE_URL}/validate_stock?symbol=${stockSymbol}&region=${region}`;
        try {
            const response = await fetch(url);
            const data = await response.json();
            if (!data.valid) {
                alert("Invalid stock symbol! Please enter a valid one.");
                stockSymbolInput.value = "";
            }
        } catch (error) {
            console.error("Error validating stock symbol:", error);
            alert("Error connecting to stock validation service.");
        }
    }

    stockSymbolInput.addEventListener("blur", validateStockSymbol);
    form.addEventListener("input", validateForm);

    form.addEventListener("submit", async function (event) {
        event.preventDefault();
        await fetchResults();
    });

    async function fetchResults() {
        predictButton.disabled = true;

        const params = new URLSearchParams({
            marketRegion: marketRegion.value,
            stockSymbol: stockSymbolInput.value.trim(),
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
                document.getElementById("results").classList.remove("hidden");

                document.getElementById("projectedSavings").textContent = result.savings;
                document.getElementById("monthlyIncome").textContent = result.monthlyIncome;
                document.getElementById("stockSymbolResult").textContent = params.get("stockSymbol");
                document.getElementById("currentPrice").textContent = result.currentPrice;
                document.getElementById("predictedPrice").textContent = result.predictedPrice;
                document.getElementById("investmentAdvice").textContent = "Consider market trends before investing.";
                document.getElementById("portfolio").textContent = result.portfolio;
                document.getElementById("suggestedStocks").textContent = result.suggestedStocks.join(", ");

                drawRetirementProjectionChart(parseFloat(params.get("savings")), parseFloat(params.get("income")), parseFloat(params.get("savingRate")), parseInt(params.get("age")), parseInt(params.get("retirementAge")));
                drawStockAnalysisChart(params.get("stockSymbol"), parseFloat(result.currentPrice), parseFloat(result.predictedPrice));
                drawInvestmentAllocationChart(params.get("riskTolerance"));
            } else {
                alert(result.error || "An error occurred while processing your request.");
            }
        } catch (error) {
            console.error("Error fetching prediction:", error);
            alert("Failed to connect to the server.");
        }

        predictButton.disabled = false;
    }

    function drawRetirementProjectionChart(currentSavings, annualIncome, savingRate, age, retirementAge) {
        const years = [];
        const savings = [];
        let projectedSavings = currentSavings;
        const interestRate = 0.06;

        for (let i = age; i <= retirementAge; i++) {
            projectedSavings = (projectedSavings + (savingRate / 100) * annualIncome) * (1 + interestRate);
            years.push(i);
            savings.push(projectedSavings.toFixed(2));
        }

        if (projectionChart) projectionChart.destroy();
        const ctx = document.getElementById("projectionGraph").getContext("2d");
        projectionChart = new Chart(ctx, {
            type: "line",
            data: {
                labels: years,
                datasets: [{
                    label: "Projected Savings",
                    data: savings,
                    borderColor: "blue",
                    fill: false
                }]
            }
        });
    }

    function drawStockAnalysisChart(symbol, currentPrice, predictedPrice) {
        if (stockChart) stockChart.destroy();
        const ctx = document.getElementById("stockGraph").getContext("2d");

        const dates = ["Today", "Predicted"];
        const prices = [currentPrice, predictedPrice];

        stockChart = new Chart(ctx, {
            type: "bar",
            data: {
                labels: dates,
                datasets: [{
                    label: `Stock Price for ${symbol}`,
                    data: prices,
                    backgroundColor: ["green", "orange"]
                }]
            }
        });
    }

    function drawInvestmentAllocationChart(riskTolerance) {
        let allocations;
        if (riskTolerance === "High") {
            allocations = [80, 20];
        } else if (riskTolerance === "Medium") {
            allocations = [60, 40];
        } else {
            allocations = [30, 70];
        }

        if (allocationChart) allocationChart.destroy();
        const ctx = document.getElementById("allocationGraph").getContext("2d");
        allocationChart = new Chart(ctx, {
            type: "pie",
            data: {
                labels: ["Stocks", "Bonds"],
                datasets: [{
                    data: allocations,
                    backgroundColor: ["blue", "gray"]
                }]
            }
        });
    }
});