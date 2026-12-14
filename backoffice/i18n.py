"""English / Arabic switch for the Backoffice.

The chosen language is kept in a cookie called "lang" (not in the login session,
so logging in or out does not reset it). Templates call _("English text") and get
the Arabic text when the language is Arabic; if no translation exists, the English
text is shown, so a missing translation never breaks a page.
"""
from urllib.parse import urlparse

from flask import Blueprint, make_response, redirect, request

from translations import AR, PATTERNS

LANGS = ("en", "ar")
i18n = Blueprint("i18n", __name__)


def current_lang():
    lang = request.cookies.get("lang")
    return lang if lang in LANGS else "en"


def translate(text, **values):
    """Return text in the current language. Extra keyword values fill {placeholders}."""
    text = str(text)
    if current_lang() == "ar":
        if text in AR:
            text = AR[text]
        else:
            for pattern, template in PATTERNS:
                match = pattern.match(text)
                if match:
                    return template.format(*match.groups())
    return text.format(**values) if values else text


def inject_i18n():
    """Makes _(), lang and text_dir available in every template."""
    lang = current_lang()
    return {"_": translate, "lang": lang, "text_dir": "rtl" if lang == "ar" else "ltr"}


i18n.app_context_processor(inject_i18n)


@i18n.route("/lang/<code>")
def switch(code):
    # Go back to the page the user came from, but only if it is on this same site.
    target = "/"
    came_from = urlparse(request.referrer or "")
    if came_from.netloc == request.host and came_from.path.startswith("/") and not came_from.path.startswith("//"):
        target = came_from.path + ("?" + came_from.query if came_from.query else "")
    response = make_response(redirect(target))
    if code in LANGS:
        response.set_cookie("lang", code, max_age=60 * 60 * 24 * 365, samesite="Lax")
    return response
