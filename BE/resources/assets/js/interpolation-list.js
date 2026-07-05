/**
 * interpolation-list.js — Default dates for interpolation upload form
 */
(function() {
    var fromInput = document.querySelector('input[name="valid_from"]');
    var toInput = document.querySelector('input[name="valid_to"]');
    if (fromInput) {
        fromInput.value = new Date().toISOString().split('T')[0];
    }
    if (toInput) {
        var nextYear = new Date();
        nextYear.setFullYear(nextYear.getFullYear() + 10);
        toInput.value = nextYear.toISOString().split('T')[0];
    }
})();
