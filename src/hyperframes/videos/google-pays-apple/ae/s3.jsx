#include "lib.jsx"
// S3 the check 9.65 - 15.55: "In 2022, Google's check to Apple was around twenty billion dollars. That's about fifty-five million dollars a day."
scene("S3 ", "S3 check", function () {
  var P = "S3 ", T0 = 9.65, T1 = 15.55, SP = "SignPainter-HouseScript";
  var yr = txt(P, "IN 2022", T0, T1, [540, 250, 0], 96, [0.86, 0.86, 0.88], 18, "in 2022"); dropText(yr, 9.7, 0.35, 300);
  var ck = rrect(P, "check", 900, 420, 18, [0.96, 0.93, 0.84], [0.6, 0.5, 0.3], 6, 10.45, T1, [540, 720, 0]);
  ck.property("X Rotation").setValue(-10); ck.property("Casts Shadows").setValue(1); dropIn(ck, 10.5, 700);
  var c1 = txt(P, "GOOGLE LLC", 10.45, T1, null, 34, [0.15, 0.15, 0.18], 0, "chk google"); childOf(c1, ck, [-290, -150, -2]);
  var c2 = txt(P, "PAY TO THE ORDER OF", 10.45, T1, null, 22, [0.4, 0.4, 0.42], 0, "chk payto"); childOf(c2, ck, [-270, -60, -2]);
  var c3 = txt(P, "Apple Inc.", 10.45, T1, null, 64, [0.1, 0.15, 0.4], 0, "chk payee", SP); childOf(c3, ck, [60, -60, -2]);
  var bx = rrect(P, "chk amount box", 330, 70, 8, [1, 1, 1], [0.6, 0.5, 0.3], 3, 10.45, T1, null); childOf(bx, ck, [250, 40, -2]);
  var am = txt(P, "$20,000,000,000", 12.4, T1, null, 38, [0.08, 0.08, 0.1], 0, "chk amount"); childOf(am, ck, [250, 52, -4]); popIn(am, 12.44);
  var sg = txt(P, "Sundar", 10.45, T1, null, 58, [0.1, 0.15, 0.4], 0, "chk sign", SP); childOf(sg, ck, [250, 150, -2]);
  var mm = txt(P, "memo: default search", 10.45, T1, null, 24, [0.4, 0.4, 0.42], 0, "chk memo"); childOf(mm, ck, [-250, 150, -2]);
  var big = txt(P, "$20 BILLION", 12.7, 13.6, [540, 1080, -150], 128, [1, 0.8, 0.3], 34, "20B reveal"); slam(big, 12.76); out(big, 13.4, 200);
  var cnt = txt(P, "$55 MILLION", 14.08, T1, [540, 1050, -150], 112, [1, 0.8, 0.3], 30, "55M counter");
  cnt.property("Source Text").expression = 'var v=Math.round(linear(time,14.12,14.62,0,55)); "$"+v+" MILLION"';
  popIn(cnt, 14.1);
  var dy = txt(P, "EVERY DAY", 15.1, T1, [540, 1190, -150], 82, [1, 1, 1], 16, "every day"); slam(dy, 15.22);
  camMove(T0, T1, [[T0, [540, 900, -2400]], [T0 + 0.45, [540, 900, -1550]], [13.4, [520, 880, -1450]], [T1 - 1 / 30, [560, 1060, -1500]]],
                  [[T0, [540, 820, 0]], [T0 + 0.45, [540, 820, 0]], [13.4, [540, 800, 0]], [T1 - 1 / 30, [540, 1000, 0]]]);
  C.time = 14.9;
});
