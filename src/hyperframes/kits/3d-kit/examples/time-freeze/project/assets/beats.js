// time-freeze timing. L = line starts / ends (seconds). PROVISIONAL until build/timing-tf.py writes assets/lines.js from the voice.
// Everything else is keyed off L, so retiming the voice moves every shot with it.
import { L as LV } from "./lines.js";
export const L = LV;
export const DUR = L.end;

// ---- world clocks: piecewise-linear RATE curves, integrated exactly (seek-safe).
// sim = everything in the world (cars, people, water, birds, dragonfly). girl = her own clock (she moves while the world is frozen).
function clock(keys) {   // keys: [[t, rate], ...] sorted; rate is linear between keys, constant outside
  const acc = [0]; for (let i = 1; i < keys.length; i++) acc.push(acc[i - 1] + (keys[i][0] - keys[i - 1][0]) * (keys[i][1] + keys[i - 1][1]) / 2);
  return (t) => {
    if (t <= keys[0][0]) return (t - keys[0][0]) * keys[0][1];
    for (let i = 1; i < keys.length; i++) if (t <= keys[i][0]) { const [t0, r0] = keys[i - 1], [t1, r1] = keys[i], u = t - t0, s = (r1 - r0) / (t1 - t0); return acc[i - 1] + r0 * u + 0.5 * s * u * u; }
    const n = keys.length - 1; return acc[n] + (t - keys[n][0]) * keys[n][1];
  };
}
// key moments
export const T = {
  freeze: L.n1.s + 0.86 * (L.n1.e - L.n1.s),   // on "time"
  grab: L.n5.s + 0.58 * (L.n5.e - L.n5.s),     // "...and pull him": she takes his arm
  slap: L.n10.s + 0.62 * (L.n10.e - L.n10.s),  // the hand lands
};
T.safe = T.grab + 2.1;                // the shove plays in slow-mo; once they are clear the world (and she) go back to 1x
T.resume = T.safe;
T.drop = L.n7.s + 1.3;                // "pied flycatcher": the camera is above the bird, the world drops to its speed
T.slow2 = L.n8.s + 1.6;               // the dragonfly: slower still
T.crash0 = -1.15;
const SIM_AT_FREEZE = 0.62;   // sim seconds after impact when it freezes (Ferrari airborne, sliding at the boy)
// sim RATE keys: run, slam to 0 on "time", frozen, a creep while she shoves him, 1x once safe; bird 0.6 -> 0.28, dragonfly 0.12; gag 1x, hand 0.2x, slap 1x
export const simRate = [
  [0, 1], [T.freeze - 0.18, 1], [T.freeze, 0], [T.grab, 0], [T.grab + 0.4, 0.06], [T.safe - 0.15, 0.06], [T.safe + 0.3, 1],
  [L.n6.s - 0.1, 1], [L.n6.s + 0.4, 0.6], [T.drop - 0.05, 0.6], [T.drop + 0.3, 0.28], [T.slow2 - 0.1, 0.28], [T.slow2 + 0.4, 0.12],
  [L.n9.s - 0.1, 0.12], [L.n9.s + 0.5, 1], [L.n10.s - 0.05, 1], [L.n10.s + 0.12, 0.2], [T.slap - 0.06, 0.2], [T.slap + 0.04, 1], [DUR + 1, 1],
];
const simRaw = clock(simRate);
const off = SIM_AT_FREEZE - simRaw(T.freeze);
export const simT = (t) => simRaw(t) + off;   // sim 0 = impact
export const SIM = { freeze: SIM_AT_FREEZE, open: simT(0) };
// girl: her own clock while the world is frozen (real time, then 0.45x for the slow-mo shove); after "safe" she lives in the world clock
const girlRaw = clock([[0, 1], [T.grab - 0.15, 1], [T.grab + 0.15, 0.45], [T.safe - 0.2, 0.45], [T.safe + 0.25, 1], [DUR + 1, 1]]);
export const girlT = (t) => (t < T.safe ? girlRaw(t) : simT(t) - simT(T.safe) + girlRaw(T.safe));
