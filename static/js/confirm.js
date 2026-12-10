(function () {
    "use strict";

    document.querySelectorAll("form[data-confirm]").forEach(function (form) {
        form.addEventListener("submit", function (e) {
            var message = form.getAttribute("data-confirm") || "Вы уверены?";
            if (!window.confirm(message)) {
                e.preventDefault();
            }
        });
    });
})();