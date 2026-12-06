# SPDX-License-Identifier: LGPL-2.1-or-later
"""Gridfinity Studio für FreeCAD.

Dokumente aus Versionen bis 0.15.4 nennen ihre Klassen noch unter dem alten
Modulnamen ``gfstudio`` (zum Beispiel ``gfstudio.features``). Damit sie sich
weiter öffnen lassen, leitet ``_OldName`` diesen einen Namen bei Bedarf auf
dieses Paket um. Geladen wird dabei erst, wenn ein solches Dokument geöffnet
wird; neue Dokumente verwenden nur noch ``freecad.gridfinity_studio``.
"""

import importlib
import importlib.abc
import importlib.util
import sys

_OLD = "gfstudio"


class _OldName(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    """Leitet ``gfstudio`` und ``gfstudio.<modul>`` auf dieses Paket um."""

    def find_spec(self, name, path=None, target=None):
        if name != _OLD and not name.startswith(_OLD + "."):
            return None
        return importlib.util.spec_from_loader(name, self)

    def create_module(self, spec):
        module = importlib.import_module(__name__ + spec.name[len(_OLD):])
        sys.modules[spec.name] = module
        return module

    def exec_module(self, module):
        pass


if not any(isinstance(f, _OldName) for f in sys.meta_path):
    # vorn, sonst lädt der Dateisucher eine zweite Kopie der Module
    sys.meta_path.insert(0, _OldName())
