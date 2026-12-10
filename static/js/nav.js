(function () {
    "use strict";

    var burger = document.getElementById("burger");
    var nav = document.getElementById("site-nav");
    if (!burger || !nav) return;

    function close() {
        nav.classList.remove("is-open");
        burger.setAttribute("aria-expanded", "false");
        burger.setAttribute("aria-label", "Открыть меню");
    }

    function open() {
        nav.classList.add("is-open");
        burger.setAttribute("aria-expanded", "true");
        burger.setAttribute("aria-label", "Закрыть меню");
    }

    burger.addEventListener("click", function () {
        if (nav.classList.contains("is-open")) {
            close();
        } else {
            open();
        }
    });

    /* Escape — закрыть */
    document.addEventListener("keydown", function (e) {
        if (e.key === "Escape" && nav.classList.contains("is-open")) {
            close();
            burger.focus();
        }
    });
})();
