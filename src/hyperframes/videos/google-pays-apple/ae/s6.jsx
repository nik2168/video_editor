#include "lib.jsx"
// S6 everyone 32.1 - 38.28: "So Google gets the searches of everyone who never changes it, and every search is a chance to show you an ad."
scene("S6 ", "S6 everyone", function () {
  var P = "S6 ", T0 = 32.1, T1 = 38.28;
  backdrop(P, T0, T1, [0.12, 0.16, 0.36], [0.02, 0.02, 0.07]);
  var g = img(P, ROOT + "assets/img/google-logo.png", T0, T1, [540, 470, 0], 24, "google"); popIn(g, 32.22, 24);
  var plate = rrect(P, "google plate", 520, 210, 30, [0.97, 0.97, 0.97], null, 0, T0, T1, [540, 470, 8]); popIn(plate, 32.22);
  var n = 0;
  for (var r = 0; r < 6; r++) for (var c = 0; c < 4; c++) {
    var x = 200 + c * 200, y = 780 + r * 100, t = 33.05 + n * 0.035;
    var p = rrect(P, "pill " + n, 180, 46, 23, [0.95, 0.95, 0.97], null, 0, t, 36.0, [x, y, 0]); popIn(p, t);
    var fly = 34.3 + n * 0.04;
    K(p, "Position", [[fly, [x, y, 0]], [fly + 0.35, [540, 470, -20]]]); K(p, "Scale", [[fly + 0.2, [100, 100, 100]], [fly + 0.35, [0, 0, 0]]]);
    n++;
  }
  pulse(g, 34.7, 24, 1.15); pulse(g, 35.1, 24, 1.15); pulse(g, 35.5, 24, 1.2);
  var es = txt(P, "EVERY SEARCH", T0, T1, [540, 230, -60], 86, [0.86, 0.86, 0.88], 16, "every search"); dropText(es, 35.6, 0.4, 280);
  var ad = txt(P, "= AN AD", 37.9, T1, [540, 1020, -150], 150, [1, 0.8, 0.3], 36, "an ad"); slam(ad, 37.98);
  var sp = rrect(P, "sponsored tag", 300, 70, 35, [1, 0.8, 0.3], null, 0, 37.0, T1, [540, 1200, -120]); popIn(sp, 37.07);
  var spt = txt(P, "Sponsored", 37.0, T1, null, 36, [0.12, 0.1, 0.05], 0, "sponsored text"); childOf(spt, sp, [0, 12, -2]);
  camMove(T0, T1, [[T0, [540, 1250, -1650]], [34.2, [540, 1000, -1500]], [T1 - 1 / 30, [540, 860, -1350]]],
                  [[T0, [540, 1150, 0]], [34.2, [540, 900, 0]], [T1 - 1 / 30, [540, 860, 0]]]);
  C.time = 33.9;
});
