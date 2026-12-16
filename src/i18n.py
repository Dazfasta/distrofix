"""Translations.  English is written in the code; other languages map English -> text.

Add a language: create locale/<code>.py with  T = {"English text": "translation", ...}
Missing strings simply fall back to English."""
import importlib, locale, os

_table = {}


def set_language(code=None):
    global _table
    code = (code or os.environ.get("FIXAPP_LANG") or locale.getlocale()[0] or "en")[:2].lower()
    try:
        _table = importlib.import_module(f"locale_{code}").T
    except ImportError:
        _table = {}
    return code


def _(text):
    return _table.get(text, text)


set_language()
