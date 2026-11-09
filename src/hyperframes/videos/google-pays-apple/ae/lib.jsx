// google-pays-apple: AE helper library (ExtendScript). Included by each scene script.
var ROOT = "/Users/nikhilkoshal/Documents/video_editor/src/hyperframes/videos/google-pays-apple/";
var KIT = "/Users/nikhilkoshal/Documents/video_editor/src/hyperframes/kits/explainatory-motion/";
// Shorts safe zone: keep text + key props inside y 180..1440 and x < 920 (title/channel UI bottom, buttons right)
var SAFE = {top: 180, bottom: 1440, right: 920};
var COMP_NAME = "Google Pays Apple", W = 1080, H = 1920, FPS = 30, DUR = 39.6;
var FONT = "AvenirNext-Heavy";

function folder(name) {
  for (var i = 1; i <= app.project.numItems; i++) { var it = app.project.item(i); if (it instanceof FolderItem && it.name == name) return it; }
  return app.project.items.addFolder(name);
}
function findItem(name, type) {
  for (var i = 1; i <= app.project.numItems; i++) { var it = app.project.item(i); if (it.name == name && (!type || it instanceof type)) return it; }
  return null;
}
function getComp() {
  var c = findItem(COMP_NAME, CompItem);
  if (!c) {
    c = app.project.items.addComp(COMP_NAME, W, H, 1, DUR, FPS);
    c.bgColor = [0.04, 0.03, 0.05];
    c.renderer = "ADBE Advanced 3d";
    c.motionBlur = true; c.shutterAngle = 180;
  }
  return c;
}
var C = getComp(), ASSETS = folder("GPA assets");
function item(path) {
  var name = path.split("/").pop();
  var it = findItem(name, FootageItem);
  if (!it) { it = app.project.importFile(new ImportOptions(new File(path))); it.parentFolder = ASSETS; }
  return it;
}
// remove every layer whose name starts with prefix (lets a scene script be re-run cleanly)
function clearScene(prefix) {
  for (var i = C.numLayers; i >= 1; i--) if (C.layer(i).name.indexOf(prefix) == 0) C.layer(i).remove();
}
function span(l, t0, t1) { l.startTime = 0; l.inPoint = t0; l.outPoint = t1; return l; }
function in3d(l, pos) { l.threeDLayer = true; l.motionBlur = true; if (pos) l.property("Position").setValue(pos); return l; }
function sc(l, s) { l.property("Scale").setValue([s, s, s]); return l; }
function dims(p) {
  if (p.isSpatial) return 1;
  var v = p.value; return (v instanceof Array) ? v.length : 1;
}
// keys: [[t, value], ...]; ease: "ease" (default), "linear", "out" (fast start)
function K(l, name, keys, ease) {
  var p = (typeof name == "string") ? l.property(name) : name;
  var idx = [];
  for (var i = 0; i < keys.length; i++) { p.setValueAtTime(keys[i][0], keys[i][1]); }
  for (var i = 0; i < keys.length; i++) idx.push(p.nearestKeyIndex(keys[i][0]));
  var n = dims(p);
  if (ease == "linear") {
    for (var j = 0; j < idx.length; j++) try { p.setInterpolationTypeAtKey(idx[j], KeyframeInterpolationType.LINEAR); } catch (e) {}
    return p;
  }
  for (var j = 0; j < idx.length; j++) { var k = idx[j];
    var inf = ease == "out" ? 5 : 75, outf = ease == "out" ? 85 : 75;
    var a = [], b = [];
    for (var d = 0; d < n; d++) { a.push(new KeyframeEase(0, inf)); b.push(new KeyframeEase(0, outf)); }
    try { p.setTemporalEaseAtKey(k, a, b); } catch (e) {}
  }
  return p;
}
function img(prefix, path, t0, t1, pos, s, name) {
  var l = C.layers.add(item(path)); l.name = prefix + (name || path.split("/").pop());
  span(l, t0, t1); in3d(l, pos); if (s != null) sc(l, s); return l;
}
function centerAnchor(l, t) {
  var r = l.sourceRectAtTime(t, false);
  l.property("Anchor Point").setValue([r.left + r.width / 2, r.top + r.height / 2, 0]);
}
function txt(prefix, s, t0, t1, pos, size, color, depth, name, font) {
  var l = C.layers.addText(s); l.name = prefix + (name || s);
  var p = l.property("Source Text"), d = p.value;
  d.resetCharStyle(); d.font = font || FONT; d.fontSize = size; d.applyFill = true; d.fillColor = color || [1, 1, 1];
  d.applyStroke = false; d.justification = ParagraphJustification.CENTER_JUSTIFY; d.tracking = -10;
  p.setValue(d); span(l, t0, t1); in3d(l, pos); centerAnchor(l, t0);
  if (depth) { try { l.property("ADBE Extrsn Options Group").property("ADBE Extrsn Depth").setValue(depth); } catch (e) {} }
  return l;
}
function rrect(prefix, name, w, h, r, fill, stroke, sw, t0, t1, pos) {
  var l = C.layers.addShape(); l.name = prefix + name;
  var g = l.property("Contents").addProperty("ADBE Vector Group").property("Contents");
  var rc = g.addProperty("ADBE Vector Shape - Rect");
  rc.property("ADBE Vector Rect Size").setValue([w, h]); rc.property("ADBE Vector Rect Roundness").setValue(r);
  if (fill) g.addProperty("ADBE Vector Graphic - Fill").property("ADBE Vector Fill Color").setValue(fill);
  if (stroke) { var st = g.addProperty("ADBE Vector Graphic - Stroke"); st.property("ADBE Vector Stroke Color").setValue(stroke); st.property("ADBE Vector Stroke Width").setValue(sw || 6); }
  span(l, t0, t1); in3d(l, pos); return l;
}
function childOf(l, parent, pos, s) { l.parent = parent; l.property("Position").setValue(pos); sc(l, s == null ? 100 : s); l.property("Orientation").setValue([0, 0, 0]); return l; }
// letter-drop entrance: falls from above with a small bounce
function dropIn(l, t, h) {
  var p = l.property("Position").value; h = h || 520;
  K(l, "Position", [[t, [p[0], p[1] - h, p[2]]], [t + 0.2, [p[0], p[1] + 18, p[2]]], [t + 0.28, [p[0], p[1] - 6, p[2]]], [t + 0.34, p]]);
  K(l, "Opacity", [[t, 0], [t + 0.06, 100]], "linear");
  K(l, "X Rotation", [[t, -70], [t + 0.22, 6], [t + 0.34, 0]]);
}
function popIn(l, t, s) {
  s = s || 100;
  K(l, "Scale", [[t, [0, 0, 0]], [t + 0.16, [s * 1.12, s * 1.12, s * 1.12]], [t + 0.26, [s, s, s]]]);
}
function slam(l, t, s) {
  s = s || 100;
  K(l, "Scale", [[t, [s * 3, s * 3, s * 3]], [t + 0.12, [s * 0.94, s * 0.94, s * 0.94]], [t + 0.2, [s, s, s]]], "out");
  K(l, "Opacity", [[t, 0], [t + 0.05, 100]], "linear");
}
function rise(l, t, d) {
  var p = l.property("Position").value; d = d || 160;
  K(l, "Position", [[t, [p[0], p[1] + d, p[2]]], [t + 0.35, p]]);
  K(l, "Opacity", [[t, 0], [t + 0.15, 100]], "linear");
}

// ---- loop-safe periodic motion: everything periodic completes whole cycles in DUR, so the end matches frame 0
var LOOP_W = "(2*Math.PI*33/" + DUR + ")";   // ~5.24 rad/s head bob
function dropText(l, t, dur, h) {
  var an = l.property("ADBE Text Properties").property("ADBE Text Animators").addProperty("ADBE Text Animator");
  var sel = an.property("ADBE Text Selectors").addProperty("ADBE Text Selector");
  var pr = an.property("ADBE Text Animator Properties");
  pr.addProperty("ADBE Text Position 3D").setValue([0, -(h || 420), 0]);
  pr.addProperty("ADBE Text Opacity").setValue(0);
  K(l, sel.property("ADBE Text Percent Start"), [[t, 0], [t + (dur || 0.45), 100]], "linear");
  try { sel.property("ADBE Text Range Advanced").property("ADBE Text Levels Max Ease").setValue(60); } catch (e) {}
}
// the home set: Pichai behind a Google podium, Apple logo on the right, bills flying Google -> Apple
function homeSet(P, t0, t1) {
  var R = ROOT + "assets/img/rigs/pichai/", s = 0.28;
  var body = img(P, R + "body.png", t0, t1, [330, 1080, 40], s * 100, "pichai body");
  body.property("Casts Shadows").setValue(1);
  var head = img(P, R + "head.png", t0, t1, null, null, "pichai head");
  childOf(head, body, [501 + 339, 30 + 874, -2], 142); head.property("Anchor Point").setValue([339, 874, 0]);
  head.property("Casts Shadows").setValue(1);
  head.property("Z Rotation").expression = "Math.sin(time*" + LOOP_W + ")*4 + Math.sin(time*" + LOOP_W + "*2)*1.5";
  var collar = img(P, R + "collar.png", t0, t1, null, null, "pichai collar");
  childOf(collar, body, [751.5, 1802.5, -4]);
  var pod = rrect(P, "podium", 430, 270, 22, [0.09, 0.08, 0.1], [0.75, 0.6, 0.3], 5, t0, t1, [330, 1365, -40]);
  var g = img(P, ROOT + "assets/img/google-logo.png", t0, t1, null, null, "google on podium");
  var plate = rrect(P, "podium plate", 400, 160, 18, [0.97, 0.97, 0.97], null, 0, t0, t1, null);
  childOf(plate, pod, [0, -20, -3]); childOf(g, pod, [0, -20, -6], 19);
  var ap = img(P, ROOT + "assets/img/dl/apple-logo.svg", t0, t1, [740, 1010, 140], 26, "apple logo");
  var f = ap.property("Effects").addProperty("ADBE Fill"); f.property("Color").setValue([1, 1, 1]);
  var gl = ap.property("Effects").addProperty("ADBE Glo2"); try { gl.property("Glow Radius").setValue(60); gl.property("Glow Intensity").setValue(0.6); } catch (e) {}
  ap.property("Y Rotation").expression = "Math.sin(time*" + LOOP_W + "/3)*12";
  for (var i = 0; i < 7; i++) {
    var b = img(P, KIT + "tex/bill.jpg", t0, t1, null, 13, "bill " + i);
    b.property("Position").expression =
      "var u=((time*(19/" + DUR + "))+" + (i / 7).toFixed(4) + ")%1;" +
      "var a=[430,1330,-90],c=[740,1010,130],m=[600,880,-260];" +
      "var p=(1-u)*(1-u)*a[0]+2*(1-u)*u*m[0]+u*u*c[0],q=(1-u)*(1-u)*a[1]+2*(1-u)*u*m[1]+u*u*c[1],r=(1-u)*(1-u)*a[2]+2*(1-u)*u*m[2]+u*u*c[2];[p,q,r]";
    // whole turns per DUR so the spin also loops; per-bill phase so they never line up
    b.property("Z Rotation").expression = "(time*360*" + (10 + 2 * i) + "/" + DUR + "+" + (i * 51) + ")%360";
    b.property("X Rotation").expression = "(time*360*" + (15 + 3 * i) + "/" + DUR + "+" + (i * 37) + ")%360";
    b.property("Opacity").expression = "var u=((time*(19/" + DUR + "))+" + (i / 7).toFixed(4) + ")%1; u<0.08? u/0.08*100 : (u>0.9? (1-u)/0.1*100 : 100)";
  }
  return {body: body, pod: pod, apple: ap};
}

function overlaysOnTop() { C.layer("BASE vignette").moveToBeginning(); C.layer("BASE grain").moveToBeginning(); }

function removeKeysIn(p, a, b) { for (var k = p.numKeys; k >= 1; k--) { var tt = p.keyTime(k); if (tt >= a - 0.001 && tt < b - 0.001) p.removeKey(k); } }
// camera keys for one scene: replaces whatever keys sat in [T0, T1)
function camMove(T0, T1, pos, poi, ease) {
  var cam = C.layer("BASE cam"), p = cam.property("Position"), q = cam.property("Point of Interest");
  removeKeysIn(p, T0, T1); removeKeysIn(q, T0, T1); K(cam, p, pos, ease); K(cam, q, poi, ease);
}
function out(l, t, dy) {   // quick exit: up + fade
  var p = l.property("Position").valueAtTime(t, false);
  K(l, "Position", [[t, p], [t + 0.2, [p[0], p[1] - (dy || 120), p[2]]]]); K(l, "Opacity", [[t, 100], [t + 0.18, 0]], "linear");
}
function pulse(l, t, s, k) { s = s || 100; k = k || 1.12; K(l, "Scale", [[t, [s, s, s]], [t + 0.08, [s * k, s * k, s * k]], [t + 0.22, [s, s, s]]]); }
function typeOn(l, str, t0, t1) {
  var p = l.property("Source Text");
  for (var i = 0; i <= str.length; i++) { var d = p.valueAtTime(t0, false); d.text = str.substr(0, i) || " "; p.setValueAtTime(t0 + (t1 - t0) * i / str.length, d); }
}
function ellipse(prefix, name, w, h, fill, stroke, sw, t0, t1, pos) {
  var l = C.layers.addShape(); l.name = prefix + name;
  var g = l.property("Contents").addProperty("ADBE Vector Group").property("Contents");
  g.addProperty("ADBE Vector Shape - Ellipse").property("ADBE Vector Ellipse Size").setValue([w, h]);
  if (fill) g.addProperty("ADBE Vector Graphic - Fill").property("ADBE Vector Fill Color").setValue(fill);
  if (stroke) { var st = g.addProperty("ADBE Vector Graphic - Stroke"); st.property("ADBE Vector Stroke Color").setValue(stroke); st.property("ADBE Vector Stroke Width").setValue(sw || 6); }
  span(l, t0, t1); in3d(l, pos); return l;
}
function pathShape(prefix, name, pts, fill, stroke, sw, t0, t1, pos) {
  var l = C.layers.addShape(); l.name = prefix + name;
  var g = l.property("Contents").addProperty("ADBE Vector Group").property("Contents");
  var sh = new Shape(); sh.vertices = pts; sh.closed = true;
  g.addProperty("ADBE Vector Shape - Group").property("ADBE Vector Shape").setValue(sh);
  if (fill) g.addProperty("ADBE Vector Graphic - Fill").property("ADBE Vector Fill Color").setValue(fill);
  if (stroke) { var st = g.addProperty("ADBE Vector Graphic - Stroke"); st.property("ADBE Vector Stroke Color").setValue(stroke); st.property("ADBE Vector Stroke Width").setValue(sw || 4); }
  span(l, t0, t1); in3d(l, pos); return l;
}
function maskRect(l, x0, y0, x1, y1) {
  var m = l.property("Masks").addProperty("Mask"), sh = new Shape();
  sh.vertices = [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]; sh.closed = true; m.property("Mask Path").setValue(sh); return m;
}
// a per-scene backdrop in front of the velvet wall (radial ramp)
function backdrop(P, T0, T1, inner, outer) {
  var s = C.layers.addSolid(outer, P + "backdrop", 4200, 6400, 1, DUR); span(s, T0, T1); in3d(s, [540, 960, 900]);
  var r = s.property("Effects").addProperty("ADBE Ramp");
  r.property("Ramp Shape").setValue(2); r.property("Start of Ramp").setValue([2100, 2600]); r.property("End of Ramp").setValue([2100, 5200]);
  r.property("Start Color").setValue(inner); r.property("End Color").setValue(outer);
  s.property("Accepts Shadows").setValue(1);
  return s;
}
function scene(P, label, fn) {
  app.beginUndoGroup("GPA " + label);
  try { clearScene(P); fn(); overlaysOnTop(); }
  catch (e) { var f = new File(ROOT + "ae/err.txt"); f.open("a"); f.writeln(label + ": line " + e.line + " " + e.toString()); f.close(); }
  C.openInViewer();
  app.endUndoGroup();
}
