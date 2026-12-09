document.addEventListener("submit", (event) => {
    if (event.target.matches("form[data-confirm-delete]") && !window.confirm("Удалить запись?")) {
        event.preventDefault();
    }
});
