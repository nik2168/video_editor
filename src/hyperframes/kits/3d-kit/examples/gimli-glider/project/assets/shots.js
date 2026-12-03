import { T, DUR } from "./beats.js";
import { shotCamera } from "./stage.js";
export const shots = shotCamera([
  [[T.hook, [0.9, 1.5, 3.4], [0, 1.05, 0], 40], [T.look, [0.4, 1.45, 2.8], [0, 1.1, 0], 40]],
  [[T.look, [-0.6, 1.5, 1.8], [0, 1.4, 0], 38], [DUR, [-0.4, 1.5, 1.6], [0, 1.4, 0], 38]],
]);
