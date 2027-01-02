// raster.mjs <folder>: draws the triangles and sprites that scene.py wrote there, into <folder>/picture as RGB. Prints
// where each sprite's feet are on the picture.
import { readFileSync, writeFileSync } from "node:fs";

const SMOOTH = 3;       // each pixel is the average of this many by this many
const TRIANGLE = 33;    // its texture, light map (-1 none, -2 water) and whether both sides show, then 3 corners of 10
const [, , folder] = process.argv;
const scene = JSON.parse(readFileSync(`${folder}/scene.json`, "utf8"));
const file = readFileSync(`${folder}/data`);
const data = file.buffer.slice(file.byteOffset, file.byteOffset + file.length);
const triangles = new Float32Array(data, 0, scene.floats);
const lights = new Uint8Array(data, scene.floats * 4, scene.lights);
const textures = [];
let at = scene.floats * 4 + scene.lights;
for (const [width, height] of scene.textures) {
  textures.push({ width, height, pixels: new Uint8Array(data, at, width * height * 4) });
  at += width * height * 4;
}

const width = scene.size[0] * SMOOTH, height = scene.size[1] * SMOOTH;
const color = new Float32Array(width * height * 3).fill(12);
const depth = new Float32Array(width * height);         // 1 / how far, so 0 is the farthest
const [cosTurn, sinTurn, cosTilt, sinTilt] = [Math.cos(scene.turn), Math.sin(scene.turn), Math.cos(scene.tilt),
  Math.sin(scene.tilt)];

/** A point on the picture: its x and y in pixels, and 1 / how far it is. */
function project(x, y, z) {
  const dx = x - scene.middle[0], dy = y - scene.middle[1], dz = z - scene.middle[2];
  const right = dx * cosTurn + dz * sinTurn, ahead = dz * cosTurn - dx * sinTurn;
  const far = 1 / (scene.away + ahead * cosTilt + dy * sinTilt);
  const zoom = scene.lens * SMOOTH * far;
  return [width / 2 + right * zoom, height / 2 - (ahead * sinTilt - dy * cosTilt) * zoom, far];
}

const texel = [0, 0, 0, 0];
/** The texture's color at u, v, blended from the four pixels around it, into texel. */
function sample({ width: w, height: h, pixels }, u, v) {
  const x = (u - Math.floor(u)) * w - 0.5, y = (v - Math.floor(v)) * h - 0.5;
  const x0 = Math.floor(x), y0 = Math.floor(y), fx = x - x0, fy = y - y0;
  let red = 0, green = 0, blue = 0, alpha = 0;
  for (let i = 0; i < 4; i++) {
    const share = (i & 1 ? fx : 1 - fx) * (i & 2 ? fy : 1 - fy);
    const p = (((y0 + (i >> 1) + h) % h) * w + ((x0 + (i & 1) + w) % w)) * 4;
    const a = share * pixels[p + 3];
    red += a * pixels[p]; green += a * pixels[p + 1]; blue += a * pixels[p + 2]; alpha += a;
  }
  texel[0] = red / (alpha || 1); texel[1] = green / (alpha || 1); texel[2] = blue / (alpha || 1); texel[3] = alpha;
}

const glow = [0, 0, 0, 0];
/** A light map's shadow and color at u, v: 8 by 8, of which the outer ring repeats the neighbors. */
function light(number, u, v) {
  const x = 0.5 + u * 6, y = 0.5 + v * 6, x0 = Math.floor(x), y0 = Math.floor(y), fx = x - x0, fy = y - y0;
  glow.fill(0);
  for (let i = 0; i < 4; i++) {
    const share = (i & 1 ? fx : 1 - fx) * (i & 2 ? fy : 1 - fy);
    const p = (y0 + (i >> 1)) * 8 + x0 + (i & 1), start = number * 256;
    glow[3] += share * lights[start + p] / 255;
    for (let c = 0; c < 3; c++) glow[c] += share * lights[start + 64 + p * 3 + c];
  }
}

function draw(t) {
  const texture = textures[triangles[t]], lit = triangles[t + 1], both = triangles[t + 2];
  const corners = [0, 1, 2].map((i) => {
    const c = t + 3 + i * 10;
    return [...project(triangles[c], triangles[c + 1], triangles[c + 2]), c];
  });
  const [a, b, c] = corners;
  const area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
  if (!area || (!both && area < 0) || corners.some((p) => p[2] <= 0)) return;
  const left = Math.max(0, Math.ceil(Math.min(a[0], b[0], c[0]) - 0.5));
  const right = Math.min(width - 1, Math.floor(Math.max(a[0], b[0], c[0]) - 0.5));
  const top = Math.max(0, Math.ceil(Math.min(a[1], b[1], c[1]) - 0.5));
  const bottom = Math.min(height - 1, Math.floor(Math.max(a[1], b[1], c[1]) - 0.5));
  for (let y = top; y <= bottom; y++) {
    for (let x = left; x <= right; x++) {
      const px = x + 0.5, py = y + 0.5;
      const wa = ((b[0] - px) * (c[1] - py) - (b[1] - py) * (c[0] - px)) / area;
      const wb = ((c[0] - px) * (a[1] - py) - (c[1] - py) * (a[0] - px)) / area;
      const wc = 1 - wa - wb;
      if (wa < 0 || wb < 0 || wc < 0) continue;
      const far = wa * a[2] + wb * b[2] + wc * c[2], spot = y * width + x;
      if (far <= depth[spot]) continue;
      const sa = wa * a[2] / far, sb = wb * b[2] / far, sc = wc * c[2] / far;
      const value = (i) => sa * triangles[a[3] + i] + sb * triangles[b[3] + i] + sc * triangles[c[3] + i];
      sample(texture, value(3), value(4));
      if (texel[3] < 128) continue;
      if (lit === -2) {
        for (let i = 0; i < 3; i++) color[spot * 3 + i] = color[spot * 3 + i] * 0.45 + texel[i] * 0.55;
        continue;
      }
      depth[spot] = far;
      if (lit >= 0) light(lit, value(5), value(6));
      for (let i = 0; i < 3; i++) {
        color[spot * 3 + i] = Math.min(255, texel[i] * value(7 + i) * (lit >= 0 ? glow[3] : 1) + (lit >= 0 ? glow[i] : 0));
      }
    }
  }
}

for (const water of [false, true]) {
  for (let t = 0; t < triangles.length; t += TRIANGLE) if ((triangles[t + 1] === -2) === water) draw(t);
}

const feet = scene.sprites.map(([number, x, y, z, unit, footX, footY]) => {
  const { width: w, height: h, pixels } = textures[number];
  const [middle, ground, far] = project(x, y, z);
  const size = unit * scene.lens * SMOOTH * far, nearer = 1 / (1 / far - 12);      // in front of what it stands on
  const left = middle - footX * size, top = ground - footY * size;
  for (let py = Math.max(0, Math.round(top)); py < Math.min(height, top + h * size); py++) {
    for (let px = Math.max(0, Math.round(left)); px < Math.min(width, left + w * size); px++) {
      const p = (Math.min(h - 1, Math.max(0, Math.floor((py - top) / size))) * w
        + Math.min(w - 1, Math.max(0, Math.floor((px - left) / size)))) * 4;
      const spot = py * width + px, cover = pixels[p + 3] / 255;
      if (!cover || nearer <= depth[spot]) continue;
      if (cover > 0.5) depth[spot] = nearer;
      for (let i = 0; i < 3; i++) color[spot * 3 + i] += (pixels[p + i] - color[spot * 3 + i]) * cover;
    }
  }
  return [middle / SMOOTH, ground / SMOOTH];
});

const [w, h] = scene.size, picture = new Uint8Array(w * h * 3);
for (let y = 0; y < h; y++) {
  for (let x = 0; x < w; x++) {
    for (let i = 0; i < 3; i++) {
      let sum = 0;
      for (let s = 0; s < SMOOTH * SMOOTH; s++) {
        sum += color[((y * SMOOTH + Math.floor(s / SMOOTH)) * width + x * SMOOTH + s % SMOOTH) * 3 + i];
      }
      picture[(y * w + x) * 3 + i] = sum / (SMOOTH * SMOOTH);
    }
  }
}
writeFileSync(`${folder}/picture`, picture);
console.log(JSON.stringify(feet));
