#include "lib.jsx"
// END 38.28 - DUR: "And that's exactly why..." -> loops into frame 0. Same set and camera path as frame 0, same velocity.
scene("END ", "END loop", function () {
  var P = "END ", T0 = 38.28, T1 = DUR;
  homeSet(P, T0, T1);
  camMove(T0, T1, [[T0, [520, 960, -1775]], [T1, [520, 960, -1700]]], [[T0, [520, 960, 0]], [T1, [520, 960, 0]]], "linear");
  C.time = 39.0;
});
