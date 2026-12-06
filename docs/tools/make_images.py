# SPDX-License-Identifier: LGPL-2.1-or-later
"""Erzeugt die Bilder des Handbuchs.

Läuft in einer sichtbaren FreeCAD-Instanz mit frischem Profil, also im
Original-Aussehen von FreeCAD. Aufruf über ``make_images.sh``, das die
Instanz einmal mit dem hellen und einmal mit dem dunklen Thema startet.
Zielordner und Fortschrittsdatei kommen aus der Umgebung.
"""
import os
import traceback

import FreeCAD as App
import FreeCADGui as Gui

OUT = os.environ["GFS_IMAGES"]
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PHOTO = os.path.join(ROOT, "docs", "images", "example_photo.jpg")
log_file = open(os.path.join(OUT, "_log.txt"), "w")


def log(*a):
    log_file.write(" ".join(str(x) for x in a) + "\n")
    log_file.flush()


def main():
    import Part
    from PySide import QtCore, QtWidgets
    from freecad.gridfinity_studio import features as f, tools, photo, panel, switch, commands
    from freecad.gridfinity_studio import i18n
    EN = i18n.language() == "en"

    app = QtWidgets.QApplication.instance()
    V = App.Vector
    mw = Gui.getMainWindow()
    QtWidgets.QMessageBox.information = staticmethod(lambda *a, **k: None)
    Gui.activateWorkbench("GridfinityStudioWorkbench")
    mw.resize(1500, 950)
    app.processEvents()

    def pump(ms=250):
        end = QtCore.QTime.currentTime().addMSecs(ms)
        while QtCore.QTime.currentTime() < end:
            app.processEvents()

    only = os.environ.get("GFS_ONLY", "").split()   # nur diese Bilder neu

    def scene(name, build, view="iso", size=(1200, 820)):
        if only and name not in only:
            return
        try:
            doc = App.newDocument("Bild")
            build(doc)
            doc.recompute()
            v = Gui.ActiveDocument.ActiveView
            getattr(v, {"iso": "viewIsometric", "top": "viewTop",
                        "front": "viewFront"}[view])()
            Gui.SendMsgToActiveView("ViewFit")
            pump()
            v.saveImage(os.path.join(OUT, name + ".png"), size[0], size[1],
                        "Current")
            log("ok  ", name)
        except Exception:
            log("FEHLER", name, traceback.format_exc())
        finally:
            for d in list(App.listDocuments()):
                App.closeDocument(d)
            pump(100)

    def at(obj, x, y, z=0.0):
        obj.Placement = App.Placement(V(x, y, z), App.Rotation())
        return obj

    def hide(obj):
        obj.ViewObject.Visibility = False

    # --- Teile ---------------------------------------------------------------
    scene("bin", lambda d: f.create("Bin", d))
    scene("bin_compartments", lambda d: f.create(
        "Bin", d, UnitsX=3, UnitsY=2, HeightUnits=4.0, CompartmentsX=3,
        CompartmentsY=2, ScoopRadius=10.0, LabelTab="Full width",
        LabelText="M3;M4;M5"))  # in beiden Sprachen gleich
    scene("bin_custom_split", lambda d: f.create(
        "Bin", d, UnitsX=3, UnitsY=2, HeightUnits=3.0,
        CustomSplitX=[20.0, 70.0], CustomSplitY=[35.0]), view="top")

    def shapes(d):
        b = f.create("Bin", d, UnitsX=3, UnitsY=3, SkipCells="2-3,2-3")
        at(f.create("Bin", d, UnitsX=2, UnitsY=2, HeightUnits=2.0), 42, 42)
        at(f.create("Bin", d, UnitsX=3, UnitsY=2, SkipCells="2,2"), 150, 0)
        at(f.create("Bin", d, UnitsX=2, UnitsY=1, HalfX=True, HalfY=True),
           300, 0)
        return b
    scene("bin_shapes", shapes, size=(1400, 700))

    def lips(d):
        f.create("Bin", d, UnitsX=1, UnitsY=1)
        at(f.create("Bin", d, UnitsX=1, UnitsY=1, LipStyle="Slim"), 52, 0)
        at(f.create("Bin", d, UnitsX=1, UnitsY=1, StackingLip=False), 104, 0)
    scene("bin_lip", lips)

    def patterns(d):
        for n, style in enumerate(f.PATTERNS):
            at(f.create("Bin", d, UnitsX=2, UnitsY=2, HeightUnits=6.0,
                        WallPattern=True, PatternStyle=style), n * 94, 0)
    scene("bin_patterns", patterns)

    scene("bin_text", lambda d: f.create(
        "Bin", d, UnitsX=2, UnitsY=1, HeightUnits=5.0,
        Text="Screws" if EN else "Schrauben",
        TextSize=9.0), view="front")
    scene("bin_cutout", lambda d: f.create(
        "Bin", d, UnitsX=2, UnitsY=1, HeightUnits=4.0, FrontCutout=True))

    def magnets(d):
        b = f.create("Bin", d, UnitsX=2, UnitsY=2, Magnets=True, Screws=True)
        b.Placement = App.Placement(V(0, 0, 0), App.Rotation(V(1, 0, 0), 160))
    scene("bin_magnets", magnets)

    def magnet_styles(d):
        for n, style in enumerate(f.MAGNET_STYLES):
            b = f.create("Bin", d, UnitsX=1, UnitsY=1, HeightUnits=2.0,
                         StackingLip=False, Magnets=True, MagnetStyle=style)
            b.Placement = App.Placement(V(n * 50, 42, 0),
                                        App.Rotation(V(1, 0, 0), 180))
    scene("bin_magnet_styles", magnet_styles, view="top", size=(1400, 420))
    scene("bin_efficient", lambda d: f.create(
        "Bin", d, UnitsX=2, UnitsY=2, HeightUnits=2.0, EfficientFloor=True,
        StackingLip=False))
    scene("bin_cutout_all", lambda d: f.create(
        "Bin", d, UnitsX=2, UnitsY=2, HeightUnits=4.0, FrontCutout=True,
        CutoutWalls="All"))

    scene("parts_bin", lambda d: f.create(
        "Bin", d, **commands.NewPartsBin.props))

    def holes(d):
        for n, shape in enumerate(("Round", "Hexagon", "Square")):
            at(f.create("HoleBin", d, HoleShape=shape, HoleSize=9.0),
               0, n * 52)
        at(f.create("HoleBin", d, HoleShape="Rectangle", HoleSize=24.6,
                    HoleSizeY=2.6, HoleDepth=16.0, HoleSpacing=2.4,
                    HeightUnits=4.0), 0, 156)
    scene("hole_bin", holes)

    def holders(d):
        for n, name in enumerate(("AA batteries", "1/4 inch bits",
                                  "SD cards", "Pens")):
            at(f.create("HoleBin", d, **f.HOLDERS[name]), n * 94, 0)
    scene("holders", holders)

    def cutout(d):
        tool = d.addObject("Part::Feature", "Werkzeug")
        tool.Shape = Part.makeCylinder(7, 55, V(14, 21, 20), V(1, 0, 0)).fuse(
            Part.makeBox(22, 12, 9, V(52, 15, 15.5))).fuse(
            Part.makeSphere(9, V(14, 21, 20)))
        b = f.create("CutoutBin", d, UnitsX=2, UnitsY=1, HeightUnits=4.0)
        b.Tools = [tool]
        d.recompute()
        tool.Placement = App.Placement(V(0, 0, 26), App.Rotation())
        d.recompute()
        # Bin so zeigen, wie er das Werkzeug an seinem Platz ausspart
        tool.ViewObject.Transparency = 40
        tool.Placement = App.Placement(V(0, 0, 0), App.Rotation())
        d.recompute()
    scene("cutout_bin", cutout)

    def lid(d):
        b = f.create("Bin", d, UnitsX=2, UnitsY=2)
        at(f.create("Lid", d, UnitsX=2, UnitsY=2, GripHole=True), 0, 0, 40)
    scene("lid", lid)

    def slide(d):
        f.create("Bin", d, UnitsX=2, UnitsY=2, LipStyle="Sliding lid")
        at(f.create("Lid", d, UnitsX=2, UnitsY=2, Sliding=True, Play=0.2),
           0, -45, 21 + f.g.SLIDE_Z + 0.1)
    scene("lid_sliding", slide)
    scene("bin_label_socket", lambda d: f.create(
        "Bin", d, UnitsX=2, UnitsY=1, CompartmentsX=2, LabelTab="Full width",
        LabelSocket=True, StackingLip=False))

    def dividers(d):
        b = f.create("Bin", d, UnitsX=3, UnitsY=1, HeightUnits=4.0,
                     CompartmentsX=4)
        made = tools.make_dividers(b)
        d.recompute()
        made[1].ViewObject.Visibility = True
        s = made[1].Shape.copy()
        lifted = d.addObject("Part::Feature", "Herausgezogen")
        lifted.Shape = s
        lifted.Placement = App.Placement(
            made[1].Placement.Base + V(0, 0, 26), App.Rotation())
        hide(made[1])
    scene("dividers", dividers)

    def plates(d):
        for n, style in enumerate(("Open", "Magnets", "Solid base")):
            at(f.create("Baseplate", d, UnitsX=3, UnitsY=3, Style=style),
               n * 140, 0)
    scene("baseplate", plates)

    def weighted(d):
        b = f.create("Baseplate", d, UnitsX=3, UnitsY=2, Style="Weighted",
                     ScrewTogether=True)
        b.Placement = App.Placement(V(0, 0, 0), App.Rotation(V(1, 0, 0), 150))
    scene("baseplate_weighted", weighted)
    scene("baseplate_partial", lambda d: f.create(
        "Baseplate", d, DrawerWidth=300.0, DrawerDepth=200.0,
        PartialCells=True), view="top")
    scene("baseplate_rim", lambda d: f.create(
        "Baseplate", d, UnitsX=3, UnitsY=2, RimHeight=6.0))
    scene("baseplate_drawer", lambda d: f.create(
        "Baseplate", d, DrawerWidth=300.0, DrawerDepth=200.0), view="top")

    def split(d):
        p = f.create("Baseplate", d, UnitsX=8, UnitsY=6, Style="Magnets")
        pieces = tools.split_plate(p)
        d.recompute()
        for piece in pieces:
            c = piece.Shape.BoundBox.Center
            piece.Placement = App.Placement(
                V(18 if c.x > 170 else 0, 18 if c.y > 130 else 0, 0),
                App.Rotation())
    scene("baseplate_split", split, view="top")

    def butterfly(d):
        p = f.create("Baseplate", d, UnitsX=6, UnitsY=3, Style="Magnets",
                     BedX=180.0, BedY=180.0, SplitConnector="Butterfly")
        pieces = tools.split_plate(p)
        d.recompute()
        for piece in pieces[:2]:
            c = piece.Shape.BoundBox.Center
            piece.Placement = App.Placement(
                V(14 if c.x > 126 else 0, 0, 0), App.Rotation(V(1, 0, 0), 180))
        pieces[2].Placement = App.Placement(V(133, 22, 0), App.Rotation())
    scene("baseplate_split_butterfly", butterfly, view="top")

    def split_open(d):
        p = f.create("Baseplate", d, UnitsX=6, UnitsY=4, BedX=140.0,
                     BedY=180.0)
        pieces = tools.split_plate(p)
        d.recompute()
        for piece in pieces:
            c = piece.Shape.BoundBox.Center
            piece.Placement = App.Placement(
                V(14 * round((c.x - 126) / 100), 0, 0), App.Rotation())
    scene("baseplate_split_open", split_open, view="top")

    def filled(d):
        p = f.create("Baseplate", d, UnitsX=5, UnitsY=4)
        for kw in (dict(UnitsX=2, UnitsY=2, HeightUnits=5.0),
                   dict(UnitsX=3, UnitsY=1, CompartmentsX=3,
                        ScoopRadius=10.0)):
            tools.place_free(f.create("Bin", d, **kw))
        tools.place_free(f.create("HoleBin", d, **f.HOLDERS["AA batteries"]))
        tools.fill_plate(p, 2, HeightUnits=2.0)
    scene("fill_cells", filled)

    # --- Foto ----------------------------------------------------------------
    K = None
    # Konturen im Beispielfoto (Bildpunkte) mit der Tiefe der Vertiefung
    OBJ = [
        (6.0, [(687, 227), (1085, 227), (1085, 311), (769, 311), (769, 503),
               (687, 503)]),                                    # Winkel
        (16.0, [(922, 336), (960, 356), (969, 374), (975, 468), (990, 492),
                (993, 640), (986, 800), (980, 920), (974, 975), (955, 998),
                (925, 1004), (895, 1002), (868, 992), (848, 962), (841, 925),
                (845, 880), (856, 850), (856, 495), (868, 470), (875, 376),
                (884, 358)]),                                   # Cuttermesser
        (18.0, [(557, 238), (566, 300), (578, 380), (590, 450), (599, 500),
                (601, 560), (601, 622), (640, 640), (664, 658), (669, 688),
                (640, 703), (650, 760), (668, 820), (680, 880), (686, 940),
                (685, 1000), (676, 1055), (656, 1088), (628, 1094),
                (604, 1080), (530, 1080), (505, 1094), (478, 1080),
                (460, 1040), (452, 960), (456, 880), (466, 810), (477, 760),
                (472, 705), (457, 690), (456, 662), (480, 642), (520, 622),
                (521, 560), (523, 500), (533, 420), (545, 330),
                (552, 260)]),                                   # Spitzzange
        (20.0, [(1205, 326), (1228, 340), (1247, 370), (1255, 405),
                (1253, 445), (1258, 488), (1290, 497), (1319, 520),
                (1321, 540), (1296, 556), (1301, 610), (1310, 690),
                (1322, 760), (1330, 840), (1330, 910), (1322, 965),
                (1308, 1005), (1288, 1014), (1268, 1003), (1165, 1003),
                (1145, 1016), (1124, 1005), (1107, 960), (1100, 900),
                (1098, 800), (1100, 700), (1108, 620), (1115, 575),
                (1103, 548), (1101, 527), (1125, 505), (1152, 492),
                (1163, 488), (1162, 430), (1168, 380),
                (1183, 345)]),                                  # Seitenschneider
    ]
    RULER = ((1422.0, 171.0), (1422.0, 962.9), 200.0)   # 0 und 20 cm

    def photo_dialog(count, mode="top"):
        dlg = photo.PhotoDialog(PHOTO, mw, mode=mode)
        dlg.show()
        pump(300)
        if mode == "top":
            dlg.handle_a.setPos(*RULER[0])
            dlg.handle_b.setPos(*RULER[1])
            dlg.length.setValue(RULER[2])
        for n, (depth, pts) in enumerate(OBJ[:count]):
            if n:
                dlg.new_object()
            for x, y in pts:
                dlg.add_point(x, y)
            dlg.close_contour()
            dlg.depth.setValue(depth)
        dlg.smooth.setChecked(True)
        dlg.refresh_overlays()
        pump(300)
        return dlg

    data = None
    try:
        dlg = photo_dialog(0)
        dlg.grab().save(os.path.join(OUT, "photo_scale.jpg"), "JPG", 88)
        dlg.view.fitInView(QtCore.QRectF(1180, 160, 480, 330),
                           QtCore.Qt.KeepAspectRatio)
        dlg.refresh_overlays()
        pump(200)
        dlg.view.grab().save(os.path.join(OUT, "photo_ruler_close.jpg"), "JPG", 88)
        dlg.close()
        dlg = photo_dialog(1)
        dlg.grab().save(os.path.join(OUT, "photo_outline.jpg"), "JPG", 88)
        dlg.close()
        dlg = photo_dialog(4)
        dlg.clearance.setValue(1.0)
        dlg.use_gap.setChecked(True)
        dlg.use_finger.setChecked(True)
        dlg.set_active(3)
        pump(200)
        dlg.grab().save(os.path.join(OUT, "photo_several.jpg"), "JPG", 88)
        data = dlg.result_data()
        dlg.close()
        side = photo.PhotoDialog(PHOTO, mw, mode="side")
        side.show()
        pump(300)
        for x, y in ((500, 560), (1140, 560), (1140, 600), (1020, 652),
                     (620, 652), (500, 600)):
            side.add_point(x, y)
        side.close_contour()
        pump(200)
        side.grab().save(os.path.join(OUT, "photo_side.jpg"), "JPG", 88)
        side_data = side.result_side()
        side.close()
        log("ok   foto-fenster")
    except Exception:
        log("FEHLER foto-fenster", traceback.format_exc())

    if data:
        scene("photo_result", lambda d: photo.build_all(d, data), view="top")
        scene("photo_result_iso", lambda d: photo.build_all(d, data))
        one = dict(data)
        one["objects"] = data["objects"][:1]
        one["gap"] = None

        def with_profile(d):
            sp = dict(one)
            sp.update(side_data)
            sp["objects"] = [dict(one["objects"][0], depth=14.0)]
            parts, helpers, _p = photo.build_all(d, sp)
            helpers[0].ViewObject.Visibility = True
            helpers[0].Placement = App.Placement(
                helpers[0].Placement.Base + V(0, 0, 45), App.Rotation())
            d.recompute()
            helpers[0].Placement = App.Placement(
                helpers[0].Placement.Base, App.Rotation())
        scene("photo_side_result", with_profile)

    def pd(d):
        b = f.create("Bin", d, UnitsX=2, UnitsY=2, HeightUnits=4.0,
                     Filled=True)
        body = switch.make_body(b)
        sk = body.newObject("Sketcher::SketchObject", "Skizze")
        plane = [o for o in body.Origin.OriginFeatures
                 if getattr(o, "Role", "") == "XY_Plane"][0]
        sk.AttachmentSupport = [(plane, "")]
        sk.MapMode = "FlatFace"
        sk.AttachmentOffset = App.Placement(V(0, 0, 28), App.Rotation())
        sk.addGeometry(Part.Circle(V(28, 28, 0), V(0, 0, 1), 14), False)
        sk.addGeometry(Part.Circle(V(60, 56, 0), V(0, 0, 1), 9), False)
        d.recompute()
        pk = body.newObject("PartDesign::Pocket", "Tasche")
        pk.Profile = sk
        pk.Length = 16.0
        d.recompute()
        if abs(body.Shape.Volume - b.Shape.Volume) < 1:
            pk.Reversed = True
            d.recompute()
        sk.ViewObject.Visibility = False
    scene("part_design", pd)

    # --- Oberfläche ----------------------------------------------------------
    try:
        doc = App.newDocument("Bild")
        Gui.runCommand("GFS_Bin")
        pump(500)
        if panel.current is not None:
            panel.current.widgets["UnitsX"].setValue(3)
            panel.current.widgets["CompartmentsX"].setValue(3)
            pump(600)
            form = panel.current.form
            target = form.parentWidget() or form
            # das ganze Aufgabenfeld samt OK und Abbrechen
            w = form
            for _ in range(6):
                if w.parentWidget() is None:
                    break
                w = w.parentWidget()
                if w.metaObject().className().endswith("TaskView") or \
                        "Task" in w.metaObject().className():
                    target = w
            target.grab().save(os.path.join(OUT, "quick_panel.png"))
            Gui.SendMsgToActiveView("ViewFit")
            pump(400)
            mw.grab().save(os.path.join(OUT, "window_quick_panel.png"))
            panel.current.accept()
        pump(1200)      # Befehle werden erst kurz nach dem Schließen wieder aktiv
        for key, _names in commands.GROUPS:
            title = "Gridfinity " + commands.group_title(key)
            bars = [t for t in mw.findChildren(QtWidgets.QToolBar)
                    if t.windowTitle() == title]
            if bars:
                bars[0].setVisible(True)
                pump(100)
                name = {"Bins": "toolbar_bins", "Baseplate": "toolbar_baseplate",
                        "Sonstiges": "toolbar_other"}[key] + ".png"
                bars[0].grab().save(os.path.join(OUT, name))
        pump(200)
        log("ok   oberfläche")
    except Exception:
        log("FEHLER oberfläche", traceback.format_exc())
    for d in list(App.listDocuments()):
        App.closeDocument(d)
    log("FERTIG")


try:
    main()
except Exception:
    log("FEHLER gesamt", traceback.format_exc())
log_file.close()
os._exit(0)
