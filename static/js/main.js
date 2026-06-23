// Mood chip click → fills search input
function setQuery(text) {
    const input = document.getElementById("query");
    if (input) {
        input.value = text;
        input.focus();
    }
}

// Search button loading state
// Prevents double-submit and gives user feedback
// during the API call (which can take 2-3 seconds)
const form = document.querySelector(".search-form");
if (form) {
    form.addEventListener("submit", function () {
        const btnText   = document.getElementById("btn-text");
        const btnLoader = document.getElementById("btn-loader");
        if (btnText && btnLoader) {
            btnText.classList.add("hidden");
            btnLoader.classList.remove("hidden");
        }
    });
}