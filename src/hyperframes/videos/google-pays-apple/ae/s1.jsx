#include "lib.jsx"
// S1 home / hook 0 - 4.46: "Google pays Apple twenty billion dollars a year, just to be the search bar on your iPhone."
scene("S1 ", "S1 home", function () {
  var P = "S1 ", T0 = 0, T1 = 4.46;
  homeSet(P, T0, T1);
  var gp = txt(P, "GOOGLE PAYS APPLE", T0, T1, [540, 200, 60], 70, [0.86, 0.86, 0.88], 16, "google pays apple"); dropText(gp, 0.04, 0.6, 300); out(gp, 2.8);
  var big = txt(P, "$20 BILLION", T0, T1, [540, 340, 70], 118, [1, 0.8, 0.3], 34, "20B"); dropText(big, 0.82, 0.5);
  var yr = txt(P, "A YEAR", T0, T1, [740, 760, -120], 68, [0.86, 0.86, 0.88], 14, "a year"); rise(yr, 2.06);
  var pill = rrect(P, "search pill", 760, 104, 52, [0.95, 0.95, 0.97], null, 0, 2.95, T1, [540, 205, 40]);
  var pt = txt(P, "Search or enter website", 2.95, T1, null, 42, [0.45, 0.45, 0.5], 0, "pill text"); childOf(pt, pill, [20, 0, -2]);
  popIn(pill, 3.0); pulse(pill, 3.88, 100, 1.1);
  camMove(T0, T1, [[0, [520, 960, -1700]], [T1 - 1 / 30, [558, 941, -1452]]], [[0, [520, 960, 0]], [T1 - 1 / 30, [558, 941, 0]]], "linear");
  C.time = 1.6;
});
