(function () {
    "use strict";

    var sidebar = document.getElementById("mgmt-sidebar");
    if (!sidebar) {
        return;
    }

    var toggle = document.querySelector("[data-drawer-toggle]");
    var overlay = document.querySelector(".mgmt-overlay");
    var closeButtons = document.querySelectorAll("[data-drawer-close]");
    var body = document.body;

    function isOpen() {
        return sidebar.classList.contains("is-open");
    }

    function setOpen(open) {
        sidebar.classList.toggle("is-open", open);
        body.classList.toggle("drawer-open", open);
        if (toggle) {
            toggle.setAttribute("aria-expanded", String(open));
        }
        if (overlay) {
            overlay.hidden = !open;
        }
    }

    if (toggle) {
        toggle.addEventListener("click", function () {
            setOpen(!isOpen());
        });
    }

    Array.prototype.forEach.call(closeButtons, function (button) {
        button.addEventListener("click", function () {
            if (!isOpen()) {
                return;
            }
            setOpen(false);
            if (toggle) {
                toggle.focus();
            }
        });
    });

    document.addEventListener("keydown", function (event) {
        if (event.key === "Escape" && isOpen()) {
            setOpen(false);
            if (toggle) {
                toggle.focus();
            }
        }
    });

    window.addEventListener("resize", function () {
        if (window.innerWidth > 960 && isOpen()) {
            setOpen(false);
        }
    });
})();
