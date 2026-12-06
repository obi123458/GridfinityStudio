# SPDX-License-Identifier: LGPL-2.1-or-later
"""Listet alle Texte der Oberfläche auf, die eine Übersetzung brauchen.

Aufruf:  python3 docs/werkzeuge/texte_sammeln.py
Gibt die Texte aus, für die in gfstudio/translations.py noch kein
englischer Eintrag steht. Ohne Ausgabe ist die Übersetzung vollständig.
"""
import ast
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def consts(node, out):
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        out.append(node.value)
    elif isinstance(node, ast.BinOp):
        consts(node.left, out)
        if isinstance(node.op, ast.Add):
            consts(node.right, out)
    elif isinstance(node, ast.IfExp):
        consts(node.body, out)
        consts(node.orelse, out)
    elif isinstance(node, (ast.Tuple, ast.List)):
        for e in node.elts:
            consts(e, out)
    elif isinstance(node, ast.Call) and getattr(node.func, "id", "") == "tr":
        for a in node.args:
            consts(a, out)


def collect():
    found = []
    files = [os.path.join(ROOT, "gfstudio", n)
             for n in sorted(os.listdir(os.path.join(ROOT, "gfstudio")))
             if n.endswith(".py") and n not in ("translations.py",)]
    files.append(os.path.join(ROOT, "InitGui.py"))
    for path in files:
        tree = ast.parse(open(path, encoding="utf-8").read())
        short = {}       # Gruppennamen wie G = "1 Größe"
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                tgt, val = node.targets[0], node.value
                names = [tgt] if isinstance(tgt, ast.Name) else (
                    tgt.elts if isinstance(tgt, ast.Tuple) else [])
                vals = [val] if not isinstance(val, ast.Tuple) else val.elts
                for n, v in zip(names, vals):
                    if not isinstance(n, ast.Name):
                        continue
                    if isinstance(v, ast.Constant) and isinstance(v.value, str):
                        if len(n.id) == 1 and n.id.isupper():
                            short[n.id] = v.value
                            found.append(v.value)   # Gruppenname
                        if n.id in ("text", "tip"):
                            found.append(v.value)
                    elif n.id in ("text", "tip"):
                        consts(v, found)
                if isinstance(tgt, ast.Name) and tgt.id in (
                        "TITLES", "names", "head", "KINDS"):
                    for sub in ast.walk(val):
                        if isinstance(sub, ast.Constant) and isinstance(
                                sub.value, str) and not sub.value.endswith(
                                    ".svg"):
                            found.append(sub.value)
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            name = getattr(node.func, "id", "")
            if name == "tr":
                for a in node.args:
                    consts(a, found)
            elif name in ("_add", "_enum"):
                idx = (3, 4) if name == "_add" else (2, 3)
                for i in idx:
                    if i < len(node.args):
                        a = node.args[i]
                        if isinstance(a, ast.Name):
                            found.append(short.get(a.id, ""))
                        else:
                            consts(a, found)
            elif name == "_int" or getattr(node.func, "attr", "") == "_int":
                for a in node.args[2:3]:
                    consts(a, found)
            elif getattr(node.func, "attr", "") == "get" and len(
                    node.args) == 2:
                consts(node.args[1], found)        # Ersatzwert wie "Teil"
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign) and isinstance(
                    node.targets[0], ast.Name) and \
                    node.targets[0].id == "GROUPS":
                for sub in ast.walk(node.value):
                    if isinstance(sub, ast.Constant) and isinstance(
                            sub.value, str):
                        found.append(sub.value)
    seen, out = set(), []
    for t in found:
        if t and t not in seen and re.search(r"[A-Za-zÄÖÜäöüß]{2}", t):
            seen.add(t)
            out.append(t)
    return out


if __name__ == "__main__":
    sys.path.insert(0, ROOT)
    texts = collect()
    try:
        ns = {}
        exec(open(os.path.join(ROOT, "gfstudio", "translations.py"),
                  encoding="utf-8").read(), ns)
        have = ns["EN"]
    except OSError:
        have = {}
    missing = [t for t in texts if t not in have]
    for t in missing:
        print(repr(t))
    print("# %d Texte, %d ohne Übersetzung, %d überzählige Einträge"
          % (len(texts), len(missing),
             len([k for k in have if k not in texts])), file=sys.stderr)
