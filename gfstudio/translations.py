"""Englische Fassung der Oberflächentexte.

Schlüssel ist der deutsche Text aus dem Code. Prüfen, ob etwas fehlt:
  python3 docs/werkzeuge/texte_sammeln.py
"""

EN = {
    'Gridfinity Studio: KI-Zugang ausgeschaltet\n':
        'Gridfinity Studio: AI access switched off\n',
    'Vertiefung nach Foto':
        'Pocket from photo',
    'Gridfinity Studio: KI-Zugang eingeschaltet (nur dieser Rechner, Port %d)\n':
        'Gridfinity Studio: AI access switched on (this computer only, port %d)\n',
    'Es ist kein Foto-Fenster offen. Zuerst photo_open aufrufen.':
        'No photo window is open. Call photo_open first.',
    'KI: %s anlegen':
        'AI: create %s',
    'KI: %s ändern':
        'AI: change %s',
    'Es ist keine 3D-Ansicht offen':
        'No 3D view is open',
    'Eine Kontur braucht mindestens drei Punkte':
        'An outline needs at least three points',
    'Das aktuelle Objekt ist noch offen. Erst schließen oder mit photo_remove_object entfernen.':
        'The current object is still open. Close it first or remove it with photo_remove_object.',
    'Der Ausschnitt ist leer':
        'The region is empty',
    'Es gibt noch kein fertig geschlossenes Objekt':
        'There is no closed object yet',
    'Ein Objekt ist noch offen':
        'One object is still open',
    'Der KI-Zugang lässt sich nicht öffnen: %s':
        'The AI access could not be opened: %s',
    'Kein Gridfinity-Teil mit dem Namen %s':
        'No Gridfinity part named %s',
    'Art muss eine von %s sein':
        'Kind must be one of %s',
    'Halter gibt es nur als HoleBin':
        'Holders only exist as HoleBin',
    'Die Bilddatei gibt es nicht: %s':
        'The image file does not exist: %s',
    'Objekt %s gibt es nicht':
        'There is no object %s',
    'layout muss one oder each sein':
        'layout must be one or each',
    '%s hat keine Eigenschaft %s':
        '%s has no property %s',
    'Unbekannter Halter: %s':
        'Unknown holder: %s',
    'Bin mit Fächern, Stapelrand, Magnetlöchern, Schöpfschräge, Etikett und Wabenmuster':
        'Bin with compartments, stacking lip, magnet holes, scoop, label and wall pattern',
    'Kleinteile-Bin':
        'Parts bin',
    'Bin mit drei Fächern, Schöpfschräge und Etikettenlasche':
        'Bin with three compartments, scoop and label tab',
    'Lochbin':
        'Hole bin',
    'Massiver Bin mit Lochraster, etwa für Bits, Stifte oder Bohrer':
        'Solid bin with a grid of holes, for bits, pens or drill bits',
    'Halter':
        'Holder',
    'Fertiger Halter für Batterien, Akkus, Bits, SD-Karten, USB-Sticks oder Stifte':
        'Ready-made holder for batteries, cells, bits, SD cards, USB sticks or pens',
    'Duplizieren':
        'Duplicate',
    'Legt die ausgewählten Bins mit denselben Einstellungen noch einmal an, jeweils auf dem nächsten freien Feld':
        'Creates the selected bins again with the same settings, each on the next free cell',
    'Freie Felder füllen':
        'Fill free cells',
    'Füllt alle freien Felder der ausgewählten Baseplate mit Bins. Du gibst die größte Kantenlänge und die Höhe vor.':
        'Fills all free cells of the selected baseplate with bins. You set the largest edge length and the height.',
    'Foto eines Teils neben einem Lineal laden, Maßstab am Lineal einstellen, Kontur nachfahren. Mehrere Teile in einem Foto gehen auch: in ein gemeinsames Bin oder jedes in ein eigenes. Mit einem zweiten Foto von der Seite folgt die Vertiefung auch der Unterseite.':
        'Load a photo of a part next to a ruler, set the scale on the ruler, trace the outline. Several parts in one photo work too: in one shared bin or each in its own. With a second photo from the side the pocket also follows the underside.',
    'Deckel':
        'Lid',
    'Flacher Deckel, der in den Stapelrand eines Bins passt':
        'Flat lid that fits into the stacking lip of a bin',
    'Ausschnitt-Bin':
        'Cutout bin',
    'Massiver Bin, aus dem die ausgewählten Körper ausgeschnitten werden. Vorher die Körper auswählen, etwa ein importiertes STEP oder STL eines Werkzeugs.':
        'Solid bin from which the selected bodies are cut out. Select the bodies first, for example an imported STEP or STL of a tool.',
    'Trennwände':
        'Dividers',
    'Macht aus den festen Trennwänden des ausgewählten Bins Steckschlitze und legt die losen Trennwände dazu an':
        'Turns the fixed dividers of the selected bin into slots and creates the loose dividers for them',
    'Baseplate, offen oder mit Boden für Magnete und Schrauben':
        'Baseplate, open or with a base for magnets and screws',
    'Baseplate für Schublade':
        'Baseplate for drawer',
    'Fragt das Innenmaß der Schublade ab, berechnet die Rasterzahl und füllt den Restplatz mit einem Rand':
        'Asks for the inner size of the drawer, works out the number of cells and fills the remaining space with a border',
    'Baseplate zerlegen':
        'Split baseplate',
    'Teilt die ausgewählte Baseplate an Rasterlinien in Stücke, die aufs Druckbett passen (BedX/BedY). Die Stücke bekommen Schwalbenschwanz-Verbinder: große im Boden, bei offenen Platten kleine an den Rasterkreuzungen.':
        'Splits the selected baseplate along grid lines into pieces that fit the print bed (BedX/BedY). The pieces get dovetail connectors: large ones in the base, small ones at the grid crossings on open plates.',
    'Bins anordnen':
        'Arrange bins',
    'Stellt die ausgewählten Bins (oder alle) lückenlos ins Raster. Ist eine Baseplate mit ausgewählt oder genau eine vorhanden, landen sie darauf.':
        'Places the selected bins (or all of them) on the grid without gaps. If a baseplate is selected too, or there is exactly one, they go onto it.',
    'Druckliste':
        'Print list',
    'Tabelle aller Gridfinity-Teile mit Raster, Maßen und Volumen':
        'Table of all Gridfinity parts with grid size, dimensions and volume',
    'Teile exportieren':
        'Export parts',
    'Speichert jedes Teil als eigene Datei (STL, 3MF oder STEP). Ohne Auswahl werden alle Gridfinity-Teile exportiert.':
        'Saves each part as its own file (STL, 3MF or STEP). Without a selection all Gridfinity parts are exported.',
    'KI-Zugang (MCP)':
        'AI access (MCP)',
    'Schaltet den Zugang für KI-Programme ein oder aus. Eine KI kann dann über den MCP-Server Bins anlegen und im Foto-Fenster mithelfen. Der Zugang gilt nur auf diesem Rechner, ist mit einem Kennwort gesichert und nach jedem Start von FreeCAD aus.':
        'Switches the access for AI programs on or off. An AI can then create bins through the MCP server and help in the photo window. The access works on this computer only, is protected by a password and is off after every start of FreeCAD.',
    'Halter für:':
        'Holder for:',
    'Höhe der Bins in Einheiten (x 7 mm):':
        'Height of the bins in units (x 7 mm):',
    'Innenbreite der Schublade (mm):':
        'Inner width of the drawer (mm):',
    'Innentiefe der Schublade (mm):':
        'Inner depth of the drawer (mm):',
    'Zielordner wählen':
        'Choose target folder',
    'Bitte zuerst einen oder mehrere Bins auswählen.':
        'Please select one or more bins first.',
    'Bitte genau eine Baseplate auswählen.':
        'Please select exactly one baseplate.',
    'Auf dieser Baseplate ist kein Feld mehr frei.':
        'No cell is free on this baseplate.',
    '%d Felder sind frei.\nGrößte Kantenlänge eines Bins in Feldern:':
        '%d cells are free.\nLargest edge length of a bin in cells:',
    '1 Bin angelegt.':
        '1 bin created.',
    'Seitenfoto wählen':
        'Choose side photo',
    'Es war kein Körper ausgewählt. Der Bin ist angelegt; trage die Körper in der Eigenschaft „Tools“ ein.':
        'No body was selected. The bin has been created; enter the bodies in the property “Tools”.',
    'Bitte zuerst einen Bin auswählen.':
        'Please select a bin first.',
    'Alle Trennwände dieses Bins gibt es schon.':
        'All dividers of this bin already exist.',
    'Es passen %d x %d Rastereinheiten.\nRand links/rechts: %.1f / %.1f mm\nRand vorn/hinten: %.1f / %.1f mm':
        '%d x %d grid units fit.\nBorder left/right: %.1f / %.1f mm\nBorder front/back: %.1f / %.1f mm',
    'Bitte zuerst eine Baseplate auswählen.':
        'Please select a baseplate first.',
    'Im Dokument sind keine Bins.':
        'There are no bins in the document.',
    'Im Dokument sind keine Gridfinity-Teile.':
        'There are no Gridfinity parts in the document.',
    'Es gibt nichts zu exportieren.':
        'There is nothing to export.',
    'Format für %d Teile:':
        'Format for %d parts:',
    '%d Dateien gespeichert in\n%s':
        '%d files saved in\n%s',
    'Der KI-Zugang ist jetzt an, bis du ihn ausschaltest oder FreeCAD beendest.\n\nSo bindest du ihn einmalig in Claude Code ein:\n\nclaude mcp add gridfinity-studio -- python3 "%s"\n\nDie KI kann nur die Befehle von Gridfinity Studio nutzen, keinen eigenen Code ausführen.':
        'The AI access is now on until you switch it off or quit FreeCAD.\n\nTo connect it to Claude Code once:\n\nclaude mcp add gridfinity-studio -- python3 "%s"\n\nThe AI can only use the commands of Gridfinity Studio and cannot run code of its own.',
    '%d Bins angelegt.':
        '%d bins created.',
    'Die Baseplate passt schon in einem Stück aufs Druckbett (%.0f x %.0f mm).':
        'The baseplate already fits the print bed in one piece (%.0f x %.0f mm).',
    '%d Stücke angelegt, benannt von A1 an.':
        '%d pieces created, named from A1 on.',
    '%d Bins hatten keinen Platz mehr auf der Baseplate: %s':
        '%d bins found no room on the baseplate: %s',
    'KI-Zugang einschalten?\n\nEin verbundenes KI-Programm kann dann mit deinen Rechten Gridfinity-Teile im Dokument anlegen und ändern, Bilddateien öffnen, deren Pfad es selbst nennt, und Teile in einen Ordner exportieren, den es selbst nennt. Eigenen Code kann es nicht ausführen.\n\nAn das KI-Programm und damit an dessen KI-Dienst gehen dabei: Namen, Eigenschaften und Maße der Teile, Dateipfade, Bilder der 3D-Ansicht und des Foto-Fensters samt dem geöffneten Foto sowie Fehlermeldungen.\n\nDer Zugang gilt nur auf diesem Rechner und bleibt an, bis du ihn ausschaltest oder FreeCAD beendest.':
        'Switch on the AI access?\n\nA connected AI program can then, with your permissions, create and change Gridfinity parts in the document, open image files whose path it names itself, and export parts to a folder it names itself. It cannot run code of its own.\n\nThe following goes to the AI program and thus to its AI service: names, properties and dimensions of the parts, file paths, pictures of the 3D view and of the photo window including the opened photo, and error messages.\n\nThe access works on this computer only and stays on until you switch it off or quit FreeCAD.',
    'KI: Platte füllen':
        'AI: fill plate',
    'KI: Bins anordnen':
        'AI: arrange bins',
    'Der KI-Zugang ist jetzt aus.':
        'The AI access is now off.',
    'Sonstiges':
        'Other',
    'Die Kontur braucht mindestens drei Punkte':
        'The outline needs at least three points',
    'Die Kontur überkreuzt sich oder ist zu klein. Bitte die Punkte der Reihe nach rundherum setzen.':
        'The outline crosses itself or is too small. Please set the points in order around the part.',
    'Das Seitenprofil braucht mindestens drei Punkte mit Breite und Höhe':
        'The side profile needs at least three points with width and height',
    'Umriss und Seitenprofil ergeben keinen Körper':
        'Outline and side profile do not give a body',
    'Trennwand':
        'Divider',
    'Kontur':
        'Outline',
    '1 Größe':
        '1 Size',
    '2 Fächer und Extras':
        '2 Compartments and extras',
    '3 Magnete und Schrauben':
        '3 Magnets and screws',
    '4 Wände':
        '4 Walls',
    '5 Text':
        '5 Text',
    '1 Trennwand':
        '1 Divider',
    '2 Löcher':
        '2 Holes',
    '2 Ausschnitt':
        '2 Cutout',
    '1 Umriss':
        '1 Outline',
    '2 Seitenprofil':
        '2 Side profile',
    '2 Schublade':
        '2 Drawer',
    '3 Boden':
        '3 Base',
    '4 Druckbett':
        '4 Print bed',
    'Breite in Rastereinheiten':
        'Width in grid units',
    'Tiefe in Rastereinheiten':
        'Depth in grid units',
    'Höhe in 7-mm-Einheiten, ohne Stapelrand':
        'Height in 7 mm units, without stacking lip',
    'Rastermaß, Standard 42 mm (21 mm für halbes Raster)':
        'Grid size, standard 42 mm (21 mm for half grid)',
    'Stapelrand oben':
        'Stacking lip on top',
    'Normal: voller Rand mit Stützschräge. Slim: nur in Wandstärke, mehr Öffnung, etwas weniger Halt beim Stapeln':
        'Normal: full lip with a support chamfer. Slim: only as thick as the wall, wider opening, slightly less hold when stacking',
    'Massiv füllen statt aushöhlen':
        'Fill solid instead of hollowing out',
    'Stärke der Außenwand':
        'Thickness of the outer wall',
    'Bodenstärke über dem Fußprofil':
        'Floor thickness above the foot profile',
    'Magnetlöcher im Boden':
        'Magnet holes in the base',
    'Durchmesser Magnetloch':
        'Magnet hole diameter',
    'Tiefe Magnetloch':
        'Magnet hole depth',
    'Schraubenlöcher im Boden':
        'Screw holes in the base',
    'Durchmesser Schraubenloch':
        'Screw hole diameter',
    'Tiefe Schraubenloch':
        'Screw hole depth',
    'Löcher nur an den vier Außenecken':
        'Holes only at the four outer corners',
    'Objekttyp (intern)':
        'Object type (internal)',
    'Fächer nebeneinander':
        'Compartments side by side',
    'Fächer hintereinander':
        'Compartments front to back',
    'Stärke der Trennwände':
        'Thickness of the dividers',
    'Radius der Schöpfschräge an der Vorderwand, 0 = aus':
        'Radius of the scoop at the front wall, 0 = off',
    'Etikettenlasche an der Rückwand jedes Fachs':
        'Label tab at the back wall of each compartment',
    'Breite der Lasche (nicht bei Full width)':
        'Width of the tab (not for Full width)',
    'Tiefe der Lasche':
        'Depth of the tab',
    'Gravur auf der Lasche. Mehrere Fächer mit ; trennen, etwa M3;M4;M5. Schrift siehe TextFont':
        'Engraving on the tab. Separate several compartments with ; for example M3;M4;M5. For the font see TextFont',
    'Schrifthöhe auf der Lasche; wird bei Bedarf verkleinert':
        'Font height on the tab; reduced if necessary',
    'Breite des Griffausschnitts':
        'Width of the finger cutout',
    'Tiefe des Griffausschnitts':
        'Depth of the finger cutout',
    'Wabenmuster in den Wänden (spart Material)':
        'Pattern of holes in the walls (saves material)',
    'Wabengröße über die Flächen':
        'Size of a pattern hole across flats',
    'Steg zwischen den Waben':
        'Web between the pattern holes',
    'Form der Löcher im Wandmuster':
        'Shape of the holes in the wall pattern',
    'Eigene Lage der Trennwände nebeneinander in Prozent der Innenbreite, etwa 25 und 60. Leer = gleichmäßig':
        'Custom positions of the side-by-side dividers in percent of the inner width, for example 25 and 60. Empty = even',
    'Eigene Lage der Trennwände hintereinander in Prozent der Innentiefe. Leer = gleichmäßig':
        'Custom positions of the front-to-back dividers in percent of the inner depth. Empty = even',
    'Steckschlitze statt fester Trennwände nebeneinander. Die losen Trennwände erzeugt der Befehl Trennwände':
        'Slots instead of fixed side-by-side dividers. The command Dividers creates the loose dividers',
    'Gravur in der Vorderwand, leer = keine':
        'Engraving in the front wall, empty = none',
    'Schrifthöhe':
        'Font height',
    'Schriftdatei (.ttf oder .otf)':
        'Font file (.ttf or .otf)',
    'Bin, zu dem die Trennwand gehört':
        'Bin the divider belongs to',
    'Nummer des Steckplatzes, ab 0':
        'Number of the slot, starting at 0',
    'Luft zu Vorder- und Rückwand':
        'Clearance to the front and back wall',
    'Form der Löcher':
        'Shape of the holes',
    'Durchmesser bzw. Maß über die Flächen; bei Rectangle die Breite':
        'Diameter or size across flats; for Rectangle the width',
    'Tiefe des Lochs, nur bei Rectangle':
        'Depth of the hole in y, only for Rectangle',
    'Tiefe der Löcher von oben':
        'Depth of the holes from the top',
    'Steg zwischen den Löchern':
        'Web between the holes',
    'Anzahl nebeneinander, 0 = so viele wie passen':
        'Number side by side, 0 = as many as fit',
    'Anzahl hintereinander, 0 = so viele wie passen':
        'Number front to back, 0 = as many as fit',
    'Körper, deren Form aus dem Bin ausgeschnitten wird. Sie bleiben dort liegen, wo sie im Dokument stehen.':
        'Bodies whose shape is cut out of the bin. They stay where they are in the document.',
    'Luft rund um das Werkzeug':
        'Clearance around the tool',
    'Ausschnitt nach oben öffnen, damit das Teil einlegbar ist':
        'Open the cutout to the top so the part can be laid in',
    'Punkte des Umrisses von oben, in mm':
        'Points of the outline seen from above, in mm',
    'Umriss weich nachziehen; scharfe Ecken bleiben Ecken':
        'Draw the outline softly; sharp corners stay corners',
    'Höhe des Körpers, wenn es kein Seitenprofil gibt':
        'Height of the body if there is no side profile',
    'Punkte des Profils von der Seite; leer = gerades Prisma':
        'Points of the profile seen from the side; empty = straight prism',
    'Welche Seite des Teils das Seitenfoto zeigt':
        'Which side of the part the side photo shows',
    'Links und rechts des Profils tauschen, falls das Teil verkehrt herum liegt':
        'Swap left and right of the profile if the part lies the other way round',
    'Profil weich nachziehen; scharfe Ecken bleiben Ecken':
        'Draw the profile softly; sharp corners stay corners',
    'Rastermaß':
        'Grid size',
    'Spiel zum Stapelrand je Seite':
        'Play to the stacking lip per side',
    'Griffloch in der Mitte':
        'Grip hole in the middle',
    'Durchmesser Griffloch':
        'Grip hole diameter',
    'Innenbreite der Schublade. Größer 0: Rasterzahl wird berechnet':
        'Inner width of the drawer. Above 0 the number of cells is worked out',
    'Innentiefe der Schublade. Größer 0: Rasterzahl wird berechnet':
        'Inner depth of the drawer. Above 0 the number of cells is worked out',
    'Luft zur Schubladenwand je Seite':
        'Clearance to the drawer wall per side',
    'Wohin das Raster in der Breite rückt':
        'Where the grid moves to across the width',
    'Wohin das Raster in der Tiefe rückt':
        'Where the grid moves to across the depth',
    'Restplatz mit massivem Rand auffüllen':
        'Fill the remaining space with a solid border',
    'Ausführung des Bodens':
        'Type of base',
    'Stärke der Bodenplatte unter dem Raster':
        'Thickness of the base slab under the grid',
    'Höhe eines umlaufenden Rands über der Platte, 0 = keiner':
        'Height of a rim around the plate above its top, 0 = none',
    'Stärke des umlaufenden Rands':
        'Thickness of the rim',
    'Nutzbare Druckbettbreite für das Zerlegen':
        'Usable print bed width for splitting',
    'Nutzbare Druckbetttiefe für das Zerlegen':
        'Usable print bed depth for splitting',
    'Die Trennwand braucht einen Bin':
        'The divider needs a bin',
    'Am Bin ist DividerSlots nicht eingeschaltet':
        'DividerSlots is not switched on at the bin',
    'Gridfinity Studio: %s konnte nicht gebaut werden: %s\n':
        'Gridfinity Studio: %s could not be built: %s\n',
    'Bin ist niedriger als das Fußprofil':
        'The bin is lower than the foot profile',
    'Der Bin hat keine Steckplätze':
        'The bin has no slots',
    'Für die Trennwand bleibt kein Platz':
        'There is no room left for the divider',
    'Druckbett ist kleiner als eine Rasterzelle':
        'The print bed is smaller than one grid cell',
    'Rechteck ohne Fläche: %s x %s':
        'Rectangle without area: %s x %s',
    'Felder breit':
        'Cells wide',
    'Felder tief':
        'Cells deep',
    'Außenmaß':
        'Outer size',
    'Alle weiteren Optionen stehen im Daten-Reiter des Teils.':
        'All further options are in the Data tab of the part.',
    'Gridfinity einstellen':
        'Set up Gridfinity part',
    '%s einstellen':
        'Set up %s',
    'Höhe in Einheiten':
        'Height in units',
    'Gesamthöhe von der Unterkante bis zur Oberkante, mit Stapelrand':
        'Total height from the bottom edge to the top edge, including the stacking lip',
    'Gesamthöhe':
        'Total height',
    'Teil':
        'part',
    'Stapelrand (+%.1f mm)':
        'Stacking lip (+%.1f mm)',
    'Objekt %d: %.0f x %.0f mm, Tiefe %.1f mm':
        'Object %d: %.0f x %.0f mm, depth %.1f mm',
    'Objekt %d: noch offen (%d Punkte)':
        'Object %d: still open (%d points)',
    'Bin nach Foto':
        'Bin from photo',
    'Bin erzeugen':
        'Create bin',
    'Foto zur Kontrolle':
        'Photo for checking',
    'Kontur aus Foto':
        'Outline from photo',
    'Der Body hat keine XY-Ebene':
        'The body has no XY plane',
    'Kontur schließen':
        'Close outline',
    'Punkt zurück':
        'Undo point',
    'Kontur neu beginnen':
        'Restart outline',
    'Automatisch schließen am Startpunkt':
        'Close automatically at the start point',
    'Liegt ein neuer Punkt dicht am grünen Startpunkt, wird die Kontur dort geschlossen statt einen weiteren Punkt zu setzen.':
        'If a new point lies close to the green start point, the outline is closed there instead of adding another point.',
    'Rundungen weich nachziehen':
        'Draw curves softly',
    'Zieht eine weiche Kurve durch die Punkte. Scharfe Ecken bleiben Ecken, und eine Kante zwischen zwei Ecken bleibt gerade.':
        'Draws a soft curve through the points. Sharp corners stay corners, and an edge between two corners stays straight.',
    'Noch keine Kontur\n ':
        'No outline yet\n ',
    'Alle Objekte dieses Fotos. Ein Klick wählt das Objekt aus, dessen Punkte und Tiefe du bearbeitest.':
        'All objects of this photo. A click selects the object whose points and depth you are editing.',
    'Weiteres Objekt':
        'Another object',
    'Beginnt die Kontur für ein weiteres Teil im selben Foto.':
        'Starts the outline for another part in the same photo.',
    'Objekt löschen':
        'Delete object',
    'Wie tief das ausgewählte Objekt im Bin liegen soll. Jedes Objekt hat seine eigene Tiefe.':
        'How deep the selected object should sit in the bin. Each object has its own depth.',
    'Ein gemeinsames Bin':
        'One shared bin',
    'Alle Objekte kommen in ein Bin und liegen dort so zueinander wie im Foto.':
        'All objects go into one bin and lie there as they do in the photo.',
    'Je Objekt ein eigenes Bin':
        'One bin per object',
    'Objekte zusammenrücken':
        'Pull objects together',
    'Ohne Häkchen liegen die Objekte im gemeinsamen Bin so zueinander wie im Foto. Mit Häkchen werden sie dicht zusammengerückt, mit dem eingestellten Abstand dazwischen.':
        'Unchecked, the objects lie in the shared bin as they do in the photo. Checked, they are pulled close together with the set gap between them.',
    'Steg zwischen zwei Vertiefungen':
        'Wall between two pockets',
    'Luft rund um das Teil':
        'Clearance around the part',
    'Danach Seitenfoto für die Unterseite':
        'Then a side photo for the underside',
    'Nach diesem Fenster lädst du ein zweites Foto von der Seite und fährst dort das Profil nach. Die Vertiefung folgt dann auch der Form in der Höhe.':
        'After this window you load a second photo from the side and trace the profile there. The pocket then also follows the shape in height.',
    'die lange Seite des Teils':
        'the long side of the part',
    'die kurze Seite des Teils':
        'the short side of the part',
    'Links und rechts tauschen':
        'Swap left and right',
    'Ankreuzen, wenn das Teil im Seitenfoto andersherum liegt als im Foto von oben. Lässt sich später am Körper „Kontur aus Foto“ mit MirrorProfile noch umstellen.':
        'Check this if the part lies the other way round in the side photo than in the photo from above. Can still be changed later with MirrorProfile on the body “Outline from photo”.',
    'Umriss Objekt %d':
        'Outline object %d',
    'Vertiefung Objekt %d':
        'Pocket object %d',
    'Foto wählen':
        'Choose photo',
    'Bilder':
        'Images',
    'Seitenfoto: Profil nachfahren':
        'Side photo: trace the profile',
    '1  Maßstab einstellen':
        '1  Set the scale',
    'Abstand der Griffe':
        'Distance',
    'Maßstab':
        'Scale',
    '2  Kontur nachfahren':
        '2  Trace the outline',
    'Profil nachfahren':
        'Trace the profile',
    '3  Vertiefung':
        '3  Pocket',
    'Tiefe':
        'Depth',
    'Luft ringsum':
        'Clearance',
    '    Abstand':
        '    Gap',
    'Das Seitenfoto zeigt':
        'The side photo shows',
    'Mausrad: zoomen.  Rechte Maustaste gedrückt: Bild verschieben.':
        'Mouse wheel: zoom.  Right mouse button held: move the image.',
    'Profil übernehmen':
        'Use profile',
    'Abbrechen':
        'Cancel',
    'Ohne Seitenprofil':
        'Without side profile',
    'Weiter zum Seitenfoto':
        'Continue to side photo',
    'Startpunkt: hier schließt die Kontur':
        'Start point: the outline closes here',
    'Das Seitenfoto gibt es nur für ein einzelnes Objekt.':
        'The side photo is only available for a single object.',
    'Das Bild lässt sich nicht lesen: %s':
        'The image cannot be read: %s',
    'Ziehe die beiden blauen Griffe auf zwei Striche des Lineals im Foto und trage ein, wie viele Millimeter dazwischen liegen. Die Striche des eingeblendeten Lineals müssen dann auf denen im Foto liegen.':
        'Drag the two blue handles onto two marks of the ruler in the photo and enter how many millimetres lie between them. The marks of the overlaid ruler must then lie on those in the photo.',
    'Klicke rund um das Teil Punkt für Punkt. Punkte lassen sich nachträglich verschieben. Ein Klick nahe am grünen Startpunkt oder „Kontur schließen“ macht die Form fertig.':
        'Click around the part point by point. Points can be moved afterwards. A click near the green start point or “Close outline” finishes the shape.',
    'Fahre den Umriss des Teils von der Seite nach, Ober- und Unterseite, einmal rundherum. Ein Lineal ist hier nicht nötig: Die Länge des Teils ist aus dem ersten Foto bekannt.':
        'Trace the outline of the part seen from the side, top and underside, once all the way round. No ruler is needed here: the length of the part is known from the first photo.',
    '%.4f mm je Bildpunkt':
        '%.4f mm per pixel',
    'Noch kein Profil\n ':
        'No profile yet\n ',
    'Größe der Kontur: %.1f x %.1f mm\n%d Punkte':
        'Outline size: %.1f x %.1f mm\n%d points',
    'Gridfinity Studio: Kontrollfoto nicht eingefügt: %s\n':
        'Gridfinity Studio: photo for checking not inserted: %s\n',
    'Höhe zu Länge: 1 : %.1f\n%d Punkte':
        'Height to length: 1 : %.1f\n%d points',
    'In Part Design bearbeiten':
        'Edit in Part Design',
    'Wechselt zu Part Design. Ist ein Gridfinity-Teil ausgewählt, wird es als Body bereitgestellt, an dem du eigene Skizzen, Taschen und Aufsätze anbringen kannst. Der Body folgt dem Teil weiter.':
        'Switches to Part Design. If a Gridfinity part is selected, it is provided as a body to which you can add your own sketches, pockets and pads. The body keeps following the part.',
    'Zurück zu Gridfinity Studio':
        'Back to Gridfinity Studio',
    'Wechselt zurück in den Arbeitsbereich Gridfinity Studio':
        'Switches back to the Gridfinity Studio workbench',
    'Gridfinity Studio: Sicherung der Einstellungen beim Beenden nicht eingerichtet: %s\n':
        'Gridfinity Studio: saving the settings on exit could not be set up: %s\n',
    'Typ':
        'Type',
    'Raster':
        'Grid',
    'Maße (mm)':
        'Size (mm)',
    'Volumen (cm³)':
        'Volume (cm³)',
    'Gewicht massiv PLA (g)':
        'Weight solid PLA (g)',
    'Teile':
        'pieces',
    'Summe':
        'Total',
    'Bitte eine Baseplate auswählen':
        'Please select a baseplate',
    'Bitte einen Bin auswählen':
        'Please select a bin',
    'Der Bin hat nur ein Fach nebeneinander. Erhöhe CompartmentsX oder trage CustomSplitX ein.':
        'The bin has only one compartment side by side. Increase CompartmentsX or enter CustomSplitX.',
    'Duplizieren geht nur mit Bins':
        'Only bins can be duplicated',
    'Ein Ausschnitt-Bin gehört zu seinem Werkzeug und lässt sich nicht duplizieren':
        'A cutout bin belongs to its tool and cannot be duplicated',
    'Steckplatz %d':
        'Slot %d',
    'Unbekanntes Format: %s':
        'Unknown format: %s',
    'Gridfinity-Bins, Baseplates und Deckel parametrisch erzeugen':
        'Create Gridfinity bins, baseplates and lids parametrically',
    'Ungültige Anfrage': 'Invalid request',
    'Kennwort fehlt oder ist falsch': 'Password is missing or wrong',
    'Unbekannter Befehl: %s': 'Unknown command: %s',
    'Falsche Angaben: %s': 'Wrong arguments: %s',
    # in beiden Sprachen gleich
    'Gridfinity Studio: %s\n': 'Gridfinity Studio: %s\n',
    'Bin': 'Bin',
    'Baseplate': 'Baseplate',
    'Bins': 'Bins',
    'HoleBin': 'HoleBin',
    'CutoutBin': 'CutoutBin',
    'Lid': 'Lid',
    'Divider': 'Divider',
    'PhotoBody': 'PhotoBody',
    'Outline': 'Outline',
    'none': 'none',
    'hex': 'hex',
    'Gridfinity': 'Gridfinity',
    'bin.svg': 'bin.svg',
    'round': 'round',
    ' x 7 mm': ' x 7 mm',
    ' mm': ' mm',
    '%.1f x %.1f mm': '%.1f x %.1f mm',
    'long': 'long',
    'one': 'one',
    'Name': 'Name',
    'Plain: glattes Loch zum Einkleben. Crush ribs: Quetschrippen, der Magnet wird eingepresst. Chamfered: Fase an der Öffnung. Side insert: der Magnet wird seitlich in den Fuß geschoben und kann nicht herausfallen':
        'Plain: smooth hole for gluing. Crush ribs: the magnet is pressed in. Chamfered: chamfer at the opening. Side insert: the magnet is pushed into the foot from the side and cannot fall out',
    'Brückenstufen zwischen Magnet- und Schraubenloch, damit der Übergang ohne Stützen druckbar ist':
        'Bridging steps between magnet and screw hole so the transition prints without supports',
    'front':
        'front',
    'plain':
        'plain',
    'Griffausschnitt in der Wand, siehe CutoutWalls':
        'Finger cutout in the wall, see CutoutWalls',
    'In welchen Wänden der Griffausschnitt sitzt':
        'Which walls get the finger cutout',
    'Sparboden: der Innenraum reicht bis in die Füße. Spart Material und Druckzeit, der Boden ist dann nicht mehr eben':
        'Efficient floor: the interior reaches down into the feet. Saves material and print time; the floor is no longer flat',
    'Fingermulde quer durch jeden Ausschnitt, damit sich das Teil greifen lässt':
        'Finger scoop across every cutout so the part can be gripped',
    'Breite der Fingermulde':
        'Width of the finger scoop',
    'Plain: glattes Loch zum Einkleben. Crush ribs: Quetschrippen, der Magnet wird eingepresst. Chamfered: Fase an der Öffnung':
        'Plain: smooth hole for gluing. Crush ribs: the magnet is pressed in. Chamfered: chamfer at the opening',
    'Waagerechte 3,35-mm-Löcher in den Außenkanten, um mehrere Platten mit M3-Schrauben zu verbinden. Der Boden wird dafür mindestens 6,75 mm stark':
        'Horizontal 3.35 mm holes in the outer edges to join several plates with M3 screws. The base becomes at least 6.75 mm thick for this',
    'Den Restplatz mit angeschnittenen Rasterzellen statt mit massivem Rand füllen (braucht FillPadding)':
        'Fill the remaining space with cut-off grid cells instead of a solid border (needs FillPadding)',
    'Größe und Form der Löcher stehen im Daten-Reiter unter Magnete und Schrauben.':
        'Size and shape of the holes are in the Data tab under Magnets and screws.',
    'Fingermulden':
        'Finger scoops',
    'Schneidet quer durch jede Vertiefung eine Mulde, damit du das Teil mit zwei Fingern greifen kannst. Sie entsteht als eigene Skizze und Tasche und lässt sich später verschieben.':
        'Cuts a scoop across every pocket so you can grip the part with two fingers. It is created as its own sketch and pocket and can be moved later.',
    '    Breite':
        '    Width',
    'Fingermulde Objekt %d':
        'Finger scoop object %d',
    'Mulde Objekt %d':
        'Scoop object %d',
    'Gridfinity Studio: Fingermulde für Objekt %d ausgelassen\n':
        'Gridfinity Studio: finger scoop for object %d left out\n',
    'Ein halbes Feld mehr in der Breite, etwa 2,5 statt 2':
        'Half a cell more in width, for example 2.5 instead of 2',
    'Ein halbes Feld mehr in der Tiefe':
        'Half a cell more in depth',
    'Felder, die der Bin auslässt, für L-, T- oder U-Formen. Schreibweise Spalte,Reihe ab 1 von vorn links, etwa "3,2; 3,3" oder als Bereich "2-3,2"':
        'Cells the bin leaves out, for L, T or U shapes. Written as column,row counted from 1 at the front left, for example "3,2; 3,3" or as a range "2-3,2"',
    'Ausgelassene Felder wie beim Bin, für Deckel auf L-, T- oder U-förmigen Bins':
        'Cells left out as for the bin, for lids on L, T or U shaped bins',
    'SkipCells: „%s“ ist kein Feld des Bins. Schreibweise: Spalte,Reihe, etwa 3,2; mehrere mit Leerzeichen oder Semikolon trennen':
        'SkipCells: “%s” is not a cell of the bin. Write column,row, for example 3,2; separate several with spaces or semicolons',
    'Ein Griffloch gibt es nur bei rechteckigen Deckeln':
        'A grip hole is only available for rectangular lids',
    'Es ist kein Feld übrig':
        'No cell is left',
    'Die Felder müssen zusammenhängen':
        'The cells must be connected',
    'Halbe Felder':
        'Half cells',
    'Felder, die der Bin auslässt, für L-, T- oder U-Formen. Schreibweise Spalte,Reihe ab 1 von vorn links; mehrere mit Semikolon trennen, Bereiche wie 2-3,2.':
        'Cells the bin leaves out, for L, T or U shapes. Written as column,row counted from 1 at the front left; separate several with semicolons, ranges like 2-3,2.',
    'Felder auslassen':
        'Leave out cells',
    'Ein halbes Feld mehr, etwa 2,5 statt 2':
        'Half a cell more, for example 2.5 instead of 2',
    '+ ½ breit':
        '+ ½ wide',
    '+ ½ tief':
        '+ ½ deep',
    'z. B. 3,2; 3,3':
        'e.g. 3,2; 3,3',
    'Normal: voller Rand mit Stützschräge. Slim: nur in Wandstärke, mehr Öffnung, etwas weniger Halt beim Stapeln. Sliding lid: Rand mit Führung für einen Schiebedeckel, nicht stapelbar':
        'Normal: full lip with a support chamfer. Slim: only as thick as the wall, wider opening, slightly less hold when stacking. Sliding lid: rim with a guide for a sliding lid, not stackable',
    'Aufnahme für Klick-Etiketten (Cullenect, 36 x 11 x 1,2 mm) in jeder Lasche, die breit genug ist. Die Lasche wird dafür mindestens 14,7 mm tief; LabelText entfällt':
        'Socket for click-in labels (Cullenect, 36 x 11 x 1.2 mm) in every tab that is wide enough. The tab becomes at least 14.7 mm deep for this; LabelText is dropped',
    'Schiebedeckel für einen Bin mit LipStyle Sliding lid. Er wird von vorn in die Führung geschoben':
        'Sliding lid for a bin with LipStyle Sliding lid. It is pushed into the guide from the front',
    'Verbindung der Stücke beim Zerlegen. Dovetail: angeformte Schwalbenschwänze. Butterfly: Taschen in beiden Stücken und lose Doppelschwalbenschwänze zum Eindrücken von unten. None: glatte Kanten. Mit ScrewTogether gibt es stattdessen Schraubenlöcher':
        'How the pieces are joined when splitting. Dovetail: moulded dovetails. Butterfly: pockets in both pieces and loose double dovetails pressed in from below. None: plain edges. With ScrewTogether there are screw holes instead',
    'Den Schiebedeckel gibt es nur bei rechteckigen Bins':
        'The sliding lid is only available for rectangular bins',
    '%s Verbinder (%s Stück drucken)':
        '%s connector (print %s of them)',
}
