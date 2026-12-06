# Gridfinity Studio – Handbuch

Gridfinity Studio ist ein Arbeitsbereich für [FreeCAD](https://www.freecad.org),
mit dem du Teile für das Ordnungssystem [Gridfinity](https://gridfinity.xyz)
erzeugst: Bins, Lochbins, Halter, Deckel, Baseplates und Bins mit
Vertiefungen, die genau zu deinen Werkzeugen passen. Alle Teile bleiben
einstellbar: Du änderst einen Wert, und das Teil baut sich neu.

Die Bilder in diesem Handbuch zeigen FreeCAD im Original-Aussehen. Auf GitHub
erscheinen sie passend zu deinem hellen oder dunklen Modus; unter jedem Bild
stehen Links zu beiden Fassungen. Die englische Fassung dieses Handbuchs
steht in [Manual.md](Manual.md).

**Sprache.** Das Addon zeigt deutsche Texte, wenn FreeCAD auf Deutsch steht,
und sonst englische. Eigenschaftsnamen und die Werte von
Auswahl-Eigenschaften (etwa `LabelTab = Full width`) sind in jeder Sprache
englisch, damit Dateien und der KI-Zugang überall gleich funktionieren.

## Inhalt

1. [Grundlagen](#1-grundlagen)
2. [Bins](#2-bins)
3. [Vertiefung nach Foto](#3-vertiefung-nach-foto)
4. [Baseplates](#4-baseplates)
5. [Sonstige Funktionen](#5-sonstige-funktionen)
6. [KI-Zugang (MCP)](#6-ki-zugang-mcp)
7. [Grenzen und bekannte Eigenheiten](#7-grenzen-und-bekannte-eigenheiten)

---

## 1 Grundlagen

### Das Raster

Gridfinity arbeitet mit einem Raster von 42 mm und Höheneinheiten von 7 mm.
Ein Bin mit 2 × 1 Feldern und 3 Einheiten ist außen 83,5 × 41,5 mm groß
(je Seite 0,25 mm Luft zum Raster) und 21 mm hoch, mit Stapelrand 25,4 mm.

### Die drei Werkzeugleisten

Im Arbeitsbereich **Gridfinity Studio** gibt es drei Leisten; dieselben
Befehle stehen im Menü **Gridfinity Studio** in drei Untermenüs.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/toolbar_bins.png"><img src="images/de/light/toolbar_bins.png" alt="Leiste „Gridfinity Bins“" width="420"></picture>

*Leiste „Gridfinity Bins“* ([hell](images/de/light/toolbar_bins.png) · [dunkel](images/de/dark/toolbar_bins.png))

Von links: Bin, Kleinteile-Bin, Lochbin, Halter, Ausschnitt-Bin, Vertiefung
nach Foto, Deckel, Trennwände, Duplizieren.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/toolbar_baseplate.png"><img src="images/de/light/toolbar_baseplate.png" alt="Leiste „Gridfinity Baseplate“" width="200"></picture>

*Leiste „Gridfinity Baseplate“* ([hell](images/de/light/toolbar_baseplate.png) · [dunkel](images/de/dark/toolbar_baseplate.png))

Von links: Baseplate, Baseplate für Schublade, Freie Felder füllen,
Baseplate zerlegen.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/toolbar_other.png"><img src="images/de/light/toolbar_other.png" alt="Leiste „Gridfinity Sonstiges“" width="700"></picture>

*Leiste „Gridfinity Sonstiges“* ([hell](images/de/light/toolbar_other.png) · [dunkel](images/de/dark/toolbar_other.png))

Von links: In Part Design bearbeiten, Bins anordnen, Druckliste, Teile
exportieren, KI-Zugang (MCP).

### Das Einstellfeld

Nach dem Erzeugen eines Teils öffnet sich sofort ein Feld für die wichtigsten
Maße. Jede Änderung baut das Teil neu.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/quick_panel.png"><img src="images/de/light/quick_panel.png" alt="Einstellfeld eines Bins" width="420"></picture>

*Einstellfeld eines Bins* ([hell](images/de/light/quick_panel.png) · [dunkel](images/de/dark/quick_panel.png))

| Feld | Bedeutung |
|---|---|
| Felder breit / tief | Größe in Rasterfeldern zu je 42 mm |
| Außenmaß | das daraus folgende Maß in Millimetern |
| Höhe in Einheiten | Höhe in 7-mm-Einheiten, ohne Stapelrand |
| Gesamthöhe | Höhe in Millimetern von Unterkante bis Oberkante, mit Stapelrand. Beide Höhenfelder sind gekoppelt. |
| Stapelrand | Rand an oder aus |
| Fächer nebeneinander / hintereinander | Aufteilung des Innenraums |

**OK** übernimmt. **Abbrechen** entfernt ein eben erzeugtes Teil wieder; bei
einem vorhandenen Teil stellt es die alten Werte her. Ein Doppelklick auf ein
Teil im Baum öffnet das Feld erneut.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/window_quick_panel.png"><img src="images/de/light/window_quick_panel.png" alt="FreeCAD mit offenem Einstellfeld" width="760"></picture>

*FreeCAD mit offenem Einstellfeld* ([hell](images/de/light/window_quick_panel.png) · [dunkel](images/de/dark/window_quick_panel.png))

Alle weiteren Optionen stehen im **Daten-Reiter** des Teils. Die Tabellen in
diesem Handbuch nennen jede Eigenschaft mit ihrem Namen dort.

### Neue Teile nehmen freie Felder

Ein neuer Bin landet nie auf einem anderen:

- Gibt es eine Baseplate, kommt er auf ihr erstes freies Feld, reihenweise
  von vorn links. Ist eine Baseplate ausgewählt, wird diese bevorzugt.
- Ist keine da oder alles voll, kommt er auf freie Rasterfelder daneben.
- Wird ein eben erzeugter Bin im Einstellfeld größer und stößt an, rückt er
  auf den nächsten freien Platz.
- Eine neue Baseplate landet rechts neben allem Vorhandenen.

Vorhandene Teile werden dabei nie verschoben.

---

## 2 Bins

### Bin

Der allgemeine Behälter mit allen Optionen.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/bin.png"><img src="images/de/light/bin.png" alt="Bin mit 2 × 1 Feldern und 3 Einheiten Höhe" width="640"></picture>

*Bin mit 2 × 1 Feldern und 3 Einheiten Höhe* ([hell](images/de/light/bin.png) · [dunkel](images/de/dark/bin.png))

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/bin_compartments.png"><img src="images/de/light/bin_compartments.png" alt="Bin mit 3 × 2 Fächern, Schöpfschräge, Etikettenlaschen und graviertem Etikettentext" width="640"></picture>

*Bin mit 3 × 2 Fächern, Schöpfschräge, Etikettenlaschen und graviertem Etikettentext* ([hell](images/de/light/bin_compartments.png) · [dunkel](images/de/dark/bin_compartments.png))

**Größe**

| Eigenschaft | Bedeutung | Standard |
|---|---|---|
| `Filled` | Massiv füllen statt aushöhlen | nein |
| `GridSize` | Rastermaß, Standard 42 mm (21 mm für halbes Raster) | 42 mm |
| `HalfX` | Ein halbes Feld mehr in der Breite, etwa 2,5 statt 2 | nein |
| `HalfY` | Ein halbes Feld mehr in der Tiefe | nein |
| `HeightUnits` | Höhe in 7-mm-Einheiten, ohne Stapelrand | 3 |
| `LipStyle` | Normal: voller Rand mit Stützschräge. Slim: nur in Wandstärke, mehr Öffnung, etwas weniger Halt beim Stapeln. Sliding lid: Rand mit Führung für einen Schiebedeckel, nicht stapelbar<br>Auswahl: `Normal`, `Slim`, `Sliding lid` | Normal |
| `SkipCells` | Felder, die der Bin auslässt, für L-, T- oder U-Formen. Schreibweise Spalte,Reihe ab 1 von vorn links, etwa "3,2; 3,3" oder als Bereich "2-3,2" | leer |
| `StackingLip` | Stapelrand oben | ja |
| `UnitsX` | Breite in Rastereinheiten | 2 |
| `UnitsY` | Tiefe in Rastereinheiten | 1 |

**Fächer und Extras**

| Eigenschaft | Bedeutung | Standard |
|---|---|---|
| `CompartmentsX` | Fächer nebeneinander | 1 |
| `CompartmentsY` | Fächer hintereinander | 1 |
| `CustomSplitX` | Eigene Lage der Trennwände nebeneinander in Prozent der Innenbreite, etwa 25 und 60. Leer = gleichmäßig | leer |
| `CustomSplitY` | Eigene Lage der Trennwände hintereinander in Prozent der Innentiefe. Leer = gleichmäßig | leer |
| `CutoutDepth` | Tiefe des Griffausschnitts | 12 mm |
| `CutoutWalls` | In welchen Wänden der Griffausschnitt sitzt<br>Auswahl: `Front`, `Back`, `Left`, `Right`, `Front and back`, `Left and right`, `All` | Front |
| `CutoutWidth` | Breite des Griffausschnitts | 20 mm |
| `DividerSlots` | Steckschlitze statt fester Trennwände nebeneinander. Die losen Trennwände erzeugt der Befehl Trennwände | nein |
| `DividerThickness` | Stärke der Trennwände | 1.2 mm |
| `FrontCutout` | Griffausschnitt in der Wand, siehe CutoutWalls | nein |
| `LabelDepth` | Tiefe der Lasche | 12 mm |
| `LabelSocket` | Aufnahme für Klick-Etiketten (Cullenect, 36 x 11 x 1,2 mm) in jeder Lasche, die breit genug ist. Die Lasche wird dafür mindestens 14,7 mm tief; LabelText entfällt | nein |
| `LabelTab` | Etikettenlasche an der Rückwand jedes Fachs<br>Auswahl: `None`, `Full width`, `Left`, `Center`, `Right` | None |
| `LabelText` | Gravur auf der Lasche. Mehrere Fächer mit ; trennen, etwa M3;M4;M5. Schrift siehe TextFont | leer |
| `LabelTextSize` | Schrifthöhe auf der Lasche; wird bei Bedarf verkleinert | 6 mm |
| `LabelWidth` | Breite der Lasche (nicht bei Full width) | 20 mm |
| `ScoopRadius` | Radius der Schöpfschräge an der Vorderwand, 0 = aus | 0 mm |

**Magnete und Schrauben**

| Eigenschaft | Bedeutung | Standard |
|---|---|---|
| `HolesCornersOnly` | Löcher nur an den vier Außenecken | nein |
| `MagnetDepth` | Tiefe Magnetloch | 2.4 mm |
| `MagnetDiameter` | Durchmesser Magnetloch | 6.5 mm |
| `MagnetStyle` | Plain: glattes Loch zum Einkleben. Crush ribs: Quetschrippen, der Magnet wird eingepresst. Chamfered: Fase an der Öffnung. Side insert: der Magnet wird seitlich in den Fuß geschoben und kann nicht herausfallen<br>Auswahl: `Plain`, `Crush ribs`, `Chamfered`, `Side insert` | Plain |
| `Magnets` | Magnetlöcher im Boden | nein |
| `PrintableHoles` | Brückenstufen zwischen Magnet- und Schraubenloch, damit der Übergang ohne Stützen druckbar ist | nein |
| `ScrewDepth` | Tiefe Schraubenloch | 6 mm |
| `ScrewDiameter` | Durchmesser Schraubenloch | 3 mm |
| `Screws` | Schraubenlöcher im Boden | nein |

**Wände**

| Eigenschaft | Bedeutung | Standard |
|---|---|---|
| `EfficientFloor` | Sparboden: der Innenraum reicht bis in die Füße. Spart Material und Druckzeit, der Boden ist dann nicht mehr eben | nein |
| `FloorThickness` | Bodenstärke über dem Fußprofil | 2.25 mm |
| `PatternGap` | Steg zwischen den Waben | 2 mm |
| `PatternSize` | Wabengröße über die Flächen | 8 mm |
| `PatternStyle` | Form der Löcher im Wandmuster<br>Auswahl: `Honeycomb`, `Grid`, `Slots` | Honeycomb |
| `WallPattern` | Wabenmuster in den Wänden (spart Material) | nein |
| `WallThickness` | Stärke der Außenwand | 1.2 mm |

**Text**

| Eigenschaft | Bedeutung | Standard |
|---|---|---|
| `Text` | Gravur in der Vorderwand, leer = keine | leer |
| `TextFont` | Schriftdatei (.ttf oder .otf) | Arial.ttf |
| `TextSize` | Schrifthöhe | 8 mm |

#### Halbe Felder und L-Formen

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/bin_shapes.png"><img src="images/de/light/bin_shapes.png" alt="Von links: L-förmiger Bin mit einem 2 × 2-Bin in der Ecke, U-förmiger Bin, Bin mit 2,5 × 1,5 Feldern" width="640"></picture>

*Von links: L-förmiger Bin mit einem 2 × 2-Bin in der Ecke, U-förmiger Bin, Bin mit 2,5 × 1,5 Feldern* ([hell](images/de/light/bin_shapes.png) · [dunkel](images/de/dark/bin_shapes.png))

`HalfX` und `HalfY` machen den Bin ein halbes Feld breiter oder tiefer, etwa
2,5 × 1,5. Das halbe Feld sitzt immer rechts bzw. hinten und bekommt einen
halb so großen Fuß, der Bin steht also auch auf einer normalen Baseplate.
Magnet- und Schraubenlöcher gibt es nur in ganzen Feldern.

`SkipCells` lässt Felder aus und ergibt so L-, T-, U- oder Ringformen.
Schreibweise: Spalte,Reihe ab 1 von vorn links, mehrere mit Semikolon
getrennt, Bereiche mit Bindestrich: `3,2; 3,3` oder `2-3,2-3`. Die übrigen
Felder müssen zusammenhängen. Beides steht auch im Einstellfeld.

- Fächer, Schöpfschräge, Etikettenlaschen, Griffausschnitte, Text und
  Wandmuster beziehen sich auf das umschließende Rechteck; was in einem
  ausgelassenen Feld läge, entfällt.
- Neue Bins und **Freie Felder füllen** nutzen die ausgelassenen Felder.
- Für einen Deckel den Bin auswählen und **Deckel** klicken: Er übernimmt
  die Form. Ein Griffloch gibt es nur bei rechteckigen Deckeln.

#### Stapelrand

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/bin_lip.png"><img src="images/de/light/bin_lip.png" alt="Von links: Stapelrand Normal, Slim, ohne" width="640"></picture>

*Von links: Stapelrand Normal, Slim, ohne* ([hell](images/de/light/bin_lip.png) · [dunkel](images/de/dark/bin_lip.png))

`Normal` ist der volle Rand mit Stützschräge darunter. `Slim` lässt nur die
Wandstärke stehen; das gibt mehr Öffnung, aber etwas weniger Halt beim
Stapeln. `Sliding lid` ergibt einen Rand mit Führung links, rechts und hinten
für einen Deckel, der von vorn eingeschoben wird (siehe **Deckel**); so ein
Bin ist nicht stapelbar und muss rechteckig sein.

#### Eigene Fachteilung

Mit `CustomSplitX` und `CustomSplitY` legst du die Trennwände selbst, in
Prozent der Innenbreite bzw. -tiefe. Die Werte 20 und 70 ergeben drei Fächer
mit 20 %, 50 % und 30 % der Breite.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/bin_custom_split.png"><img src="images/de/light/bin_custom_split.png" alt="Eigene Teilung: Trennwände bei 20 % und 70 % der Breite, 35 % der Tiefe" width="520"></picture>

*Eigene Teilung: Trennwände bei 20 % und 70 % der Breite, 35 % der Tiefe* ([hell](images/de/light/bin_custom_split.png) · [dunkel](images/de/dark/bin_custom_split.png))

#### Wandmuster

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/bin_patterns.png"><img src="images/de/light/bin_patterns.png" alt="Wandmuster: Honeycomb (Waben), Grid (Gitter), Slots (Schlitze)" width="640"></picture>

*Wandmuster: Honeycomb (Waben), Grid (Gitter), Slots (Schlitze)* ([hell](images/de/light/bin_patterns.png) · [dunkel](images/de/dark/bin_patterns.png))

Das Muster spart Material. Es entfällt an der Vorderwand, wenn dort eine
Schöpfschräge, ein Griffausschnitt oder ein Text sitzt, und an der Rückwand,
wenn es Etikettenlaschen gibt.

#### Griffausschnitt und Text

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/bin_cutout.png"><img src="images/de/light/bin_cutout.png" alt="Griffausschnitt in der Vorderwand" width="640"></picture>

*Griffausschnitt in der Vorderwand* ([hell](images/de/light/bin_cutout.png) · [dunkel](images/de/dark/bin_cutout.png))

`FrontCutout` schaltet den Griffausschnitt ein, `CutoutWalls` wählt die
Wände: vorn, hinten, links, rechts, ein Paar oder alle vier.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/bin_cutout_all.png"><img src="images/de/light/bin_cutout_all.png" alt="Griffausschnitte in allen vier Wänden" width="520"></picture>

*Griffausschnitte in allen vier Wänden* ([hell](images/de/light/bin_cutout_all.png) · [dunkel](images/de/dark/bin_cutout_all.png))

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/bin_text.png"><img src="images/de/light/bin_text.png" alt="Gravur in der Vorderwand" width="520"></picture>

*Gravur in der Vorderwand* ([hell](images/de/light/bin_text.png) · [dunkel](images/de/dark/bin_text.png))

`Text` graviert einen Schriftzug in die Vorderwand, `LabelText` auf die
Etikettenlaschen. Bei `LabelText` trennst du die Fächer mit Semikolon:
`M3;M4;M5`. Zu langer Text wird passend verkleinert. Die Schrift wählst du
mit `TextFont` (eine .ttf- oder .otf-Datei).

#### Klick-Etiketten

`LabelSocket` schneidet in jede Etikettenlasche, die mindestens 38 mm breit
ist, eine Aufnahme für Klick-Etiketten des Cullenect-Systems
(36 × 11 × 1,2 mm). Die Aufnahme misst 36,3 × 11,3 mm und ist 1,2 mm tief,
mit einer dünnen Halterippe an jeder langen Seite. Die Lasche wird dafür
mindestens 14,7 mm tief und 2,2 mm stark, `LabelText` entfällt.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/bin_label_socket.png"><img src="images/de/light/bin_label_socket.png" alt="Etikettenlaschen mit Aufnahmen für Klick-Etiketten" width="520"></picture>

*Etikettenlaschen mit Aufnahmen für Klick-Etiketten* ([hell](images/de/light/bin_label_socket.png) · [dunkel](images/de/dark/bin_label_socket.png))

#### Magnete und Schrauben

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/bin_magnets.png"><img src="images/de/light/bin_magnets.png" alt="Unterseite mit Magnet- und Schraubenlöchern" width="640"></picture>

*Unterseite mit Magnet- und Schraubenlöchern* ([hell](images/de/light/bin_magnets.png) · [dunkel](images/de/dark/bin_magnets.png))

`Magnets` und `Screws` lassen sich auch im Einstellfeld ankreuzen.
`MagnetStyle` wählt die Form der Magnetlöcher:

| Wert | Bedeutung |
|---|---|
| Plain | glattes Loch, der Magnet wird eingeklebt |
| Crush ribs | acht kleine Rippen verengen das Loch um 0,6 mm; der Magnet wird eingepresst und hält ohne Kleber |
| Chamfered | eine Fase von 0,8 mm an der Öffnung erleichtert das Einsetzen |
| Side insert | der Magnet wird seitlich in den Fuß geschoben und sitzt hinter einer 0,4 mm starken Haut, kann also nicht herausgezogen werden; durch ein kleines Loch darunter drückst du ihn wieder heraus |

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/bin_magnet_styles.png"><img src="images/de/light/bin_magnet_styles.png" alt="Magnetlöcher von links: Plain, Crush ribs, Chamfered, Side insert" width="640"></picture>

*Magnetlöcher von links: Plain, Crush ribs, Chamfered, Side insert* ([hell](images/de/light/bin_magnet_styles.png) · [dunkel](images/de/dark/bin_magnet_styles.png))

`MagnetDiameter` und `MagnetDepth` sind für Magnete 6 × 2 mm gedacht; bei
`Side insert` wird der Schacht 0,64 mm schmaler und 0,5 mm niedriger als
diese Werte. Mit `PrintableHoles` und eingeschalteten Magneten und Schrauben
kommen zwei dünne Brückenstufen zwischen Magnet- und Schraubenloch dazu,
damit der Übergang ohne Stützen druckbar ist.

#### Sparboden

Mit `EfficientFloor` reicht der Innenraum bis in die Füße. Das spart
Material und Druckzeit; der Boden ist dann nicht mehr eben und eignet sich
eher für größere Dinge als für Kleinteile. Um Magnet- und Schraubenlöcher
bleibt ein massiver Sockel stehen.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/bin_efficient.png"><img src="images/de/light/bin_efficient.png" alt="Bin mit Sparboden" width="520"></picture>

*Bin mit Sparboden* ([hell](images/de/light/bin_efficient.png) · [dunkel](images/de/dark/bin_efficient.png))

### Kleinteile-Bin

Ein Bin mit drei Fächern, Schöpfschräge und Etikettenlasche als fertige
Vorlage. Er hat dieselben Eigenschaften wie der Bin.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/parts_bin.png"><img src="images/de/light/parts_bin.png" alt="Kleinteile-Bin" width="640"></picture>

*Kleinteile-Bin* ([hell](images/de/light/parts_bin.png) · [dunkel](images/de/dark/parts_bin.png))

### Lochbin

Ein massiver Bin mit einem Raster aus Löchern, etwa für Bits, Stifte oder
Bohrer.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/hole_bin.png"><img src="images/de/light/hole_bin.png" alt="Lochbins: Round, Hexagon, Square und Rectangle (Schlitze)" width="640"></picture>

*Lochbins: Round, Hexagon, Square und Rectangle (Schlitze)* ([hell](images/de/light/hole_bin.png) · [dunkel](images/de/dark/hole_bin.png))

**Größe**

| Eigenschaft | Bedeutung | Standard |
|---|---|---|
| `GridSize` | Rastermaß, Standard 42 mm (21 mm für halbes Raster) | 42 mm |
| `HalfX` | Ein halbes Feld mehr in der Breite, etwa 2,5 statt 2 | nein |
| `HalfY` | Ein halbes Feld mehr in der Tiefe | nein |
| `HeightUnits` | Höhe in 7-mm-Einheiten, ohne Stapelrand | 3 |
| `LipStyle` | Normal: voller Rand mit Stützschräge. Slim: nur in Wandstärke, mehr Öffnung, etwas weniger Halt beim Stapeln. Sliding lid: Rand mit Führung für einen Schiebedeckel, nicht stapelbar<br>Auswahl: `Normal`, `Slim`, `Sliding lid` | Normal |
| `StackingLip` | Stapelrand oben | ja |
| `UnitsX` | Breite in Rastereinheiten | 2 |
| `UnitsY` | Tiefe in Rastereinheiten | 1 |

**Löcher**

| Eigenschaft | Bedeutung | Standard |
|---|---|---|
| `HoleDepth` | Tiefe der Löcher von oben | 12 mm |
| `HoleShape` | Form der Löcher<br>Auswahl: `Round`, `Square`, `Hexagon`, `Rectangle` | Round |
| `HoleSize` | Durchmesser bzw. Maß über die Flächen; bei Rectangle die Breite | 10 mm |
| `HoleSizeY` | Tiefe des Lochs, nur bei Rectangle | 5 mm |
| `HoleSpacing` | Steg zwischen den Löchern | 2 mm |
| `HolesX` | Anzahl nebeneinander, 0 = so viele wie passen | 0 |
| `HolesY` | Anzahl hintereinander, 0 = so viele wie passen | 0 |

**Magnete und Schrauben**

| Eigenschaft | Bedeutung | Standard |
|---|---|---|
| `HolesCornersOnly` | Löcher nur an den vier Außenecken | nein |
| `MagnetDepth` | Tiefe Magnetloch | 2.4 mm |
| `MagnetDiameter` | Durchmesser Magnetloch | 6.5 mm |
| `MagnetStyle` | Plain: glattes Loch zum Einkleben. Crush ribs: Quetschrippen, der Magnet wird eingepresst. Chamfered: Fase an der Öffnung. Side insert: der Magnet wird seitlich in den Fuß geschoben und kann nicht herausfallen<br>Auswahl: `Plain`, `Crush ribs`, `Chamfered`, `Side insert` | Plain |
| `Magnets` | Magnetlöcher im Boden | nein |
| `PrintableHoles` | Brückenstufen zwischen Magnet- und Schraubenloch, damit der Übergang ohne Stützen druckbar ist | nein |
| `ScrewDepth` | Tiefe Schraubenloch | 6 mm |
| `ScrewDiameter` | Durchmesser Schraubenloch | 3 mm |
| `Screws` | Schraubenlöcher im Boden | nein |

**Wände**

| Eigenschaft | Bedeutung | Standard |
|---|---|---|
| `FloorThickness` | Bodenstärke über dem Fußprofil | 2.25 mm |
| `WallThickness` | Stärke der Außenwand | 1.2 mm |

### Halter

Der Befehl fragt, wofür der Halter sein soll, und legt einen passenden
Lochbin an. Die Lochmaße sind Nennmaß plus etwa 0,4 bis 0,5 mm Luft; sie sind
nicht an echten Teilen erprobt. Vor einem großen Druck lohnt ein Probestück.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/holders.png"><img src="images/de/light/holders.png" alt="Halter für Batterien AA, Bits, SD-Karten und Stifte" width="640"></picture>

*Halter für Batterien AA, Bits, SD-Karten und Stifte* ([hell](images/de/light/holders.png) · [dunkel](images/de/dark/holders.png))

| Halter | Lochform | Lochmaß | Lochtiefe | Bin-Höhe |
|---|---|---|---|---|
| Batterien AA | `Round` | 14.9 mm | 20 mm | 28 mm |
| Batterien AAA | `Round` | 10.9 mm | 18 mm | 28 mm |
| Akkus 18650 | `Round` | 18.8 mm | 25 mm | 35 mm |
| 9-V-Blöcke | `Rectangle` | 26.9 × 17.9 mm | 20 mm | 28 mm |
| Bits 1/4 Zoll | `Hexagon` | 6.7 mm | 10 mm | 21 mm |
| SD-Karten | `Rectangle` | 24.6 × 2.6 mm | 16 mm | 28 mm |
| microSD-Karten | `Rectangle` | 11.5 × 1.3 mm | 8 mm | 21 mm |
| USB-Sticks | `Rectangle` | 12.6 × 5 mm | 11 mm | 21 mm |
| Stifte | `Round` | 11 mm | 30 mm | 42 mm |

Jeder Halter ist ein gewöhnlicher Lochbin: Lochmaß, Anzahl und Größe lassen
sich nachträglich ändern.

### Ausschnitt-Bin

Ein massiver Bin, aus dem andere Körper ausgeschnitten werden, etwa ein
importiertes STEP- oder STL-Modell eines Werkzeugs.

1. Den Körper im Dokument auswählen.
2. **Ausschnitt-Bin** klicken.

Der Bin wird so groß gewählt, dass der Körper hineinpasst, und um ihn herum
gelegt. Er hängt am Körper: Bewegst du den Körper, rechnet der Bin neu.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/cutout_bin.png"><img src="images/de/light/cutout_bin.png" alt="Ausschnitt-Bin mit halb durchsichtig eingeblendetem Werkzeug" width="640"></picture>

*Ausschnitt-Bin mit halb durchsichtig eingeblendetem Werkzeug* ([hell](images/de/light/cutout_bin.png) · [dunkel](images/de/dark/cutout_bin.png))

**Größe**

| Eigenschaft | Bedeutung | Standard |
|---|---|---|
| `GridSize` | Rastermaß, Standard 42 mm (21 mm für halbes Raster) | 42 mm |
| `HalfX` | Ein halbes Feld mehr in der Breite, etwa 2,5 statt 2 | nein |
| `HalfY` | Ein halbes Feld mehr in der Tiefe | nein |
| `HeightUnits` | Höhe in 7-mm-Einheiten, ohne Stapelrand | 4 |
| `LipStyle` | Normal: voller Rand mit Stützschräge. Slim: nur in Wandstärke, mehr Öffnung, etwas weniger Halt beim Stapeln. Sliding lid: Rand mit Führung für einen Schiebedeckel, nicht stapelbar<br>Auswahl: `Normal`, `Slim`, `Sliding lid` | Normal |
| `StackingLip` | Stapelrand oben | ja |
| `UnitsX` | Breite in Rastereinheiten | 2 |
| `UnitsY` | Tiefe in Rastereinheiten | 1 |

**Ausschnitt**

| Eigenschaft | Bedeutung | Standard |
|---|---|---|
| `Clearance` | Luft rund um das Werkzeug | 0.4 mm |
| `FingerScoops` | Fingermulde quer durch jeden Ausschnitt, damit sich das Teil greifen lässt | nein |
| `FingerWidth` | Breite der Fingermulde | 20 mm |
| `OpenToTop` | Ausschnitt nach oben öffnen, damit das Teil einlegbar ist | ja |
| `Tools` | Körper, deren Form aus dem Bin ausgeschnitten wird. Sie bleiben dort liegen, wo sie im Dokument stehen. | leer |

**Magnete und Schrauben**

| Eigenschaft | Bedeutung | Standard |
|---|---|---|
| `HolesCornersOnly` | Löcher nur an den vier Außenecken | nein |
| `MagnetDepth` | Tiefe Magnetloch | 2.4 mm |
| `MagnetDiameter` | Durchmesser Magnetloch | 6.5 mm |
| `MagnetStyle` | Plain: glattes Loch zum Einkleben. Crush ribs: Quetschrippen, der Magnet wird eingepresst. Chamfered: Fase an der Öffnung. Side insert: der Magnet wird seitlich in den Fuß geschoben und kann nicht herausfallen<br>Auswahl: `Plain`, `Crush ribs`, `Chamfered`, `Side insert` | Plain |
| `Magnets` | Magnetlöcher im Boden | nein |
| `PrintableHoles` | Brückenstufen zwischen Magnet- und Schraubenloch, damit der Übergang ohne Stützen druckbar ist | nein |
| `ScrewDepth` | Tiefe Schraubenloch | 6 mm |
| `ScrewDiameter` | Durchmesser Schraubenloch | 3 mm |
| `Screws` | Schraubenlöcher im Boden | nein |

**Wände**

| Eigenschaft | Bedeutung | Standard |
|---|---|---|
| `FloorThickness` | Bodenstärke über dem Fußprofil | 2.25 mm |
| `WallThickness` | Stärke der Außenwand | 1.2 mm |

Mit `OpenToTop` entsteht eine Einlegetasche: An jeder Höhe gehört alles dazu,
was der Körper dort und darunter belegt, sodass er sich von oben einlegen
lässt. Die Tasche ist in bis zu acht Stufen angenähert.

`FingerScoops` schneidet ein Langloch der Breite `FingerWidth` quer durch
jeden Körper, in der Mitte seiner längeren Seite und bis zum Grund der
Tasche, damit sich das Teil mit zwei Fingern greifen lässt.

### Deckel

Ein flacher Deckel, der in den Stapelrand passt. Ist ein Bin ausgewählt,
übernimmt der Deckel dessen Größe und wird darüber platziert.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/lid.png"><img src="images/de/light/lid.png" alt="Deckel mit Griffloch über einem Bin" width="640"></picture>

*Deckel mit Griffloch über einem Bin* ([hell](images/de/light/lid.png) · [dunkel](images/de/dark/lid.png))

**Größe**

| Eigenschaft | Bedeutung | Standard |
|---|---|---|
| `GridSize` | Rastermaß | 42 mm |
| `GripDiameter` | Durchmesser Griffloch | 20 mm |
| `GripHole` | Griffloch in der Mitte | nein |
| `HalfX` | Ein halbes Feld mehr in der Breite, etwa 2,5 statt 2 | nein |
| `HalfY` | Ein halbes Feld mehr in der Tiefe | nein |
| `Play` | Spiel zum Stapelrand je Seite | 0.25 mm |
| `SkipCells` | Ausgelassene Felder wie beim Bin, für Deckel auf L-, T- oder U-förmigen Bins | leer |
| `Sliding` | Schiebedeckel für einen Bin mit LipStyle Sliding lid. Er wird von vorn in die Führung geschoben | nein |
| `UnitsX` | Breite in Rastereinheiten | 2 |
| `UnitsY` | Tiefe in Rastereinheiten | 1 |

Für einen Bin mit `LipStyle` = `Sliding lid` erzeugt der Befehl einen
Schiebedeckel (`Sliding`): eine 2 mm starke Platte, die in der Führung des
Rands läuft und vorn eine Griffleiste hat. Die Führung ist 2,2 mm hoch, der
Deckel je Seite 0,2 mm schmaler (`Play`).

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/lid_sliding.png"><img src="images/de/light/lid_sliding.png" alt="Bin mit Schiebedeckel, halb herausgezogen" width="640"></picture>

*Bin mit Schiebedeckel, halb herausgezogen* ([hell](images/de/light/lid_sliding.png) · [dunkel](images/de/dark/lid_sliding.png))

### Trennwände

Macht aus den festen Trennwänden eines Bins Steckschlitze und legt die losen
Trennwände dazu an.

1. Einen Bin mit mehreren Fächern nebeneinander auswählen.
2. **Trennwände** klicken.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/dividers.png"><img src="images/de/light/dividers.png" alt="Bin mit Steckschlitzen; eine Trennwand ist herausgezogen" width="640"></picture>

*Bin mit Steckschlitzen; eine Trennwand ist herausgezogen* ([hell](images/de/light/dividers.png) · [dunkel](images/de/dark/dividers.png))

Die Trennwände folgen Lage und Höhe des Bins und sparen Schöpfschräge und
Etikettenlasche aus. Sie sind so kurz, dass sie durch die Öffnung des
Stapelrands passen.

**Trennwand**

| Eigenschaft | Bedeutung | Standard |
|---|---|---|
| `Bin` | Bin, zu dem die Trennwand gehört | – |
| `Play` | Luft zu Vorder- und Rückwand | 0.15 mm |
| `Slot` | Nummer des Steckplatzes, ab 0 | 0 |

### Duplizieren

Legt die ausgewählten Bins mit allen Einstellungen noch einmal an, jeweils
auf dem nächsten freien Feld. Ein Ausschnitt-Bin mit Werkzeug lässt sich
nicht duplizieren, weil er zu seinem Werkzeug gehört.

---

## 3 Vertiefung nach Foto

Aus einem Foto entsteht ein Bin mit Vertiefungen, die zu deinen Teilen passen.

### Das Foto

- Teile auf eine ebene Fläche legen, ein Lineal oder einen Meterstab daneben.
- Senkrecht von oben fotografieren, sonst verzerrt die Perspektive.
- Lineal und Oberkante der Teile sollten etwa auf gleicher Höhe liegen.

### Schritt 1: Maßstab einstellen

Über dem Foto liegt ein blaues Lineal mit zwei Griffen. Ziehe die Griffe auf
zwei Striche des Lineals im Foto und trage ein, wie viele Millimeter
dazwischen liegen. Die eingeblendeten Striche müssen dann auf denen im Foto
liegen. Je weiter die Griffe auseinander sind, desto genauer wird es.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/photo_scale.jpg"><img src="images/de/light/photo_scale.jpg" alt="Foto-Fenster mit eingestelltem Maßstab" width="760"></picture>

*Foto-Fenster mit eingestelltem Maßstab* ([hell](images/de/light/photo_scale.jpg) · [dunkel](images/de/dark/photo_scale.jpg))

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/photo_ruler_close.jpg"><img src="images/de/light/photo_ruler_close.jpg" alt="Hineingezoomt: die blauen Striche decken sich mit dem Lineal" width="760"></picture>

*Hineingezoomt: die blauen Striche decken sich mit dem Lineal* ([hell](images/de/light/photo_ruler_close.jpg) · [dunkel](images/de/dark/photo_ruler_close.jpg))

Mit dem Mausrad zoomst du, mit gedrückter rechter Maustaste verschiebst du
das Bild.

### Schritt 2: Kontur nachfahren

Klicke rund um das Teil Punkt für Punkt. Der Startpunkt ist grün; ein Klick
in seiner Nähe schließt die Kontur. Punkte lassen sich nachträglich
verschieben.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/photo_outline.jpg"><img src="images/de/light/photo_outline.jpg" alt="Eine geschlossene Kontur" width="760"></picture>

*Eine geschlossene Kontur* ([hell](images/de/light/photo_outline.jpg) · [dunkel](images/de/dark/photo_outline.jpg))

| Bedienelement | Wirkung |
|---|---|
| Kontur schließen | schließt die Form, wenn sie mindestens drei Punkte hat |
| Punkt zurück | entfernt den letzten Punkt bzw. öffnet eine geschlossene Kontur wieder |
| Kontur neu beginnen | löscht die Punkte des ausgewählten Objekts |
| Automatisch schließen am Startpunkt | Klick nahe am grünen Startpunkt schließt, statt einen Punkt zu setzen |
| Rundungen weich nachziehen | zieht Kurven durch die Punkte. Scharfe Ecken bleiben Ecken, lange Kanten bleiben gerade, und eine kurze Kante zwischen zwei langen wird zum Bogen. |
| Weiteres Objekt | beginnt die Kontur für ein weiteres Teil im selben Foto |
| Objekt löschen | entfernt das ausgewählte Objekt |

Für eng beieinander liegende Punkte hineinzoomen: In der Gesamtansicht trifft
ein Klick sonst leicht den Nachbarpunkt.

### Mehrere Teile in einem Foto

Die Liste zeigt alle Objekte mit Größe und Tiefe. Ein Klick auf eine Zeile
oder auf einen Punkt im Bild wählt das Objekt aus; das ausgewählte ist gelb,
die anderen orange. Die Tiefe gilt je Objekt.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/photo_several.jpg"><img src="images/de/light/photo_several.jpg" alt="Vier Objekte in einem Foto" width="760"></picture>

*Vier Objekte in einem Foto* ([hell](images/de/light/photo_several.jpg) · [dunkel](images/de/dark/photo_several.jpg))

### Schritt 3: Vertiefung

| Feld | Bedeutung |
|---|---|
| Tiefe | wie tief das ausgewählte Objekt im Bin liegt |
| Luft ringsum | Zugabe um jedes Teil |
| Fingermulden, Breite | schneidet quer durch jede Vertiefung ein Langloch, in der Mitte des Teils und so tief wie die Vertiefung, damit sich das Teil greifen lässt |
| Ein gemeinsames Bin | alle Objekte kommen in ein Bin |
| Objekte zusammenrücken, Abstand | ohne Häkchen liegen die Objekte wie im Foto; mit Häkchen werden sie dicht zusammengerückt, der Abstand ist der Steg zwischen zwei Vertiefungen |
| Je Objekt ein eigenes Bin | jedes Objekt bekommt ein passend großes Bin |
| Danach Seitenfoto für die Unterseite | nur bei einem einzelnen Objekt, siehe unten |

### Das Ergebnis

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/photo_result.png"><img src="images/de/light/photo_result.png" alt="Draufsicht: vier Vertiefungen in einem Bin" width="560"></picture>

*Draufsicht: vier Vertiefungen in einem Bin* ([hell](images/de/light/photo_result.png) · [dunkel](images/de/dark/photo_result.png))

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/photo_result_iso.png"><img src="images/de/light/photo_result_iso.png" alt="Dasselbe Bin schräg von oben" width="640"></picture>

*Dasselbe Bin schräg von oben* ([hell](images/de/light/photo_result_iso.png) · [dunkel](images/de/dark/photo_result_iso.png))

Das Bin ist ein Part-Design-Body. Im Baum stehen darunter je Objekt:

- **Umriss Objekt n**: eine Skizze mit dem Umriss samt Luftzugabe, als
  geschlossener Linienzug mit verknüpften Ecken.
- **Vertiefung Objekt n**: eine Tasche; ihre Länge ist die Tiefe.
- **Fingermulde Objekt n** und **Mulde Objekt n**, wenn Fingermulden
  eingeschaltet sind: eine Skizze mit einem Langloch und die Tasche dazu.
  Das Langloch ragt auf beiden Seiten 9 mm über das Teil hinaus, aber nie in
  den Rand des Bins.

Beides änderst du mit den gewohnten FreeCAD-Werkzeugen. Die Skizzen stehen
fest im Raum: Stellst du den Bin später höher oder verschiebst ihn, wandern
sie nicht mit.

### Seitenfoto für die Unterseite

Ein Foto von oben zeigt nur den Umriss. Mit einem zweiten Foto von der Seite
folgt die Vertiefung auch der Form in der Höhe, etwa einer gewölbten
Unterseite.

1. Im ersten Fenster **Danach Seitenfoto für die Unterseite** ankreuzen.
2. Das Seitenfoto wählen und das Profil einmal rundherum nachfahren.
3. Angeben, ob das Foto die lange oder die kurze Seite des Teils zeigt.

Ein Lineal braucht das Seitenfoto nicht: Die Länge des Teils ist aus dem
ersten Foto bekannt.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/photo_side.jpg"><img src="images/de/light/photo_side.jpg" alt="Fenster für das Seitenprofil (als Platzhalter dient hier das Foto von oben)" width="760"></picture>

*Fenster für das Seitenprofil (als Platzhalter dient hier das Foto von oben)* ([hell](images/de/light/photo_side.jpg) · [dunkel](images/de/dark/photo_side.jpg))

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/photo_side_result.png"><img src="images/de/light/photo_side_result.png" alt="Aus Umriss und Seitenprofil entsteht ein Körper (hier angehoben gezeigt), der aus dem Bin ausgeschnitten wird" width="640"></picture>

*Aus Umriss und Seitenprofil entsteht ein Körper (hier angehoben gezeigt), der aus dem Bin ausgeschnitten wird* ([hell](images/de/light/photo_side_result.png) · [dunkel](images/de/dark/photo_side_result.png))

In diesem Fall entsteht ein Ausschnitt-Bin mit einem Konturkörper, weil eine
Tasche keine Form in der Höhe abbilden kann. Der Konturkörper bleibt
einstellbar:

**Umriss**

| Eigenschaft | Bedeutung | Standard |
|---|---|---|
| `Height` | Höhe des Körpers, wenn es kein Seitenprofil gibt | 10 mm |
| `Outline` | Punkte des Umrisses von oben, in mm | leer |
| `Smooth` | Umriss weich nachziehen; scharfe Ecken bleiben Ecken | nein |

**Seitenprofil**

| Eigenschaft | Bedeutung | Standard |
|---|---|---|
| `MirrorProfile` | Links und rechts des Profils tauschen, falls das Teil verkehrt herum liegt | nein |
| `Profile` | Punkte des Profils von der Seite; leer = gerades Prisma | leer |
| `ProfileAlong` | Welche Seite des Teils das Seitenfoto zeigt<br>Auswahl: `Long side`, `Short side` | Long side |
| `SmoothProfile` | Profil weich nachziehen; scharfe Ecken bleiben Ecken | nein |

---

## 4 Baseplates

### Baseplate

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/baseplate.png"><img src="images/de/light/baseplate.png" alt="Baseplates: Open (offen), Magnets (Magnete), Solid base (massiver Boden)" width="640"></picture>

*Baseplates: Open (offen), Magnets (Magnete), Solid base (massiver Boden)* ([hell](images/de/light/baseplate.png) · [dunkel](images/de/dark/baseplate.png))

**Größe**

| Eigenschaft | Bedeutung | Standard |
|---|---|---|
| `GridSize` | Rastermaß | 42 mm |
| `RimHeight` | Höhe eines umlaufenden Rands über der Platte, 0 = keiner | 0 mm |
| `RimThickness` | Stärke des umlaufenden Rands | 2 mm |
| `UnitsX` | Breite in Rastereinheiten | 4 |
| `UnitsY` | Tiefe in Rastereinheiten | 4 |

**Schublade**

| Eigenschaft | Bedeutung | Standard |
|---|---|---|
| `AlignX` | Wohin das Raster in der Breite rückt<br>Auswahl: `Center`, `Left`, `Right` | Center |
| `AlignY` | Wohin das Raster in der Tiefe rückt<br>Auswahl: `Center`, `Front`, `Back` | Center |
| `DrawerClearance` | Luft zur Schubladenwand je Seite | 0.5 mm |
| `DrawerDepth` | Innentiefe der Schublade. Größer 0: Rasterzahl wird berechnet | 0 mm |
| `DrawerWidth` | Innenbreite der Schublade. Größer 0: Rasterzahl wird berechnet | 0 mm |
| `FillPadding` | Restplatz mit massivem Rand auffüllen | ja |
| `PartialCells` | Den Restplatz mit angeschnittenen Rasterzellen statt mit massivem Rand füllen (braucht FillPadding) | nein |

**Boden**

| Eigenschaft | Bedeutung | Standard |
|---|---|---|
| `BaseThickness` | Stärke der Bodenplatte unter dem Raster | 4 mm |
| `MagnetDepth` | Tiefe Magnetloch | 2.4 mm |
| `MagnetDiameter` | Durchmesser Magnetloch | 6.5 mm |
| `MagnetStyle` | Plain: glattes Loch zum Einkleben. Crush ribs: Quetschrippen, der Magnet wird eingepresst. Chamfered: Fase an der Öffnung<br>Auswahl: `Plain`, `Crush ribs`, `Chamfered` | Plain |
| `ScrewDiameter` | Durchmesser Schraubenloch | 3.2 mm |
| `ScrewTogether` | Waagerechte 3,35-mm-Löcher in den Außenkanten, um mehrere Platten mit M3-Schrauben zu verbinden. Der Boden wird dafür mindestens 6,75 mm stark | nein |
| `Style` | Ausführung des Bodens<br>Auswahl: `Open`, `Magnets`, `Screws`, `Magnets and screws`, `Solid base`, `Weighted` | Open |

**Druckbett**

| Eigenschaft | Bedeutung | Standard |
|---|---|---|
| `BedX` | Nutzbare Druckbettbreite für das Zerlegen | 256 mm |
| `BedY` | Nutzbare Druckbetttiefe für das Zerlegen | 256 mm |
| `SplitConnector` | Verbindung der Stücke beim Zerlegen. Dovetail: angeformte Schwalbenschwänze. Butterfly: Taschen in beiden Stücken und lose Doppelschwalbenschwänze zum Eindrücken von unten. None: glatte Kanten. Mit ScrewTogether gibt es stattdessen Schraubenlöcher<br>Auswahl: `Dovetail`, `Butterfly`, `None` | Dovetail |

Ein umlaufender Rand entsteht mit `RimHeight`:

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/baseplate_rim.png"><img src="images/de/light/baseplate_rim.png" alt="Baseplate mit umlaufendem Rand" width="640"></picture>

*Baseplate mit umlaufendem Rand* ([hell](images/de/light/baseplate_rim.png) · [dunkel](images/de/dark/baseplate_rim.png))

Die Ausführung `Weighted` ergibt einen mindestens 6,4 mm starken Boden mit
einer Tasche von 21,4 × 21,4 × 4 mm unter jeder Zelle, für Gewichte, die die
Platte an ihrem Platz halten. `ScrewTogether` setzt waagerechte
3,35-mm-Löcher in die Mitte jeder Zelle an den Außenkanten, sodass sich
nebeneinanderliegende Platten mit M3-Schrauben verbinden lassen; der Boden
wird dafür mindestens 6,75 mm stark. `MagnetStyle` wirkt wie bei den Bins
(ohne den seitlichen Einschub).

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/baseplate_weighted.png"><img src="images/de/light/baseplate_weighted.png" alt="Unterseite einer Baseplate für Gewichte mit Löchern zum Verschrauben" width="640"></picture>

*Unterseite einer Baseplate für Gewichte mit Löchern zum Verschrauben* ([hell](images/de/light/baseplate_weighted.png) · [dunkel](images/de/dark/baseplate_weighted.png))

### Baseplate für Schublade

Fragt Innenbreite und Innentiefe der Schublade ab, berechnet die Rasterzahl
und füllt den Restplatz mit einem massiven Rand. Mit `AlignX` und `AlignY`
rückst du das Raster an eine Seite.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/baseplate_drawer.png"><img src="images/de/light/baseplate_drawer.png" alt="Baseplate für eine Schublade von 300 × 200 mm" width="560"></picture>

*Baseplate für eine Schublade von 300 × 200 mm* ([hell](images/de/light/baseplate_drawer.png) · [dunkel](images/de/dark/baseplate_drawer.png))

Mit `PartialCells` wird der Restplatz mit angeschnittenen Rasterzellen statt
mit massivem Rand gefüllt. Das spart Material; ganze Bins passen weiterhin
nur auf die ganzen Felder.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/baseplate_partial.png"><img src="images/de/light/baseplate_partial.png" alt="Dieselbe Schublade mit angeschnittenen Zellen im Rand" width="560"></picture>

*Dieselbe Schublade mit angeschnittenen Zellen im Rand* ([hell](images/de/light/baseplate_partial.png) · [dunkel](images/de/dark/baseplate_partial.png))

### Freie Felder füllen

Füllt alle freien Felder der ausgewählten Baseplate mit Bins. Du gibst die
größte Kantenlänge und die Höhe vor; es entstehen möglichst große Rechtecke.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/fill_cells.png"><img src="images/de/light/fill_cells.png" alt="Baseplate, auf der die Lücken mit Bins gefüllt wurden" width="640"></picture>

*Baseplate, auf der die Lücken mit Bins gefüllt wurden* ([hell](images/de/light/fill_cells.png) · [dunkel](images/de/dark/fill_cells.png))

### Baseplate zerlegen

Teilt die ausgewählte Baseplate an Rasterlinien in Stücke, die aufs Druckbett
passen (`BedX` und `BedY`). Die Stücke heißen A1, A2, B1 und so weiter und
liegen in einer eigenen Gruppe; das Original wird ausgeblendet.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/baseplate_split.png"><img src="images/de/light/baseplate_split.png" alt="Baseplate mit Boden, in vier Stücke zerlegt (auseinandergerückt gezeigt): große Schwalbenschwanz-Verbinder im Boden" width="620"></picture>

*Baseplate mit Boden, in vier Stücke zerlegt (auseinandergerückt gezeigt): große Schwalbenschwanz-Verbinder im Boden* ([hell](images/de/light/baseplate_split.png) · [dunkel](images/de/dark/baseplate_split.png))

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/baseplate_split_open.png"><img src="images/de/light/baseplate_split_open.png" alt="Offene Baseplate: kleine Verbinder in den Stegen an den Rasterkreuzungen" width="620"></picture>

*Offene Baseplate: kleine Verbinder in den Stegen an den Rasterkreuzungen* ([hell](images/de/light/baseplate_split_open.png) · [dunkel](images/de/dark/baseplate_split_open.png))

Die kleinen Verbinder offener Platten haben nur 1,8 mm Halsbreite; in einem
Probedruck auf einem Bambu Lab H2D haben sie gehalten. Stücke, die nur ein Feld breit sind,
bekommen an dieser Kante keinen Verbinder.

`SplitConnector` wählt die Verbindung der Stücke:

| Wert | Bedeutung |
|---|---|
| Dovetail | angeformte Schwalbenschwänze wie oben gezeigt |
| Butterfly | Taschen in beiden Stücken und lose Doppelschwalbenschwänze, die von unten eingedrückt werden. Der Verbinder kommt einmal als eigenes Teil dazu; sein Name nennt die Stückzahl zum Drucken |
| None | glatte Kanten |

Mit `ScrewTogether` bekommen die Schnittkanten statt der Verbinder
waagerechte Schraubenlöcher, eines in der Mitte jedes Felds.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/baseplate_split_butterfly.png"><img src="images/de/light/baseplate_split_butterfly.png" alt="Unterseite zweier Stücke mit Taschen für Doppelschwalbenschwänze; davor liegt der lose Verbinder" width="620"></picture>

*Unterseite zweier Stücke mit Taschen für Doppelschwalbenschwänze; davor liegt der lose Verbinder* ([hell](images/de/light/baseplate_split_butterfly.png) · [dunkel](images/de/dark/baseplate_split_butterfly.png))

---

## 5 Sonstige Funktionen

### In Part Design bearbeiten

Part Design arbeitet nur an Bodys. Der Befehl legt um das ausgewählte
Gridfinity-Teil einen Body, aktiviert ihn und wechselt zu Part Design. Dort
bringst du eigene Skizzen, Taschen und Aufsätze an.

<picture><source media="(prefers-color-scheme: dark)" srcset="images/de/dark/part_design.png"><img src="images/de/light/part_design.png" alt="Bin mit zwei eigenen Taschen aus Part Design" width="640"></picture>

*Bin mit zwei eigenen Taschen aus Part Design* ([hell](images/de/light/part_design.png) · [dunkel](images/de/dark/part_design.png))

- Der Body hängt am Teil: Änderst du später Felder oder Höhe, rechnen deine
  eigenen Formen neu.
- Das ursprüngliche Teil wird ausgeblendet, bleibt aber einstellbar.
- Über **Zurück zu Gridfinity Studio** in der Part-Design-Leiste „Helper
  Features“ kommst du zurück.
- Erst platzieren, dann bearbeiten: Wird das Teil nachträglich verschoben,
  wandern deine Skizzen nicht mit.

### Bins anordnen

Stellt die ausgewählten Bins (oder alle) lückenlos ins Raster. Ist eine
Baseplate mit ausgewählt oder genau eine vorhanden, landen sie darauf.
Ausschnitt-Bins mit Werkzeug bleiben stehen.

### Druckliste

Legt eine Tabelle „Druckliste“ an: je Teil Name, Typ, Raster, Maße, Volumen
und das Gewicht bei massivem Druck in PLA. In Part Design bearbeitete Teile
werden mit ihren eigenen Taschen gemessen.

### Teile exportieren

Speichert jedes Teil als eigene Datei im Format STL, 3MF oder STEP. Ohne
Auswahl werden alle Gridfinity-Teile exportiert; bei zerlegten Baseplates die
Stücke statt des Originals, bei bearbeiteten Teilen der Body.

---

## 6 KI-Zugang (MCP)

Über das [Model Context Protocol](https://modelcontextprotocol.io) kann ein
KI-Programm wie Claude Code Gridfinity Studio bedienen: Teile anlegen und vor
allem im Foto-Fenster mithelfen, also Maßstab und Konturen vorschlagen, das
Ergebnis ansehen und korrigieren.

### Einrichten

1. In FreeCAD in der Leiste „Gridfinity Sonstiges“ auf **KI-Zugang (MCP)**
   klicken. FreeCAD fragt erst nach und nennt, was ein verbundenes
   KI-Programm tun kann und welche Daten an es gehen. Nach deinem Ja ist der
   Zugang an, bis du ihn ausschaltest oder FreeCAD beendest.
2. Den Server einmalig im KI-Programm eintragen. Für Claude Code:

```bash
claude mcp add gridfinity-studio -- python3 /PFAD/ZU/GridfinityStudio/mcp/server.py
```

Für andere Programme lautet der Eintrag sinngemäß:

```json
{"mcpServers": {"gridfinity-studio": {
  "command": "python3",
  "args": ["/PATH/TO/GridfinityStudio/mcp/server.py"]}}}
```

Der Server braucht nur die Python-Standardbibliothek.

### Sicherheit

- Der Zugang ist aus, bis du ihn einschaltest, und nach jedem Start von
  FreeCAD wieder aus.
- Er lauscht nur auf dem eigenen Rechner (127.0.0.1).
- Er verlangt ein Kennwort, das bei jedem Einschalten neu ausgewürfelt und in
  einer nur für dich lesbaren Datei abgelegt wird.
- Er führt keinen fremden Code aus. Möglich sind nur die Befehle der Tabelle
  unten.
- Zwei dieser Befehle arbeiten mit einem Pfad, den die KI nennt: ein Foto
  öffnen und Teile in einen Ordner exportieren. Dein KI-Programm fragt dich,
  bevor es ein Werkzeug aufruft; stelle es nicht so ein, dass es diese
  Werkzeuge von selbst erlaubt.
- Auf alles außerhalb des Protokolls (keine gültige Anfrage, falsches
  Kennwort, unbekannter Befehl) folgt eine Fehlermeldung, dann wird die
  Verbindung geschlossen.
- Bilder der 3D-Ansicht landen in einem privaten Ordner in den Benutzerdaten
  von FreeCAD und werden sofort gelöscht, nie im gemeinsamen Temp-Ordner.
- Das Addon selbst schickt nichts ins Internet. Ob das KI-Programm Bilder an
  einen Dienst überträgt, hängt von diesem Programm ab.

### Werkzeuge

| Werkzeug | Wirkung |
|---|---|
| `gridfinity_info` | Stand: Dokument, mögliche Teile, Halter, Foto-Fenster offen? |
| `gridfinity_list` | alle Gridfinity-Teile mit Eigenschaften und Maßen |
| `gridfinity_create` | Teil anlegen: Bin, HoleBin, CutoutBin, Lid, Baseplate; wahlweise ein fertiger Halter |
| `gridfinity_set` | Eigenschaften eines Teils ändern |
| `gridfinity_fill_baseplate` | freie Felder einer Baseplate füllen |
| `gridfinity_arrange` | Bins lückenlos anordnen |
| `gridfinity_print_list` | Druckliste als Daten |
| `gridfinity_export` | Teile als STL, 3MF oder STEP speichern |
| `gridfinity_view` | Bild der 3D-Ansicht |
| `photo_open` | Foto-Fenster mit einem Bild öffnen |
| `photo_state` | Maßstab, Objekte, Optionen |
| `photo_crop` | vergrößerter Ausschnitt des Fotos mit Koordinatenraster, zum genauen Ablesen |
| `photo_set_scale` | Lineal-Griffe und Abstand setzen |
| `photo_add_object` | Kontur und Tiefe eines Teils hinzufügen |
| `photo_edit_object` | Kontur oder Tiefe ersetzen |
| `photo_remove_object` | Objekt entfernen |
| `photo_options` | Luft, Glätten, gemeinsames Bin oder Einzel-Bins, Abstand |
| `photo_screenshot` | Bild des Foto-Fensters mit Lineal und Konturen, zur Kontrolle |
| `photo_build` | Bin erzeugen |
| `photo_close` | Fenster schließen, ohne zu bauen |

Koordinaten im Foto sind Bildpunkte, Ursprung oben links. Du siehst das
Foto-Fenster die ganze Zeit und kannst jederzeit von Hand eingreifen.

Die Tiefe eines Teils erkennt eine KI aus einem Foto von oben nicht; sie muss
danach fragen oder du gibst sie vor.

---

## 7 Grenzen und bekannte Eigenheiten

- **Erprobung:** Die Geometrie ist durch automatische Tests geprüft (gültige
  Körper, Maße, Passung von Bin, Baseplate und Deckel im Rechner). Ein
  Testsatz wurde auf einem Bambu Lab H2D gedruckt, passt und funktioniert:
  Bin, Deckel und offene Baseplate mit ihren kleinen Verbindern; Magnetlöcher mit Quetschrippen, seitlichem Einschub und stützenfrei druckbare Magnet-Schrauben-Löcher; Schiebedeckel; Aufnahme für Klick-Etiketten; L-förmiger Bin mit Sparboden; Bin mit halbem Feld; Baseplate mit Boden und losen Doppelschwalbenschwänzen. Die Lochmaße der Halter, Vertiefungen nach Foto, Wandmuster sowie die
  Baseplate für Gewichte und die verschraubbare Baseplate sind nicht
  gedruckt.
- **Keine Hinterschnitte:** Vertiefungen müssen nach oben offen sein.
- **Gestufte Rundungen:** Einlegetaschen für beliebige Körper und für
  Seitenprofile entstehen in bis zu acht Stufen und werden nach oben je Stufe
  0,08 mm weiter.
- **Feste Lage von Skizzen:** Skizzen aus dem Foto und eigene Skizzen aus Part
  Design wandern nicht mit, wenn der Bin verschoben wird.
- **Fotos:** Die Genauigkeit hängt davon ab, wie senkrecht fotografiert und
  wie sorgfältig geklickt wurde. In einem Testbild wich der Maßstab zwischen
  zwei Linealen um knapp 1 % ab.
- **macOS, Einstellungen beim Beenden:** Manche FreeCAD-Versionen schreiben
  unter macOS beim Beenden ihre Einstellungen nicht und stürzen zuletzt ab;
  Fenster- und Leistenanordnung gehen dann verloren. Das Addon sichert die
  Einstellungen deshalb beim Beenden selbst und beendet den Prozess danach
  sofort. Abschalten: in den FreeCAD-Parametern unter
  `BaseApp/Preferences/Mod/GridfinityStudio` den Wert `SaveSettingsOnExit`
  auf `false` setzen.
- **Zurück-Knopf in Part Design:** Das Addon fügt der Part-Design-Leiste
  „Helper Features“ einen Knopf hinzu.
- **Ältere Dateien:** Dateien aus Versionen bis 0.11 haben deutsche
  Auswahlwerte. Sie werden beim Öffnen in die englischen umgesetzt.

---

*Dieses Addon wurde mit Claude programmiert.
Näheres steht in der [README](../README.de.md).*
