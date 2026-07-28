document.querySelectorAll("form").forEach(form => {
    form.addEventListener("submit", () => {
        document.getElementById("loadingOverlay").style.display = "flex";
    });
});