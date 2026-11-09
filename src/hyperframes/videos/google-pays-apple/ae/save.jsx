#include "lib.jsx"
var OUT = "/Users/nikhilkoshal/Documents/video_editor/output/google-pays-apple/";
app.project.save(new File(OUT + "google-pays-apple.aep"));
var rq = app.project.renderQueue, it = rq.items.add(C), om = it.outputModule(1), t = om.templates;
var f = new File(ROOT + "ae/templates.txt"); f.open("w"); f.write(t.join("\n")); f.close();
it.remove();
