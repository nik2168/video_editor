#include "lib.jsx"
// swap the voice for the full mix (voice + bed + foley); re-run after build/ae_events.py to reload it
scene("BASE mix", "sound", function () {
  for (var i = C.numLayers; i >= 1; i--) { var n = C.layer(i).name; if (n == "BASE voice" || n == "BASE mix") C.layer(i).remove(); }
  var it = item(ROOT + "assets/mix-loop.wav"); it.mainSource.reload();
  var l = C.layers.add(it); l.name = "BASE mix"; l.moveToEnd();
  C.time = 0;
});
