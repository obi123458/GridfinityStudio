# Gridfinity Studio

Ein Arbeitsbereich für [FreeCAD](https://www.freecad.org), der Teile für das
Ordnungssystem [Gridfinity](https://gridfinity.xyz) erzeugt: Bins, Lochbins,
fertige Halter, Deckel, Baseplates und Bins mit Vertiefungen, die aus einem
Foto deiner Werkzeuge entstehen. Alle Teile bleiben einstellbar.

*English version: [README.md](README.md)*

![Bin mit vier Vertiefungen, aus einem Foto erzeugt](docs/images/de/light/photo_result_iso.png)

> **Mit einer KI programmiert.** Dieses Addon wurde mit Claude programmiert
> (Claude Fable 5.2, über Claude Code). Ein Mensch hat die Anforderungen
> gestellt und die Funktionen in FreeCAD ausprobiert; den Code selbst hat die
> KI erzeugt, und kein Mensch hat ihn Zeile für Zeile geprüft. Details stehen
> unter [Entstehung](#entstehung).

## Was es kann

| Bereich | Funktionen |
|---|---|
| **Bins** | Größe und Höhe, halbe Felder (2,5 × 1,5), L-, T- und U-Formen, Fächer in beide Richtungen, eigene Fachteilung, Stapelrand normal oder schmal, Schöpfschräge, Etikettenlaschen mit graviertem Text oder Aufnahme für Klick-Etiketten (Cullenect), Schiebedeckel, Griffausschnitt in jeder Wand, Textgravur, drei Wandmuster, Sparboden, Magnetlöcher (glatt, zum Einpressen, mit Fase, seitlicher Einschub) und Schraubenlöcher, lose Trennwände in Steckschlitzen |
| **Lochbins und Halter** | Lochraster rund, quadratisch, Sechskant oder als Schlitze; fertige Halter für Batterien, Akkus, Bits, SD-Karten, USB-Sticks und Stifte |
| **Vertiefung nach Foto** | Foto laden, Maßstab an einem Lineal einstellen, Konturen nachfahren; mehrere Teile in einem Bin oder in einzelnen; Fingermulden; Umriss als Skizze und Tiefe als Tasche in Part Design; wahlweise ein Seitenfoto für die Form der Unterseite |
| **Ausschnitt-Bin** | Einlegetasche für beliebige Körper, etwa importierte STEP- oder STL-Modelle |
| **Baseplates** | offen, mit Magneten, Schrauben, massivem Boden oder Taschen für Gewichte; Löcher zum Verschrauben; Anpassung an Schubladenmaße mit massivem Rand oder angeschnittenen Zellen; umlaufender Rand; Zerlegen fürs Druckbett mit Schwalbenschwänzen, losen Doppelschwalbenschwänzen oder Schraubenlöchern |
| **Werkzeuge** | freie Felder füllen, Bins anordnen, duplizieren, Druckliste, Export als STL, 3MF oder STEP, Übergabe an Part Design |
| **KI-Zugang** | MCP-Server, über den ein KI-Programm Teile anlegen und im Foto-Fenster mithelfen kann |

Jede Funktion ist im **[Handbuch](docs/Handbuch.md)** mit Bildern beschrieben.

![Foto-Fenster mit vier nachgezeichneten Werkzeugen](docs/images/de/light/photo_several.jpg)

## Sprache

Die Oberfläche gibt es auf Deutsch und Englisch. Sie richtet sich nach der
Spracheinstellung von FreeCAD: Deutsch, wenn FreeCAD auf Deutsch steht, sonst
Englisch. Eigenschaftsnamen und die Werte von Auswahl-Eigenschaften sind in
beiden Sprachen englisch. Die Kommentare im Code sind deutsch.

## Voraussetzungen

- FreeCAD 1.0 oder neuer. Entwickelt wurde mit FreeCAD 26.3 unter macOS;
  unter Windows 10 mit FreeCAD 26.3 laufen alle automatischen Tests ebenfalls
  durch. Unter Linux ist das Addon nicht ausprobiert.
- Für „Vertiefung nach Foto“ mit Seitenprofil und für den Ausschnitt-Bin:
  numpy, scipy, matplotlib und contourpy. Die offiziellen FreeCAD-Pakete
  bringen sie mit.

## Installation

Das Addon steht noch nicht in der offiziellen Addon-Liste von FreeCAD, der
Addon-Manager kann es aber aus diesem Repository installieren:

1. In FreeCAD die Einstellungen öffnen, Seite **Addon-Manager**, und unter
   **Benutzerdefinierte Repositorien** einen Eintrag hinzufügen: URL
   `https://github.com/obi123458/GridfinityStudio`, Zweig `main`.
2. **Werkzeuge → Addon-Manager** öffnen, nach „Gridfinity“ suchen,
   **GridfinityStudio** öffnen und auf **Installieren** klicken.
3. FreeCAD neu starten und den Arbeitsbereich **Gridfinity Studio** wählen.

Spätere Versionen bietet der Addon-Manager als Aktualisierung an.

Alternativ installierst du es von Hand in den Mod-Ordner deines
FreeCAD-Benutzerverzeichnisses:

```bash
cd "PFAD/ZU/DEINEM/FreeCAD/Mod"
git clone https://github.com/obi123458/GridfinityStudio.git
```

Den Ordner findest du in der Python-Konsole von FreeCAD mit
`FreeCAD.getUserAppDataDir()`; darin liegt `Mod`. Unter macOS ist das zum
Beispiel `~/Library/Application Support/FreeCAD/v1-1/Mod`, unter Windows
`%APPDATA%\FreeCAD\v26-3\Mod` (gibt es `Mod` noch nicht, legst du den Ordner
an). Danach FreeCAD neu starten und den Arbeitsbereich **Gridfinity Studio**
wählen.

## Erste Schritte

1. Arbeitsbereich **Gridfinity Studio** wählen.
2. **Baseplate** klicken und im Einstellfeld die Felder festlegen.
3. **Bin** klicken: Er landet auf dem ersten freien Feld der Baseplate.
4. Weitere Optionen im Daten-Reiter des Teils einstellen.
5. **Teile exportieren** speichert alles als STL, 3MF oder STEP.

## KI-Zugang (MCP)

In FreeCAD **KI-Zugang (MCP)** einschalten, dann den Server im KI-Programm
eintragen, zum Beispiel in Claude Code:

```bash
claude mcp add gridfinity-studio -- python3 /PFAD/ZU/GridfinityStudio/mcp/server.py
```

Der Server braucht nur ein normales Python 3 ohne Zusatzpakete. Unter Windows
heißt der Aufruf je nach Installation `python3`, `python` oder `py`.

Der Zugang ist standardmäßig aus, gilt nur auf dem eigenen Rechner, ist mit
einem Kennwort gesichert und führt keinen fremden Code aus. Näheres im
[Handbuch](docs/Handbuch.md#6-ki-zugang-mcp).

## Stand und Grenzen

- **Geprüft:** Automatische Tests prüfen, dass die Körper gültig und
  maßhaltig sind und dass Bin, Baseplate und Deckel im Rechner ohne
  Überschneidung zusammenpassen. Die Bedienung wurde in FreeCAD ausprobiert.
- **Gedruckt:** Ein Testsatz wurde auf einem Bambu Lab H2D gedruckt, passt
  und funktioniert: Bin, Deckel und offene Baseplate mit ihren kleinen Verbindern; Magnetlöcher mit Quetschrippen, seitlichem Einschub und stützenfrei druckbare Magnet-Schrauben-Löcher; Schiebedeckel; Aufnahme für Klick-Etiketten; L-förmiger Bin mit Sparboden; Bin mit halbem Feld; Baseplate mit Boden und losen Doppelschwalbenschwänzen.
- **Nicht geprüft:** Die Lochmaße der Halter, Vertiefungen nach Foto,
  Wandmuster sowie die Baseplate für Gewichte und die verschraubbare
  Baseplate sind nicht gedruckt. Andere Drucker und Materialien können
  andere Spiele brauchen.
- **Eingriffe außerhalb des eigenen Arbeitsbereichs:** Das Addon fügt der
  Part-Design-Leiste einen Zurück-Knopf hinzu und sichert unter macOS beim
  Beenden die FreeCAD-Einstellungen selbst (abschaltbar, siehe Handbuch).
  Wegen dieser beiden Punkte erfüllt es die Regeln des offiziellen
  Addon-Verzeichnisses derzeit nicht.

Weitere Eigenheiten stehen im
[Handbuch](docs/Handbuch.md#7-grenzen-und-bekannte-eigenheiten).

## Tests

```bash
/Applications/FreeCAD.app/Contents/Resources/bin/python tests/test_geometry.py
/Applications/FreeCAD.app/Contents/Resources/bin/python tests/test_document.py
python3 docs/tools/check_translations.py
bash tests/run_gui_tests.sh
```

Der letzte startet FreeCAD ohne sichtbares Fenster und löst jeden Befehl, das
Einstellfeld, das Foto-Fenster und den KI-Zugriff aus, in Deutsch und
Englisch, mit frischem Profil (etwa drei Minuten).

Die ersten beiden laufen ohne Oberfläche mit dem Python, das FreeCAD
mitbringt; für den zweiten wählt `GFS_LANG=en` oder `GFS_LANG=de` die
Sprache. Der dritte listet Oberflächentexte, denen noch die englische
Übersetzung fehlt. Bilder und Handbücher lassen sich mit den Skripten in
`docs/tools` neu erzeugen.

Unter Windows laufen dieselben Tests in Git Bash; das Oberflächen-Skript
findet FreeCAD unter `C:\Program Files\FreeCAD …` selbst:

```bash
"/c/Program Files/FreeCAD 26.3/bin/python.exe" tests/test_geometry.py
"/c/Program Files/FreeCAD 26.3/bin/python.exe" tests/test_document.py
bash tests/run_gui_tests.sh
```

## Entstehung

Der gesamte Code, die Tests, die Symbole und die Dokumentation in diesem
Repository wurden mit Claude erzeugt (Claude Fable 5.2), in einer Sitzung
mit Claude Code im Dezember 2026. Der Betreiber
dieses Repositorys hat beschrieben, was das Addon können soll, Fotos zum
Ausprobieren geliefert und die Funktionen in FreeCAD benutzt. Geprüft wurde
über automatische Tests und über das Ausprobieren in FreeCAD, nicht durch
eine menschliche Durchsicht des Codes.

Wer Code aus diesem Repository in andere Projekte übernimmt, sollte deren
Regeln zu KI-erzeugten Beiträgen beachten. FreeCAD selbst verlangt für
Beiträge zum Hauptprojekt die Angabe von KI-Unterstützung und nimmt klar
KI-erzeugten Code nicht an.

Gridfinity ist ein offenes System von Zack Freedman. Dieses Addon ist ein
unabhängiges Projekt und steht in keiner Verbindung zu ihm oder zum
FreeCAD-Projekt.

## Lizenz

[LGPL-2.1-or-later](LICENSE), wie FreeCAD selbst.
