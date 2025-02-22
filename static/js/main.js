// Main JavaScript file for Train Booking System

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Initialize date pickers
    const datePickers = document.querySelectorAll('.datepicker');
    datePickers.forEach(picker => {
        picker.addEventListener('input', validateDate);
    });

    // Search form validation
    const searchForm = document.querySelector('#search-form');
    if (searchForm) {
        searchForm.addEventListener('submit', validateSearchForm);
    }

    // Booking form validation
    const bookingForm = document.querySelector('#booking-form');
    if (bookingForm) {
        bookingForm.addEventListener('submit', validateBookingForm);
    }

    // Dynamic seat selection
    setupSeatSelection();

    // Real-time price calculation
    setupPriceCalculation();
});

// Date validation
function validateDate(event) {
    const input = event.target;
    const selectedDate = new Date(input.value);
    const today = new Date();
    
    if (selectedDate < today) {
        input.setCustomValidity('Please select a future date');
    } else {
        input.setCustomValidity('');
    }
}

// Search form validation
function validateSearchForm(event) {
    const form = event.target;
    const fromStation = form.querySelector('#from-station').value;
    const toStation = form.querySelector('#to-station').value;
    
    if (fromStation === toStation) {
        event.preventDefault();
        showError('From and To stations cannot be the same');
    }
}

// Booking form validation
function validateBookingForm(event) {
    const form = event.target;
    const passengers = form.querySelector('#passengers').value;
    const selectedSeats = document.querySelectorAll('.seat.selected').length;
    
    if (parseInt(passengers) !== selectedSeats) {
        event.preventDefault();
        showError('Please select seats for all passengers');
    }
}

// Seat selection functionality
function setupSeatSelection() {
    const seatMap = document.querySelector('.seat-map');
    if (seatMap) {
        seatMap.addEventListener('click', function(event) {
            if (event.target.classList.contains('seat') && !event.target.classList.contains('occupied')) {
                event.target.classList.toggle('selected');
                updateSelectedSeats();
            }
        });
    }
}

// Update selected seats display
function updateSelectedSeats() {
    const selectedSeats = document.querySelectorAll('.seat.selected');
    const selectedSeatsDisplay = document.querySelector('#selected-seats');
    const seatNumbers = Array.from(selectedSeats).map(seat => seat.dataset.seatNumber);
    
    if (selectedSeatsDisplay) {
        selectedSeatsDisplay.textContent = seatNumbers.join(', ');
    }
}

// Price calculation based on selected options
function setupPriceCalculation() {
    const priceInputs = document.querySelectorAll('.price-factor');
    priceInputs.forEach(input => {
        input.addEventListener('change', calculateTotalPrice);
    });
}

// Calculate total price
function calculateTotalPrice() {
    const basePrice = parseFloat(document.querySelector('#base-price').value) || 0;
    const passengers = parseInt(document.querySelector('#passengers').value) || 1;
    const classMultiplier = parseFloat(document.querySelector('#travel-class').value) || 1;
    
    const totalPrice = basePrice * passengers * classMultiplier;
    const totalPriceDisplay = document.querySelector('#total-price');
    
    if (totalPriceDisplay) {
        totalPriceDisplay.textContent = totalPrice.toFixed(2);
    }
}

// Show error message
function showError(message) {
    const alertDiv = document.createElement('div');
    alertDiv.className = 'alert alert-danger alert-dismissible fade show';
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    const container = document.querySelector('.container');
    container.insertBefore(alertDiv, container.firstChild);
}

// Add smooth scrolling to all links
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        document.querySelector(this.getAttribute('href')).scrollIntoView({
            behavior: 'smooth'
        });
    });
});
