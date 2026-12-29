(function () {
    'use strict';

    var EYE_OPEN_PATHS =
        '<path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7-10-7-10-7z"/>' +
        '<circle cx="12" cy="12" r="3"/>';

    var EYE_CLOSED_PATHS =
        '<path d="M3 3l18 18"/>' +
        '<path d="M10.6 10.6a2 2 0 0 0 2.8 2.8"/>' +
        '<path d="M9.9 5.2A10.8 10.8 0 0 1 12 5c6.4 0 10 7 10 7a15 15 0 0 1-3.1 3.8"/>' +
        '<path d="M6.2 6.2C3.5 8 2 12 2 12s3.6 7 10 7c1.2 0 2.3-.2 3.3-.6"/>';

    function bindPasswordToggle(inputId, iconId, buttonSelector) {
        var input = document.getElementById(inputId);
        var icon = document.getElementById(iconId);
        var button = document.querySelector(buttonSelector);

        if (!input || !icon || !button) {
            return;
        }

        button.addEventListener('click', function () {
            var isHidden = input.type === 'password';
            input.type = isHidden ? 'text' : 'password';
            icon.innerHTML = isHidden ? EYE_CLOSED_PATHS : EYE_OPEN_PATHS;
            var label = isHidden ? 'Hide password' : 'Show password';
            button.setAttribute('aria-label', label);
            button.setAttribute('title', label);
            button.setAttribute('aria-pressed', String(isHidden));
        });
    }

    document.addEventListener('DOMContentLoaded', function () {
        bindPasswordToggle('loginPassword', 'eyeIcon', '.login-password-field .password-toggle');
        bindPasswordToggle('registerPassword', 'registerEyeIcon', '.register-split-form .password-toggle');
    });
})();
