#include "lib.jsx"
var TS = [0.0, 1.6, 3.6, 6.5, 8.9, 11.0, 12.9, 14.9, 17.8, 19.8, 23.0, 25.0, 26.9, 30.5, 33.7, 35.0, 38.1, 39.56];
for (var j = 0; j < TS.length; j++) { try { C.saveFrameToPng(TS[j], new File(ROOT + "ae/peeks/f_" + ("00" + Math.round(TS[j] * 100)).slice(-4) + ".png")); } catch (e) {} }
