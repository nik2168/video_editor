// A student's bedroom at night (two-words): study desk under a window, warm desk lamp, bed, bookshelf, ceiling fan, a city outside.
// Origin = floor under the chair. The boy sits facing -Z; desk top at y = DESK.y; window in the back wall (z = BACK) above the desk.
// buildRoom(renderer) -> { scene, DESK, PHONE0 (phone rest pose on the desk), CHAIR, set({ day 0..1, lamp 0..1, fan t, rain }) }.
// All Poly Haven models are CC0 (assets/ph2/INDEX.md).
import * as THREE from "three";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { phModel, phMat, V, dropOnto, removeWhere } from "./util.js";

export const DESK = { x: 0, y: 0.76, z: -1.22, w: 1.24, d: 0.7 }, BACK = -1.72, CHAIR = V(0, 0, -0.5);
export const PHONE0 = { pos: V(0.13, DESK.y + 0.0042, -1.0), rot: new THREE.Euler(-Math.PI / 2, 0, 0.32) };   // lying screen-up, top edge away from him, turned a little

function cityTex(day) {   // window backdrop: night (lit windows, moon) or day (pale sky, sunlit blocks)
  const c = document.createElement("canvas"); c.width = 2048; c.height = 1024; const g = c.getContext("2d");
  const sky = g.createLinearGradient(0, 0, 0, 1024); if (day) { sky.addColorStop(0, "#8fb8e8"); sky.addColorStop(0.7, "#d7e6f2"); } else { sky.addColorStop(0, "#04070f"); sky.addColorStop(0.65, "#101a33"); sky.addColorStop(1, "#2a2440"); }
  g.fillStyle = sky; g.fillRect(0, 0, 2048, 1024);
  if (!day) { g.fillStyle = "#e9eef8"; g.beginPath(); g.arc(1460, 230, 46, 0, 7); g.fill(); const mg = g.createRadialGradient(1460, 230, 40, 1460, 230, 200); mg.addColorStop(0, "rgba(200,215,255,.25)"); mg.addColorStop(1, "rgba(200,215,255,0)"); g.fillStyle = mg; g.fillRect(1200, 0, 520, 480); }
  let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let layer = 0; layer < 3; layer++) { let x = -20; while (x < 2048) { const w = 90 + r() * 170, h = 240 + r() * 420 - layer * 90, top = 1024 - h;
      const shade = day ? [190 - layer * 25, 196 - layer * 22, 205 - layer * 18] : [14 + layer * 6, 18 + layer * 6, 30 + layer * 8]; g.fillStyle = `rgb(${shade})`; g.fillRect(x, top, w, h);
      for (let wy = top + 16; wy < 1010; wy += 26) for (let wx = x + 10; wx < x + w - 12; wx += 20) { const on = r(); if (day) { g.fillStyle = `rgba(90,110,130,${0.25 + on * 0.2})`; g.fillRect(wx, wy, 11, 14); } else if (on > 0.55) { g.fillStyle = on > 0.9 ? "#ffd9a0" : on > 0.75 ? "#ffc070" : "#c9d8ff"; g.globalAlpha = 0.55 + on * 0.4; g.fillRect(wx, wy, 11, 14); g.globalAlpha = 1; } }
      x += w + 6 + r() * 30; } }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

export async function buildRoom(renderer) {
  const scene = new THREE.Scene(), pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.18; pm.dispose();
  scene.background = new THREE.Color(0x020305);
  const W = 3.8, D = 4.0, H = 2.85, X0 = -1.9, X1 = 1.9, Z1 = BACK + D;
  // floor, walls (back wall has the window hole), ceiling
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(W, D), phMat("laminate_floor_02", [2.5, 2.6], { env: 0.6 })); floor.rotation.x = -Math.PI / 2; floor.position.set(0, 0, BACK + D / 2); floor.receiveShadow = true; scene.add(floor);
  const wall = phMat("painted_plaster_wall", [2, 1.5], { color: 0xf1e6d6, env: 0.4 }), WIN = { x0: -0.78, x1: 0.78, y0: 1.02, y1: 2.24 };
  const wsh = new THREE.Shape([V(X0, 0, 0), V(X1, 0, 0), V(X1, H, 0), V(X0, H, 0)].map((v) => new THREE.Vector2(v.x, v.y))); const hole = new THREE.Path(); hole.moveTo(WIN.x0, WIN.y0); hole.lineTo(WIN.x1, WIN.y0); hole.lineTo(WIN.x1, WIN.y1); hole.lineTo(WIN.x0, WIN.y1); hole.closePath(); wsh.holes.push(hole);
  const bg = new THREE.ShapeGeometry(wsh); { const p = bg.attributes.position, uv = bg.attributes.uv; for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) / 2, p.getY(i) / 2); }
  const back = new THREE.Mesh(bg, wall.clone()); back.material.side = THREE.DoubleSide; back.position.z = BACK; back.receiveShadow = true; scene.add(back);
  const side = (x, ry) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(D, H), wall); m.position.set(x, H / 2, BACK + D / 2); m.rotation.y = ry; m.receiveShadow = true; scene.add(m); };
  side(X0, Math.PI / 2); side(X1, -Math.PI / 2);
  const front = new THREE.Mesh(new THREE.PlaneGeometry(W, H), wall); front.position.set(0, H / 2, Z1); front.rotation.y = Math.PI; front.receiveShadow = true; scene.add(front);
  const ceil = new THREE.Mesh(new THREE.PlaneGeometry(W, D), new THREE.MeshStandardMaterial({ color: 0xe9e4dc, roughness: 0.95 })); ceil.rotation.x = Math.PI / 2; ceil.position.set(0, H, BACK + D / 2); scene.add(ceil);
  const skirt = new THREE.MeshStandardMaterial({ color: 0x5a4636, roughness: 0.6 });
  for (const [x, z, w, ry] of [[0, BACK + 0.006, W, 0], [X0 + 0.006, BACK + D / 2, D, Math.PI / 2], [X1 - 0.006, BACK + D / 2, D, -Math.PI / 2]]) { const b = new THREE.Mesh(new THREE.BoxGeometry(w, 0.08, 0.012), skirt); b.position.set(x, 0.04, z); b.rotation.y = ry; scene.add(b); }
  // window: white frame + mullion, glass, city backdrop (night/day crossfade), curtains
  const fm = new THREE.MeshStandardMaterial({ color: 0xf4f2ee, roughness: 0.45 }), fr = (w, h, x, y) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.09), fm); b.position.set(x, y, BACK); b.castShadow = true; scene.add(b); };
  const cx = (WIN.x0 + WIN.x1) / 2, cy = (WIN.y0 + WIN.y1) / 2, ww = WIN.x1 - WIN.x0, wh = WIN.y1 - WIN.y0;
  fr(ww + 0.1, 0.05, cx, WIN.y0); fr(ww + 0.1, 0.05, cx, WIN.y1); fr(0.05, wh, WIN.x0, cy); fr(0.05, wh, WIN.x1, cy); fr(0.035, wh, cx, cy); fr(ww, 0.03, cx, WIN.y0 + wh * 0.62);
  const sill = new THREE.Mesh(new THREE.BoxGeometry(ww + 0.22, 0.035, 0.18), fm); sill.position.set(cx, WIN.y0 - 0.02, BACK + 0.07); sill.castShadow = sill.receiveShadow = true; scene.add(sill);
  const glass = new THREE.Mesh(new THREE.PlaneGeometry(ww, wh), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.04, metalness: 0, transmission: 0, transparent: true, opacity: 0.08, envMapIntensity: 2 })); glass.position.set(cx, cy, BACK - 0.01); scene.add(glass);
  const cityN = new THREE.Mesh(new THREE.PlaneGeometry(64, 32), new THREE.MeshBasicMaterial({ map: cityTex(false), fog: false })), cityD = new THREE.Mesh(new THREE.PlaneGeometry(64, 32), new THREE.MeshBasicMaterial({ map: cityTex(true), transparent: true, opacity: 0, fog: false }));
  cityN.position.set(0, 9, BACK - 24); cityD.position.set(0, 9, BACK - 23.9); scene.add(cityN, cityD);
  const rainM = new THREE.MeshBasicMaterial({ color: 0xbfd0ff, transparent: true, opacity: 0, depthWrite: false }), rain = new THREE.Group(); scene.add(rain);
  for (let i = 0; i < 260; i++) { const s = new THREE.Mesh(new THREE.PlaneGeometry(0.004, 0.09 + (i % 5) * 0.03), rainM); s.position.set(cx - 1.6 + ((i * 0.6180339) % 1) * 3.2, 0, BACK - 0.6 - ((i * 0.381966) % 1) * 2.5); s.userData.p = (i * 0.7548776) % 1; rain.add(s); }
  const curtain = phMat("quatrefoil_jacquard_fabric", [1.2, 2], { color: 0x8a6e5a, side: THREE.DoubleSide, env: 0.3 });
  for (const s of [-1, 1]) { const g = new THREE.PlaneGeometry(0.62, 2.35, 40, 4), p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, 0.035 * Math.sin(p.getX(i) * 31 + s)); g.computeVertexNormals();
    const c = new THREE.Mesh(g, curtain); c.position.set(cx + s * (ww / 2 + 0.2), 1.32, BACK + 0.14); c.castShadow = c.receiveShadow = true; scene.add(c); }
  const rod = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, ww + 1.1, 12), new THREE.MeshStandardMaterial({ color: 0x2a2622, metalness: 0.7, roughness: 0.35 })); rod.rotation.z = Math.PI / 2; rod.position.set(cx, 2.5, BACK + 0.14); scene.add(rod);

  // study desk = the CC0 dining table scaled to desk size, plus what lives on it
  const desk = removeWhere(await phModel("dining_table"), (o) => /cloth/i.test(o.name));   /* the CC0 table without its tablecloth */
  { desk.updateMatrixWorld(true); const top = new THREE.Box3().setFromObject(desk).max.y; desk.scale.set(DESK.w / 2.26, DESK.y / top, DESK.d / 1.39); }   /* bare wooden top lands exactly at DESK.y */
  desk.position.set(DESK.x, 0, DESK.z); scene.add(desk);
  const chair = await phModel("SchoolChair_01"); chair.position.copy(CHAIR); chair.rotation.y = Math.PI; scene.add(chair);
  const lamp = await phModel("desk_lamp_arm_01"); lamp.position.set(-0.56, DESK.y, -1.56); lamp.rotation.y = 0.62; scene.add(lamp); desk.updateMatrixWorld(true);
  const books = await phModel("book_encyclopedia_set_01", "1k"); books.position.set(0.3, DESK.y, -1.52); books.rotation.y = 0.04; scene.add(books);
  const pad = await phModel("binder_notebook", "1k"); pad.position.set(-0.12, DESK.y, -1.12); pad.rotation.y = 0.18; scene.add(pad);
  const pens = new THREE.Group(); scene.add(pens); pens.position.set(-0.34, DESK.y, -1.42);   /* three pens lying flat on the desk */
  for (const [x, z, ry, col] of [[0, 0, 0.35, 0xe0b22a], [0.025, 0.03, 0.18, 0x1c1d22], [-0.02, 0.05, 0.52, 0x2c4c9a]]) { const pen = new THREE.Group(), body = new THREE.Mesh(new THREE.CylinderGeometry(0.0045, 0.0045, 0.13, 14), new THREE.MeshStandardMaterial({ color: col, roughness: 0.45 })), tip = new THREE.Mesh(new THREE.ConeGeometry(0.0045, 0.018, 14), new THREE.MeshStandardMaterial({ color: 0xd8c8a8, roughness: 0.6 }));
    tip.position.y = 0.074; pen.add(body, tip); pen.rotation.set(0, ry, Math.PI / 2); pen.position.set(x, 0.0045, z); pen.traverse((o) => { if (o.isMesh) o.castShadow = o.receiveShadow = true; }); pens.add(pen); }
  const clock = await phModel("alarm_clock_01", "1k"); clock.position.set(0.5, DESK.y, -1.3); clock.rotation.y = -0.4; scene.add(clock);
  const plant = await phModel("potted_plant_04", "1k"); plant.position.set(-0.1, DESK.y, -1.52); scene.add(plant);
  for (const p of [lamp, books, pad, clock, plant]) dropOnto(p, desk, DESK.y + 0.3);   /* every desk prop rests on the wood */
  const lap = await phModel("classic_laptop", "1k"); lap.position.set(1.32, 0.62, 1.55); lap.rotation.y = -2.4; lap.scale.setScalar(0.75); scene.add(lap);
  // bed along the right wall, pillows; bookshelf on the left wall; a picture frame; ceiling fan
  const bed = await phModel("old_bed_frame"); bed.position.set(1.42, 0, 0.75); scene.add(bed);
  const sheet = phMat("fabric_pattern_07", [2, 3], { color: 0xd9dde6, env: 0.3 }), mat = new THREE.Mesh(new THREE.BoxGeometry(0.86, 0.2, 1.92, 8, 2, 8), sheet); mat.position.set(1.42, 0.5, 0.78); mat.castShadow = mat.receiveShadow = true; scene.add(mat);
  const pil = await phModel("throw_pillows_01", "1k"); pil.position.set(1.42, 0.6, -0.08); pil.rotation.y = 0; pil.scale.setScalar(0.8); scene.add(pil);
  const shelf = await phModel("wooden_bookshelf_worn"); shelf.position.set(X0 + 0.3, 0, -0.3); shelf.rotation.y = Math.PI / 2; scene.add(shelf);
  const enc = await phModel("book_encyclopedia_set_01", "1k"); for (const [y, z] of [[0.52, -0.55], [0.95, -0.1], [1.38, -0.7], [1.38, 0.05]]) { const b = enc.clone(true); b.position.set(X0 + 0.32, y, z); b.rotation.y = Math.PI / 2; scene.add(b); dropOnto(b, shelf, y + 0.2); }
  const frame = await phModel("hanging_picture_frame_01", "1k"); frame.position.set(X1 - 0.02, 1.6, -0.6); frame.rotation.y = -Math.PI / 2; scene.add(frame);
  const wclock = await phModel("wall_clock", "1k"); wclock.position.set(X0 + 0.01, 2.15, 0.9); wclock.rotation.y = Math.PI / 2; scene.add(wclock);
  const fan = await phModel("ceiling_fan", "1k"); fan.position.set(0, H, 0.4); scene.add(fan);

  // lights: warm desk lamp (key), cool moon through the window, low fill; the phone's own glow is added by the video
  const lampHead = V(-0.33, DESK.y + 0.47, -1.24);
  const key = new THREE.SpotLight(0xffb36b, 9, 4.5, 0.95, 0.75, 1.6); key.position.copy(lampHead); key.target.position.set(0.05, DESK.y, -1.05); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0004; key.shadow.radius = 4; scene.add(key, key.target);
  const bulb = new THREE.PointLight(0xffa860, 1.2, 3.2, 1.8); bulb.position.copy(lampHead).add(V(0, 0.05, 0)); scene.add(bulb);
  const moon = new THREE.DirectionalLight(0x8eaaf0, 0.7); moon.position.set(0.8, 4, BACK - 4); moon.target.position.set(0, 0.6, 0); moon.castShadow = true; moon.shadow.mapSize.set(2048, 2048); Object.assign(moon.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3, near: 0.5, far: 12 }); moon.shadow.bias = -0.0005; scene.add(moon, moon.target);
  const fill = new THREE.HemisphereLight(0x9fb2d8, 0x2a2018, 0.22); scene.add(fill);
  const sun = new THREE.DirectionalLight(0xffe2b8, 0); sun.position.set(-1.2, 3.2, BACK - 3); sun.target.position.set(0.3, 0.4, 0); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3, near: 0.5, far: 12 }); sun.shadow.bias = -0.0005; scene.add(sun, sun.target);

  function set({ day = 0, lamp: lk = 1, fanT = 0, rain: rk = 0, t = 0 } = {}) {
    cityD.material.opacity = day; key.intensity = 9 * lk; bulb.intensity = 1.2 * lk; moon.intensity = 0.7 * (1 - day); sun.intensity = 3.2 * day;
    fill.intensity = 0.22 + 1.1 * day; fill.color.setRGB(0.62 + 0.3 * day, 0.7 + 0.2 * day, 0.85); scene.environmentIntensity = 0.18 + 0.5 * day;
    fan.rotation.y = fanT * 4.2;
    rainM.opacity = 0.35 * rk; for (const s of rain.children) s.position.y = 3.2 - (((t * 7 + s.userData.p * 3.2) % 3.2));
  }
  set();
  return { scene, DESK, PHONE0, CHAIR, BACK, WIN, set, key, lampHead };
}
