/**
 * Allied Testing FX Converter - Logic
 * Integrates with Frankfurter API for live rates.
 */

const CURRENCIES = {
    "EUR": { flag: "🇪🇺", symbol: "€", name: "Euro" },
    "USD": { flag: "🇺🇸", symbol: "$", name: "US Dollar" },
    "MDL": { flag: "🇲🇩", symbol: "L", name: "Moldovan Leu" },
    "RON": { flag: "🇷🇴", symbol: "lei", name: "Romanian Leu" },
    "UAH": { flag: "🇺🇦", symbol: "₴", name: "Ukrainian Hryvnia" },
    "GBP": { flag: "🇬🇧", symbol: "£", name: "British Pound" },
    "CHF": { flag: "🇨🇭", symbol: "Fr", name: "Swiss Franc" }
};

const API_BASE = "https://api.frankfurter.dev/v2";
// Hardcoded fallback rates for offline/file-mode use
let currentRates = {
    "USD": 1.0,
    "EUR": 0.92,
    "MDL": 17.84,
    "RON": 4.58,
    "UAH": 39.50,
    "GBP": 0.79,
    "CHF": 0.91
};
let lastFetchTime = null;

// DOM Elements
const amountInput = document.getElementById('amount-input');
const fromSelect = document.getElementById('from-currency');
const toSelect = document.getElementById('to-currency');
const convertBtn = document.getElementById('convert-btn');
const swapBtn = document.getElementById('swap-btn');
const refreshBtn = document.getElementById('refresh-btn');
const resultDisplay = document.getElementById('result-display');
const rateInfo = document.getElementById('rate-info');
const tableBody = document.getElementById('rates-table-body');
const lastUpdateSpan = document.getElementById('last-update');
const errorBanner = document.getElementById('error-banner');

/**
 * Initialize the application
 */
function init() {
    // Populate Selects
    Object.keys(CURRENCIES).forEach(code => {
        const info = CURRENCIES[code];
        const text = `${info.flag} ${info.symbol} ${info.name}`;
        
        const optFrom = new Option(text, code);
        const optTo = new Option(text, code);
        
        fromSelect.add(optFrom);
        toSelect.add(optTo);
    });

    // Default selections
    fromSelect.value = "USD";
    toSelect.value = "MDL";

    // Event Listeners
    convertBtn.addEventListener('click', performConversion);
    swapBtn.addEventListener('click', swapCurrencies);
    refreshBtn.addEventListener('click', fetchRates);
    
    // Live updates
    fromSelect.addEventListener('change', () => {
        fetchRates(); // Re-fetch to get accurate base rates if possible
    });
    toSelect.addEventListener('change', performConversion);
    amountInput.addEventListener('input', performConversion);
    
    // Auto-format input
    amountInput.addEventListener('blur', () => {
        let val = parseFloat(amountInput.value.replace(/,/g, ''));
        if (isNaN(val)) val = 0;
        amountInput.value = formatNumber(val);
    });

    // Keyboard shortcut
    window.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') performConversion();
    });

    // Initial Fetch
    fetchRates();
    performConversion();
}

/**
 * Fetch rates from API
 */
async function fetchRates() {
    const base = fromSelect.value;
    refreshBtn.innerHTML = `<span class="spinner"></span> Loading...`;

    try {
        const codes = Object.keys(CURRENCIES).join(',');
        const response = await fetch(`${API_BASE}/latest?base=${base}&symbols=${codes}`);
        
        if (!response.ok) throw new Error("API Network Error");
        
        const data = await response.json();
        currentRates = data.rates;
        currentRates[base] = 1.0; // Ensure base is included
        
        lastFetchTime = new Date();
        lastUpdateSpan.innerText = `Last Update: ${lastFetchTime.toLocaleTimeString()}`;
        
        updateTable();
        performConversion();
    } catch (error) {
        console.error(error);
    } finally {
        refreshBtn.innerHTML = `🔄 Refresh`;
    }
}

/**
 * Perform conversion and animate result
 */
function performConversion() {
    const amount = parseFloat(amountInput.value.replace(/,/g, '')) || 0;
    const from = fromSelect.value;
    const to = toSelect.value;
    
    if (!currentRates[to]) return;

    // Calculate cross-rate: (amount / rate_from_base) * rate_to_base
    const rateFrom = currentRates[from] || 1;
    const rateTo = currentRates[to] || 1;
    const result = (amount / rateFrom) * rateTo;
    const effectiveRate = rateTo / rateFrom;

    // Update info text
    rateInfo.innerText = `1 ${from} = ${formatNumber(effectiveRate, 4)} ${to}`;

    // Animate Result
    animateResult(result, to);
}

/**
 * Count-up animation for the result
 */
function animateResult(target, currencyCode) {
    const info = CURRENCIES[currencyCode];
    const duration = 300; // ms
    const startTime = performance.now();
    
    resultDisplay.classList.remove('animate-result');
    void resultDisplay.offsetWidth; // Trigger reflow
    resultDisplay.classList.add('animate-result');

    function update(now) {
        const elapsed = now - startTime;
        const progress = Math.min(elapsed / duration, 1);
        
        const currentVal = target * progress;
        resultDisplay.innerText = `= ${info.flag} ${info.symbol} ${formatNumber(currentVal)}`;

        if (progress < 1) {
            requestAnimationFrame(update);
        } else {
            resultDisplay.innerText = `= ${info.flag} ${info.symbol} ${formatNumber(target)}`;
        }
    }

    requestAnimationFrame(update);
}

/**
 * Update the "All Rates" table
 */
function updateTable() {
    tableBody.innerHTML = '';
    const base = fromSelect.value;

    Object.keys(CURRENCIES).forEach(code => {
        const info = CURRENCIES[code];
        const rate = currentRates[code] || 0;
        
        const row = document.createElement('div');
        row.className = 'table-row';
        row.innerHTML = `
            <span class="cur-code">${info.flag} ${code} — ${info.name}</span>
            <span class="cur-rate">${formatNumber(rate, 4)}</span>
        `;
        tableBody.appendChild(row);
    });
}

/**
 * Swap "From" and "To" currencies
 */
function swapCurrencies() {
    const temp = fromSelect.value;
    fromSelect.value = toSelect.value;
    toSelect.value = temp;
    
    // After swapping, we might need new rates if the base changed
    fetchRates();
}

/**
 * Helper: Format number with commas
 */
function formatNumber(num, decimals = 2) {
    return num.toLocaleString('en-US', {
        minimumFractionDigits: decimals,
        maximumFractionDigits: decimals
    });
}

// Start
init();
