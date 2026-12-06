# SPDX-License-Identifier: LGPL-2.1-or-later
"""Sprache der Oberfläche: Deutsch oder Englisch.

Die Texte stehen im Code auf Deutsch. ``tr`` gibt sie unverändert zurück,
wenn FreeCAD auf Deutsch läuft, und sonst die englische Fassung aus
``translations.py``. Fehlt eine Übersetzung, erscheint der deutsche Text.

Eigenschaftsnamen und Auswahlwerte (etwa ``LabelTab = "Full width"``) sind
in jeder Sprache englisch, damit Dateien und der KI-Zugang überall gleich
funktionieren.
"""

from __future__ import annotations

import FreeCAD as App

_lang = None


def language():
    """"de" oder "en", bestimmt aus FreeCADs Spracheinstellung."""
    global _lang
    if _lang is None:
        import os
        forced = os.environ.get("GFS_LANG", "")      # für Tests
        if forced in ("de", "en"):
            _lang = forced
            return _lang
        name = App.ParamGet(
            "User parameter:BaseApp/Preferences/General").GetString(
                "Language", "")
        if not name:
            try:
                from PySide import QtCore
                name = QtCore.QLocale.system().name()
            except Exception:  # noqa: BLE001 - ohne Oberfläche
                name = ""
        low = name.lower()
        _lang = "de" if (low.startswith("german") or low.startswith("de")
                         or low == "deutsch") else "en"
    return _lang


def set_language(code):
    """Sprache festlegen (für Tests und die Erzeugung des Handbuchs)."""
    global _lang
    _lang = "de" if code == "de" else "en"


def tr(text):
    if not text or language() == "de":
        return text
    from .translations import EN
    return EN.get(text, text)
