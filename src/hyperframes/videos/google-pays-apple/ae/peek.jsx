#include "lib.jsx"
// write layer list + a PNG frame for each time in PEEK_T
var out = [];
for (var i = 1; i <= C.numLayers; i++) { var l = C.layer(i); out.push(i + " " + l.name + " [" + l.inPoint.toFixed(2) + "-" + l.outPoint.toFixed(2) + "]"); }
var f = new File(ROOT + "ae/peek.txt"); f.open("w"); f.write(out.join("\n")); f.close();
var TS = (typeof PEEK_T != "undefined") ? PEEK_T : [1.6, 3.6];
for (var j = 0; j < TS.length; j++) { try { C.saveFrameToPng(TS[j], new File(ROOT + "ae/peek_" + TS[j] + ".png")); } catch (e) { var g = new File(ROOT + "ae/peek_err.txt"); g.open("w"); g.write(e.toString()); g.close(); } }
