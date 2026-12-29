(function () {
    'use strict';

    function initMobileNav() {
        var toggle = document.querySelector('.nav-toggle');
        var menu = document.getElementById('primaryNav');
        if (!toggle || !menu) {
            return;
        }

        toggle.addEventListener('click', function () {
            var isOpen = menu.classList.toggle('is-open');
            toggle.setAttribute('aria-expanded', String(isOpen));
        });

        document.addEventListener('click', function (event) {
            if (
                menu.classList.contains('is-open') &&
                !menu.contains(event.target) &&
                !toggle.contains(event.target)
            ) {
                menu.classList.remove('is-open');
                toggle.setAttribute('aria-expanded', 'false');
            }
        });

        document.addEventListener('keydown', function (event) {
            if (event.key === 'Escape' && menu.classList.contains('is-open')) {
                menu.classList.remove('is-open');
                toggle.setAttribute('aria-expanded', 'false');
                toggle.focus();
            }
        });
    }

    function initFlashDismiss() {
        var buttons = document.querySelectorAll('[data-dismiss="flash"]');
        buttons.forEach(function (button) {
            button.addEventListener('click', function () {
                var alert = button.closest('.flash');
                if (!alert) {
                    return;
                }
                alert.classList.add('is-dismissing');
                window.setTimeout(function () {
                    alert.remove();
                }, 160);
            });
        });
    }

    function initFormLoadingStates() {
        var forms = document.querySelectorAll('form[method="post"], form[method="POST"]');
        forms.forEach(function (form) {
            form.addEventListener('submit', function () {
                if (!form.checkValidity()) {
                    return;
                }
                var button = form.querySelector('button[type="submit"], button:not([type])');
                if (!button || button.classList.contains('is-loading')) {
                    return;
                }
                button.classList.add('is-loading');
                var loadingLabel = button.getAttribute('data-loading-text');
                if (loadingLabel) {
                    button.textContent = loadingLabel;
                }
            });
        });
    }

    document.addEventListener('DOMContentLoaded', function () {
        initMobileNav();
        initFlashDismiss();
        initFormLoadingStates();
    });
})();
