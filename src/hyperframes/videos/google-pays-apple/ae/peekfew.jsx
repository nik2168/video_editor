#include "lib.jsx"
var TS = [6.5, 8.9, 26.9, 28.5, 30.5];
for (var j = 0; j < TS.length; j++) { try { C.saveFrameToPng(TS[j], new File(ROOT + "ae/peeks/g_" + ("00" + Math.round(TS[j] * 100)).slice(-4) + ".png")); } catch (e) {} }
