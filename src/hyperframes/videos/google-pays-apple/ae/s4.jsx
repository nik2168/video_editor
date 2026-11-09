#include "lib.jsx"
// S4 the 36% 15.55 - 25.3: "On top of that, Google hands Apple 36% of the ad money it makes from Safari searches, so when you search and click an ad, Apple gets a cut."
scene("S4 ", "S4 split", function () {
  var P = "S4 ", T0 = 15.55, T1 = 25.3;
  backdrop(P, T0, T1, [0.08, 0.3, 0.16], [0.01, 0.06, 0.03]);
  var g = img(P, ROOT + "assets/img/google-logo.png", 16.6, T1, [300, 330, 0], 15, "google"); popIn(g, 16.64, 15);
  var ap = img(P, ROOT + "assets/img/dl/apple-logo.svg", 17.2, T1, [790, 330, 0], 14, "apple");
  ap.property("Effects").addProperty("ADBE Fill").property("Color").setValue([1, 1, 1]); popIn(ap, 17.26, 14);
  var BILL = KIT + "tex/dollar1.jpg";
  var keep = img(P, BILL, T0, 21.7, [540, 820, 0], 40, "bill keep"); maskRect(keep, 0, 0, 1229, 836); rise(keep, 15.7, 300);
  var cut = img(P, BILL, T0, 21.7, [540, 820, 0], 40, "bill 36"); maskRect(cut, 1229, 0, 1920, 836); rise(cut, 15.7, 300);
  K(cut, "Position", [[18.9, [540, 820, 0]], [19.15, [600, 760, -120]], [19.6, [700, 420, -60]]]);
  K(cut, "Scale", [[18.9, [40, 40, 40]], [19.6, [22, 22, 22]]]); K(cut, "Z Rotation", [[18.9, 0], [19.6, 18]]);
  var line = rrect(P, "scan line", 8, 400, 4, [1, 0.8, 0.3], null, 0, 17.4, 18.95, [156, 820, -10]);
  K(line, "Position", [[17.45, [156, 820, -10]], [17.9, [647, 820, -10]]]);
  var pc = txt(P, "36%", 17.4, 21.7, [540, 1150, -150], 210, [1, 0.8, 0.3], 40, "36"); slam(pc, 17.5); out(pc, 21.5, 200);
  var of = txt(P, "OF SAFARI AD MONEY", 19.1, 21.7, [540, 1310, -150], 56, [0.9, 0.9, 0.92], 12, "of ad money"); rise(of, 19.2); out(of, 21.5);
  pulse(ap, 19.6, 14, 1.3);
  var ad = rrect(P, "ad card", 760, 260, 26, [1, 1, 1], null, 0, 21.8, T1, [540, 780, 0]); rise(ad, 21.85, 220); ad.property("Casts Shadows").setValue(1);
  var a1 = txt(P, "Sponsored", 21.8, T1, null, 28, [0.1, 0.1, 0.12], 0, "ad sponsored"); childOf(a1, ad, [-270, -80, -2]);
  var a2 = txt(P, "Best Laptops 2026 - Shop Now", 21.8, T1, null, 36, [0.1, 0.3, 0.85], 0, "ad title", "AvenirNext-DemiBold"); childOf(a2, ad, [0, -20, -2]);
  for (var i = 0; i < 2; i++) { var r = rrect(P, "ad line " + i, 640 - i * 160, 22, 8, [0.86, 0.87, 0.9], null, 0, 21.8, T1, null); childOf(r, ad, [-(i * 80), 40 + i * 40, -2]); }
  var cur = pathShape(P, "cursor", [[0, 0], [0, 64], [16, 50], [28, 76], [40, 70], [28, 45], [48, 45]], [1, 1, 1], [0, 0, 0], 4, 22.3, 24.0, [760, 1000, -60]);
  K(cur, "Position", [[22.35, [760, 1000, -60]], [22.9, [560, 800, -60]]]);
  K(cur, "Scale", [[22.94, [100, 100, 100]], [23.0, [80, 80, 80]], [23.1, [100, 100, 100]]]); pulse(ad, 22.96, 100, 1.05);
  var coin = ellipse(P, "coin", 120, 120, [1, 0.78, 0.25], [0.7, 0.5, 0.1], 8, 23.4, T1, [560, 780, -80]);
  var cs = txt(P, "$", 23.4, T1, null, 80, [0.55, 0.38, 0.05], 0, "coin $"); childOf(cs, coin, [0, 28, -2]);
  popIn(coin, 23.45); K(coin, "Position", [[23.6, [560, 780, -80]], [24.13, [790, 330, -20]]]);
  K(coin, "Opacity", [[24.1, 100], [24.2, 0]], "linear"); pulse(ap, 24.13, 14, 1.35);
  var ct = txt(P, "APPLE GETS\rA CUT", 24.8, T1, [540, 1120, -150], 92, [1, 0.8, 0.3], 22, "gets a cut"); slam(ct, 24.92);
  camMove(T0, T1, [[T0, [140, 900, -1500]], [T0 + 0.22, [500, 920, -1500]], [21.7, [560, 900, -1350]], [21.75, [540, 900, -1500]], [T1 - 1 / 30, [520, 920, -1350]]],
                  [[T0, [400, 900, 0]], [T0 + 0.22, [540, 860, 0]], [21.7, [540, 840, 0]], [21.75, [540, 880, 0]], [T1 - 1 / 30, [540, 880, 0]]]);
  C.time = 18.2;
});
