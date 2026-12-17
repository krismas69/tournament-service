(function () {
    "use strict";

    // Совпадение паролей
    var pw = document.getElementById("reg-password");
    var pwConfirm = document.getElementById("reg-password-confirm");
    var pwConfirmError = document.getElementById("reg-password-confirm-error");

    if (pw && pwConfirm && pwConfirmError) {
        function checkMatch() {
            if (!pwConfirm.value) {
                pwConfirmError.hidden = true;
                return;
            }
            if (pw.value !== pwConfirm.value) {
                pwConfirmError.textContent = "Пароли не совпадают";
                pwConfirmError.hidden = false;
            } else {
                pwConfirmError.hidden = true;
            }
        }
        pw.addEventListener("input", checkMatch);
        pwConfirm.addEventListener("input", checkMatch);
    }

    // Живой счётчик символов
    document.querySelectorAll("[data-counter]").forEach(function (input) {
        var target = document.querySelector(input.dataset.counter);
        if (!target) return;
        function update() { target.textContent = input.value.length; }
        input.addEventListener("input", update);
        update();
    });
})();