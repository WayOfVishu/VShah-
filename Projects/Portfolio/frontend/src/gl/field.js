/**
 * The contour map behind the hero.
 *
 * Domain-warped fBm drawn as a topographic sheet: thin contours, with every
 * fifth one heavier, the way a survey map marks its index lines.
 *
 * Hand-rolled WebGL2: one fullscreen triangle, one fragment shader, no vertex
 * buffer (the triangle comes from gl_VertexID). The canvas is transparent, so
 * the page colour stays in CSS and a missing WebGL2 just means no lines. The
 * line colour is the canvas's own CSS `color`, so it follows the theme.
 *
 * The terrain settles for a few seconds on load, then the loop ends. After
 * that it only redraws when the size changes. prefers-reduced-motion skips
 * straight to the settled frame.
 */

const SETTLE_MS = 3500;

const VERT = `#version 300 es
void main() {
  vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2);
  gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0);
}`;

const FRAG = `#version 300 es
precision highp float;
out vec4 fragColor;

uniform float uScale;   // CSS px per device px, so lines keep one size everywhere
uniform float uTime;
uniform vec3 uInk;

// Integer maths on purpose. Neighbouring cells must get the same value for the
// corner they share, and float hashes can round differently on either side,
// which cuts every contour along the cell edge.
float hash(vec2 p) {
  uvec2 q = uvec2(ivec2(p)) * uvec2(1597334673u, 3812015801u);
  return float((q.x ^ q.y) * 1597334673u) / 4294967295.0;
}

float noise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  vec2 u = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
  return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), u.x),
             mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x), u.y);
}

// Three octaves: enough to look surveyed, few enough to keep lines smooth.
float fbm(vec2 p) {
  float v = 0.0, amp = 0.5;
  for (int i = 0; i < 3; i++) { v += amp * noise(p); p *= 2.02; amp *= 0.42; }
  return v;
}

void main() {
  vec2 p = gl_FragCoord.xy * uScale / 420.0;
  vec2 q = vec2(fbm(p + uTime), fbm(p + vec2(5.2, 1.3) - uTime));
  float h = fbm(p + 0.9 * q) * 22.0;

  float d = abs(fract(h - 0.5) - 0.5) / max(fwidth(h), 1e-5);   // px to nearest contour
  bool index = mod(floor(h + 0.5), 5.0) == 0.0;
  float line = 1.0 - smoothstep(index ? 0.7 : 0.2, index ? 1.7 : 1.2, d);

  float a = line * (index ? 0.42 : 0.22);
  fragColor = vec4(uInk * a, a);              // premultiplied
}`;

function compile(gl, type, src) {
  const shader = gl.createShader(type);
  gl.shaderSource(shader, src);
  gl.compileShader(shader);
  return shader;
}

/** Returns a function that repaints, for when the theme changes. */
export function initField(canvas) {
  const gl = canvas.getContext('webgl2', { antialias: false, depth: false, powerPreference: 'low-power' });
  if (!gl) return;

  const prog = gl.createProgram();
  gl.attachShader(prog, compile(gl, gl.VERTEX_SHADER, VERT));
  gl.attachShader(prog, compile(gl, gl.FRAGMENT_SHADER, FRAG));
  gl.linkProgram(prog);
  if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) {
    console.warn('[field]', gl.getProgramInfoLog(prog));
    return;
  }
  gl.useProgram(prog);
  const uScale = gl.getUniformLocation(prog, 'uScale');
  const uTime = gl.getUniformLocation(prog, 'uTime');
  const uInk = gl.getUniformLocation(prog, 'uInk');

  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const start = performance.now();

  /** Resizing clears a canvas, so size and paint always happen together. */
  function draw() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = Math.max(1, Math.round(canvas.clientWidth * dpr));
    const h = Math.max(1, Math.round(canvas.clientHeight * dpr));
    if (canvas.width !== w || canvas.height !== h) {
      canvas.width = w;
      canvas.height = h;
      gl.viewport(0, 0, w, h);
    }
    const t = reduced ? 1 : Math.min((performance.now() - start) / SETTLE_MS, 1);
    const [r, g, b] = getComputedStyle(canvas).color.match(/[\d.]+/g).map((c) => c / 255);
    gl.uniform3f(uInk, r, g, b);
    gl.uniform1f(uScale, 1 / dpr);
    gl.uniform1f(uTime, -0.35 * (1 - t) ** 3);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    return t < 1;
  }

  const settle = () => draw() && requestAnimationFrame(settle);
  settle();
  new ResizeObserver(draw).observe(canvas);
  return draw;
}
