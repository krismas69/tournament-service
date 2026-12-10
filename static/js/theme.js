(function () {
    "use strict";

    var toggle = document.getElementById("theme-toggle");
    if (!toggle) return;

    function setTheme(theme) {
        document.documentElement.setAttribute("data-theme", theme);
        try {
            localStorage.setItem("theme", theme);
        } catch (e) {
            /* localStorage может быть недоступен — не критично */
        }
    }

    toggle.addEventListener("click", function () {
        var current = document.documentElement.getAttribute("data-theme");
        setTheme(current === "dark" ? "light" : "dark");
    });

    /* Реагируем на смену системной темы, если пользователь не выбирал вручную */
    try {
        var mq = window.matchMedia("(prefers-color-scheme: dark)");
        mq.addEventListener("change", function (event) {
            if (!localStorage.getItem("theme")) {
                document.documentElement.setAttribute(
                    "data-theme",
                    event.matches ? "dark" : "light"
                );
            }
        });
    } catch (e) { /* старые браузеры — не критично */ }
})();
