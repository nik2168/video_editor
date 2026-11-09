#include "lib.jsx"
var OUT = "/Users/nikhilkoshal/Documents/video_editor/output/google-pays-apple/";
var rq = app.project.renderQueue;
for (var i = rq.numItems; i >= 1; i--) if (rq.item(i).status != RQItemStatus.DONE) rq.item(i).remove();
var it = rq.items.add(C);
try { it.applyTemplate("Best Settings"); } catch (e) {}
var om = it.outputModule(1); om.applyTemplate("H.264 - Match Render Settings - 15 Mbps");
om.file = new File(OUT + "google-pays-apple.mp4");
app.project.save();
var t0 = new Date().getTime();
rq.render();
var f = new File(ROOT + "ae/render.txt"); f.open("w"); f.write("rendered in " + ((new Date().getTime() - t0) / 1000) + " s"); f.close();
