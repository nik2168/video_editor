#include "lib.jsx"
// S5 why 25.3 - 32.1: "Now you might be like, why would Google pay that much for one little box? Because most people just stick with whatever comes on their phone."
scene("S5 ", "S5 why", function () {
  var P = "S5 ", T0 = 25.3, T1 = 32.1;
  var h = homeSet(P, T0, T1);
  var head = null; for (var i = 1; i <= C.numLayers; i++) if (C.layer(i).name == P + "pichai head") head = C.layer(i);
  K(head, "Y Rotation", [[26.6, 0], [26.85, -28], [27.9, -28], [28.2, 0]]);
  var q = txt(P, "?", 26.6, 29.1, [650, 640, -100], 240, [1, 0.8, 0.3], 50, "question"); slam(q, 26.73);
  q.property("Z Rotation").expression = "Math.sin(time*9)*10"; out(q, 28.9);
  var pill = rrect(P, "little box", 600, 90, 45, [0.95, 0.95, 0.97], null, 0, 28.2, 29.15, [540, 470, -100]); popIn(pill, 28.28, 70);
  var pt = txt(P, "Search or enter website", 28.2, 29.15, null, 38, [0.45, 0.45, 0.5], 0, "box text"); childOf(pt, pill, [0, 0, -2]);
  var lb = txt(P, "ONE LITTLE BOX", T0, 29.15, [540, 350, -60], 66, [0.86, 0.86, 0.88], 14, "one little box"); dropText(lb, 28.2, 0.4, 260);
  out(pill, 29.05); out(lb, 29.05);
  var row = rrect(P, "settings row", 760, 120, 24, [0.16, 0.16, 0.19], [0.35, 0.35, 0.4], 3, 29.15, T1, [540, 470, -100]); rise(row, 29.2);
  var r1 = txt(P, "Search Engine", 29.15, T1, null, 40, [1, 1, 1], 0, "row label", "AvenirNext-DemiBold"); childOf(r1, row, [-170, 14, -2]);
  var r2 = txt(P, "Google  >", 29.15, T1, null, 40, [0.6, 0.6, 0.65], 0, "row value", "AvenirNext-DemiBold"); childOf(r2, row, [230, 14, -2]);
  var lk = txt(P, "LOCKED\rIN", 30.1, T1, [700, 760, -200], 76, [0.92, 0.12, 0.14], 22, "locked in"); lk.property("Z Rotation").setValue(-6); slam(lk, 30.17);
  K(row, "Z Rotation", [[31.0, 0], [31.08, 3], [31.16, -3], [31.24, 2], [31.32, 0]]);
  camMove(T0, T1, [[T0, [420, 1080, -1400]], [26.7, [400, 1070, -1300]], [T1 - 1 / 30, [500, 1050, -1500]]],
                  [[T0, [420, 1060, 0]], [26.7, [400, 1050, 0]], [T1 - 1 / 30, [520, 1030, 0]]]);
  C.time = 30.6;
});
