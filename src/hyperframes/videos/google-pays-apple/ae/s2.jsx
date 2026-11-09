#include "lib.jsx"
// S2 safari 4.46 - 9.65: "So the thing is, when you type something into Safari, it goes straight to Google, and you never picked that."
scene("S2 ", "S2 safari", function () {
  var P = "S2 ", T0 = 4.46, T1 = 9.65;
  backdrop(P, T0, T1, [0.13, 0.2, 0.42], [0.02, 0.03, 0.08]);
  var ph = rrect(P, "phone", 540, 990, 72, [0.06, 0.06, 0.08], [0.55, 0.55, 0.6], 10, T0, T1, [540, 930, 0]);
  ph.property("Casts Shadows").setValue(1);
  K(ph, "Y Rotation", [[T0, -16], [T1, -4]]);
  var scr = rrect(P, "screen", 504, 954, 56, [0.97, 0.97, 0.98], null, 0, T0, T1, null); childOf(scr, ph, [0, 0, -2]);
  var lab = txt(P, "Safari", T0, T1, null, 30, [0.2, 0.45, 0.95], 0, "safari label"); childOf(lab, ph, [0, -420, -4]);
  var bar = rrect(P, "address bar", 450, 72, 36, [0.88, 0.88, 0.9], null, 0, T0, T1, null); childOf(bar, ph, [0, -355, -4]);
  var ty = txt(P, " ", T0, T1, null, 30, [0.1, 0.1, 0.12], 0, "typed", "AvenirNext-DemiBold"); childOf(ty, ph, [0, -345, -6]);
  typeOn(ty, "how much does google pay apple", 5.54, 6.95);
  var top = txt(P, "YOU TYPE", T0, T1, [540, 290, 40], 72, [0.86, 0.86, 0.88], 14, "you type"); dropText(top, 5.5, 0.35, 260); out(top, 7.3);
  var ar = txt(P, "IT GOES TO", T0, T1, [540, 290, 40], 72, [0.86, 0.86, 0.88], 14, "it goes to"); rise(ar, 7.35);
  var g = img(P, ROOT + "assets/img/google-logo.png", 7.9, T1, null, null, "google result"); childOf(g, ph, [0, -230, -8], 12); popIn(g, 7.92, 12);
  for (var i = 0; i < 4; i++) {
    var r = rrect(P, "result " + i, 460, 34, 10, [0.84, 0.86, 0.9], null, 0, 8.0 + i * 0.08, T1, null);
    childOf(r, ph, [0, -110 + i * 80, -6]); popIn(r, 8.0 + i * 0.08);
  }
  var st = txt(P, "YOU NEVER\rPICKED THIS", 8.68, T1, [540, 960, -260], 96, [0.92, 0.12, 0.14], 22, "never picked");
  st.property("Z Rotation").setValue(-8); slam(st, 8.72);
  camMove(T0, T1, [[T0, [980, 900, -1500]], [T0 + 0.22, [580, 920, -1450]], [T1 - 1 / 30, [520, 940, -1380]]],
                  [[T0, [700, 900, 0]], [T0 + 0.22, [560, 900, 0]], [T1 - 1 / 30, [540, 920, 0]]]);
  C.time = 8.9;
});
