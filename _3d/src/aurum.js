// "Aurum": one field of gold particles that reassembles into a new form for every section.
// The LMG mark (sampled from the real logo), a peptide helix, a cell, a heart, a badge, the U.S.
// with Denver lit, and page-specific forms. Morphs flow through a swirl; the pointer parts the field.
import {
  WebGLRenderer, Scene, PerspectiveCamera, BufferGeometry, BufferAttribute, Points, ShaderMaterial,
  AdditiveBlending, Color, MathUtils, Group
} from 'three';
import US from './usmap.json';

const { clamp, lerp, damp } = MathUtils;
const SHAPES = ['logo', 'nebula', 'helix', 'cell', 'heart', 'star', 'usmap', 'torus', 'knot', 'rings', 'lattice', 'links', 'hex', 'dial', 'orbits', 'shield', 'dumbbell'];

// ---------- shape generators: fill a Float32Array(n*3) ----------
const R = Math.random;
const gauss = () => (R() + R() + R() - 1.5) / 1.5;
function fill(n, f) { const a = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const p = f(i, n); a[i * 3] = p[0]; a[i * 3 + 1] = p[1]; a[i * 3 + 2] = p[2]; } return a; }
function inPoly(x, y, poly) { let c = false; for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) { const [xi, yi] = poly[i], [xj, yj] = poly[j]; if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) c = !c; } return c; }
function polyFill(n, poly, depth = 0.25, edge = 0.35) {
  let minx = 1e9, maxx = -1e9, miny = 1e9, maxy = -1e9; poly.forEach(([x, y]) => { minx = Math.min(minx, x); maxx = Math.max(maxx, x); miny = Math.min(miny, y); maxy = Math.max(maxy, y); });
  return fill(n, (i) => {
    if (R() < edge) { const k = (R() * poly.length) | 0, a = poly[k], b = poly[(k + 1) % poly.length], t = R(); return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, gauss() * depth * 0.4]; }
    for (let g = 0; g < 60; g++) { const x = minx + R() * (maxx - minx), y = miny + R() * (maxy - miny); if (inPoly(x, y, poly)) return [x, y, gauss() * depth]; }
    return [0, 0, 0];
  });
}
const curve = (n, f, thick = 0.06) => fill(n, () => { const t = R(), p = f(t); return [p[0] + gauss() * thick, p[1] + gauss() * thick, p[2] + gauss() * thick]; });

function gen(name, n, img) {
  switch (name) {
    case 'logo': {
      if (!img) return gen('nebula', n);
      const { data, w, h } = img, pts = [];
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const a = data[(y * w + x) * 4 + 3], l = data[(y * w + x) * 4]; if (a > 120 && l > 60) pts.push(x, y); }
      const s = 4.6 / Math.max(w, h);
      return fill(n, () => { const k = ((R() * pts.length / 2) | 0) * 2; return [(pts[k] - w / 2 + R() - 0.5) * s, -(pts[k + 1] - h / 2 + R() - 0.5) * s, gauss() * 0.16]; });
    }
    case 'nebula': return fill(n, () => { const r = Math.pow(R(), 0.55) * 3.6, arm = (R() * 3 | 0) * (Math.PI * 2 / 3), a = arm + r * 1.15 + gauss() * 0.35; return [Math.cos(a) * r, gauss() * 0.22 * (1.4 - r / 3.6), Math.sin(a) * r]; });
    case 'helix': return fill(n, (i) => {
      const t = R(), y = (t - 0.5) * 6.4, a = t * Math.PI * 6;
      if (R() < 0.22) { const s = R(), k = Math.round(t * 34) / 34, aa = k * Math.PI * 6, yy = (k - 0.5) * 6.4; const x1 = Math.cos(aa) * 1.1, z1 = Math.sin(aa) * 1.1; return [x1 + (-2 * x1) * s, yy, z1 + (-2 * z1) * s]; }
      const s = R() < 0.5 ? 0 : Math.PI; return [Math.cos(a + s) * 1.1 + gauss() * 0.06, y + gauss() * 0.05, Math.sin(a + s) * 1.1 + gauss() * 0.06];
    });
    case 'cell': return fill(n, () => {
      const u = R(), v = R(), th = u * Math.PI * 2, ph = Math.acos(2 * v - 1);
      const r = R() < 0.6 ? 2.2 + gauss() * 0.05 : R() < 0.6 ? 0.75 + gauss() * 0.06 : 0.9 + R() * 1.2;
      return [Math.sin(ph) * Math.cos(th) * r, Math.cos(ph) * r * 0.92, Math.sin(ph) * Math.sin(th) * r];
    });
    case 'heart': return fill(n, () => {
      const t = R() * Math.PI * 2, s = R() < 0.55 ? 1 : Math.sqrt(R());
      const x = 16 * Math.pow(Math.sin(t), 3), y = 13 * Math.cos(t) - 5 * Math.cos(2 * t) - 2 * Math.cos(3 * t) - Math.cos(4 * t);
      return [x * 0.13 * s, (y * 0.13 + 0.4) * s, gauss() * 0.5 * (1 - Math.abs(x) / 18) * s];
    });
    case 'star': { const p = []; for (let i = 0; i < 14; i++) { const r = i % 2 ? 1.15 : 2.4, a = i / 14 * Math.PI * 2 + Math.PI / 2; p.push([Math.cos(a) * r, Math.sin(a) * r]); } return polyFill(n, p, 0.3); }
    case 'usmap': {
      const P = US.p, m = P.length / 2, dn = US.d;
      return fill(n, () => { if (R() < 0.08) { const r = Math.abs(gauss()) * 0.06; const a = R() * 6.283; return [(dn[0] + Math.cos(a) * r) * 3.1, (dn[1] + Math.sin(a) * r) * 3.1, gauss() * 0.2]; } const k = ((R() * m) | 0) * 2; return [(P[k] + (R() - 0.5) * 0.006) * 3.1, (P[k + 1] + (R() - 0.5) * 0.006) * 3.1, gauss() * 0.06]; });
    }
    case 'torus': return fill(n, () => { const u = R() * 6.283, v = R() * 6.283, r = 0.7 + gauss() * 0.04; return [(2 + r * Math.cos(v)) * Math.cos(u), r * Math.sin(v) * 1.0, (2 + r * Math.cos(v)) * Math.sin(u)]; });
    case 'knot': return curve(n, (t) => { const a = t * Math.PI * 2, p = 2, q = 3, r = Math.cos(q * a) + 2; return [r * Math.cos(p * a) * 0.85, r * Math.sin(p * a) * 0.85, -Math.sin(q * a) * 0.85]; }, 0.16);
    case 'rings': return fill(n, () => { const k = (R() * 3) | 0, a = R() * 6.283, r = [1.4, 2.0, 2.6][k]; return [Math.cos(a) * r + gauss() * 0.05, (k - 1) * 1.1 + gauss() * 0.05, Math.sin(a) * r + gauss() * 0.05]; });
    case 'lattice': return fill(n, () => { const L = [5, 7, 7, 5], l = (R() * 4) | 0, k = (R() * L[l]) | 0; if (R() < 0.5) return [(l - 1.5) * 1.5 + gauss() * 0.08, (k - (L[l] - 1) / 2) * 0.62 + gauss() * 0.08, gauss() * 0.08]; const l2 = Math.min(3, l + 1), k2 = (R() * L[l2]) | 0, t = R(); const a = [(l - 1.5) * 1.5, (k - (L[l] - 1) / 2) * 0.62], b = [(l2 - 1.5) * 1.5, (k2 - (L[l2] - 1) / 2) * 0.62]; return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, gauss() * 0.03]; });
    case 'links': return fill(n, () => { const s = R() < 0.5 ? -1 : 1, a = R() * 6.283, v = R() * 6.283, r = 0.22; const x = (1.15 + r * Math.cos(v)) * Math.cos(a), y = (1.5 + r * Math.cos(v)) * Math.sin(a), z = r * Math.sin(v); return s < 0 ? [x - 0.75, y, z] : [z + 0.75, y, x]; });
    case 'hex': { const pts = []; const ring = (cx, cy, s, k) => { for (let i = 0; i < k; i++) { const a = i / k * 6.283 + Math.PI / 6, b = (i + 1) / k * 6.283 + Math.PI / 6; pts.push([[cx + Math.cos(a) * s, cy + Math.sin(a) * s], [cx + Math.cos(b) * s, cy + Math.sin(b) * s]]); } };
      ring(-2.1, -0.45, 0.8, 6); ring(-0.7, 0.35, 0.8, 6); ring(0.7, -0.45, 0.8, 6); ring(1.95, 0.25, 0.72, 5);
      return fill(n, () => { const e = pts[(R() * pts.length) | 0], t = R(); return [e[0][0] + (e[1][0] - e[0][0]) * t + gauss() * 0.05, e[0][1] + (e[1][1] - e[0][1]) * t + gauss() * 0.05, gauss() * 0.12]; }); }
    case 'dial': return fill(n, () => { const k = R(); if (k < 0.45) { const a = ((R() * 60) | 0) / 60 * 6.283, r = 2.1 + R() * 0.3; return [Math.cos(a) * r, Math.sin(a) * r, gauss() * 0.04]; } if (k < 0.8) { const a = R() * 6.283, r = [1.2, 1.6][(R() * 2) | 0]; return [Math.cos(a) * r + gauss() * 0.03, Math.sin(a) * r + gauss() * 0.03, gauss() * 0.04]; } const t = R(); return [Math.cos(0.9) * t * 1.7 + gauss() * 0.04, Math.sin(0.9) * t * 1.7 + gauss() * 0.04, 0.1]; });
    case 'orbits': return fill(n, () => { if (R() < 0.2) { const u = R() * 6.283, v = Math.acos(2 * R() - 1), r = 0.55 * Math.cbrt(R()); return [Math.sin(v) * Math.cos(u) * r, Math.cos(v) * r, Math.sin(v) * Math.sin(u) * r]; } const k = (R() * 3) | 0, a = R() * 6.283, x = Math.cos(a) * 2.4, y = Math.sin(a) * 0.9, rot = k * 1.047; return [x * Math.cos(rot) - y * Math.sin(rot) + gauss() * 0.04, x * Math.sin(rot) + y * Math.cos(rot) + gauss() * 0.04, gauss() * 0.06]; });
    case 'shield': { const p = []; for (let i = 0; i <= 40; i++) { const t = i / 40; p.push([-1.9 + t * 3.8, 2.1 - Math.sin(t * Math.PI) * 0.3]); } for (let i = 1; i < 40; i++) { const t = i / 40, a = Math.PI * t; p.push([1.9 * Math.cos(a), -0.2 - Math.sin(a) * 2.3 * (0.6 + 0.4 * Math.sin(a))]); } return polyFill(n, p, 0.25); }
    case 'dumbbell': return fill(n, () => { const k = R(); if (k < 0.2) return [(R() - 0.5) * 4.4, gauss() * 0.06, gauss() * 0.06]; const s = R() < 0.5 ? -1 : 1, a = R() * 6.283, r = 0.6 + R() * 0.55, x = s * (1.45 + R() * 0.7); return [x, Math.cos(a) * r, Math.sin(a) * r]; });
    default: return gen('nebula', n);
  }
}

async function loadLogo(url) {
  try {
    const im = new Image(); im.decoding = 'async'; im.src = url; await im.decode();
    const w = 160, h = Math.round(160 * im.naturalHeight / im.naturalWidth), c = document.createElement('canvas'); c.width = w; c.height = h;
    const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0, w, h);
    return { data: g.getImageData(0, 0, w, h).data, w, h };
  } catch (e) { return null; }
}

export async function start(stage, opt = {}) {
  const mobile = !!opt.mobile, html = document.documentElement;
  let dpr = Math.min(window.devicePixelRatio || 1, mobile ? 1.5 : 1.75);
  const N = mobile ? 9000 : 26000;

  // which shapes this page uses, in order of its sections
  const secs = [].slice.call(document.querySelectorAll('[data-shape]'));
  const names = []; secs.forEach((s) => { const k = s.getAttribute('data-shape'); if (SHAPES.includes(k) && !names.includes(k)) names.push(k); });
  if (!names.length) names.push('nebula');
  if (names.length > 7) names.length = 7;
  const secIdx = secs.map((s) => Math.max(0, names.indexOf(s.getAttribute('data-shape'))));
  const img = names.includes('logo') ? await loadLogo(opt.logo) : null;

  const renderer = new WebGLRenderer({ antialias: false, alpha: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(dpr); renderer.setClearColor(0x000000, 0);
  stage.appendChild(renderer.domElement);
  const scene = new Scene(), camera = new PerspectiveCamera(mobile ? 56 : 42, 1, 0.1, 100);
  camera.position.set(0, 0, 10);

  const geo = new BufferGeometry();
  geo.setAttribute('position', new BufferAttribute(new Float32Array(N * 3), 3));
  for (let i = 0; i < 7; i++) geo.setAttribute('aS' + i, new BufferAttribute(gen(names[Math.min(i, names.length - 1)], N, img), 3));
  const rnd = new Float32Array(N * 4); for (let i = 0; i < rnd.length; i++) rnd[i] = Math.random();
  geo.setAttribute('aR', new BufferAttribute(rnd, 4));
  geo.boundingSphere = null;

  const mat = new ShaderMaterial({
    transparent: true, depthWrite: false, blending: AdditiveBlending,
    uniforms: {
      uA: { value: 0 }, uB: { value: 0 }, uM: { value: 0 }, uT: { value: 0 }, uPx: { value: dpr }, uSize: { value: mobile ? 2.6 : 2.4 },
      uMouse: { value: new Float32Array([0, 0, 0]) }, uMouseOn: { value: 0 }, uVel: { value: 0 }, uBurst: { value: 0 },
      uC1: { value: new Color('#8E6A2C') }, uC2: { value: new Color('#D6B06A') }, uC3: { value: new Color('#FFF1CF') }
    },
    vertexShader: `
      attribute vec3 aS0,aS1,aS2,aS3,aS4,aS5,aS6; attribute vec4 aR;
      uniform float uA,uB,uM,uT,uPx,uSize,uMouseOn,uVel,uBurst; uniform vec3 uMouse;
      varying float vA; varying float vT;
      vec3 S(float i){ if(i<.5)return aS0; if(i<1.5)return aS1; if(i<2.5)return aS2; if(i<3.5)return aS3; if(i<4.5)return aS4; if(i<5.5)return aS5; return aS6; }
      void main(){
        vec3 a=S(uA), b=S(uB);
        float m=clamp(uM*1.5-aR.x*.5,0.,1.); m=m*m*(3.-2.*m);
        vec3 p=mix(a,b,m);
        float sw=sin(m*3.14159)+uBurst;
        vec3 f=vec3(sin(p.y*1.3+uT*.8+aR.y*6.28),sin(p.z*1.5+uT*.7+aR.z*6.28),sin(p.x*1.1+uT*.9+aR.w*6.28));
        p+=f*(.9*sw)+normalize(p+.001)*sw*.6*aR.y;
        p+=vec3(sin(uT*.6+aR.y*40.),cos(uT*.5+aR.z*40.),sin(uT*.4+aR.w*40.))*.03;
        vec4 wp=modelMatrix*vec4(p,1.);
        vec3 d=wp.xyz-uMouse; float r=length(d.xy);
        wp.xyz+=vec3(normalize(d.xy+.0001),.6)*uMouseOn*.9*exp(-r*r*1.6);
        vec4 mv=viewMatrix*wp; gl_Position=projectionMatrix*mv;
        float tw=.55+.45*sin(uT*(1.2+aR.z*2.)+aR.w*50.);
        gl_PointSize=uSize*(.5+aR.x*1.1)*(1.+abs(uVel)*.8)*uPx*(9./-mv.z);
        vA=tw*(.55+.45*aR.y); vT=aR.z;
      }`,
    fragmentShader: `
      uniform vec3 uC1,uC2,uC3; varying float vA; varying float vT;
      void main(){ vec2 c=gl_PointCoord-.5; float d=length(c); float a=smoothstep(.5,0.,d); a*=a;
        vec3 col=vT<.5?mix(uC1,uC2,vT*2.):mix(uC2,uC3,(vT-.5)*2.);
        gl_FragColor=vec4(col,a*vA); }`
  });
  const pts = new Points(geo, mat); pts.frustumCulled = false;
  const rig = new Group(); rig.add(pts); scene.add(rig);

  // ---------- state ----------
  let cur = 0, next = 0, m = 1, t = 0, vel = 0, lastY = scrollY, burst = 0;
  const mouse = { x: 0, y: 0, tx: 0, ty: 0, on: 0, ton: 0 };
  const off = { x: 0, y: 0, tx: 0, ty: 0, s: 1, ts: 1 };
  addEventListener('pointermove', (e) => { mouse.tx = e.clientX / innerWidth * 2 - 1; mouse.ty = -(e.clientY / innerHeight) * 2 + 1; mouse.ton = 1; }, { passive: true });
  document.documentElement.addEventListener('pointerleave', () => { mouse.ton = 0; });
  addEventListener('pointerdown', (e) => { if (!(e.target.closest && e.target.closest('a,button,input,select,textarea,label,summary,video'))) burst = 1.4; }, { passive: true });

  function active() {
    const mid = innerHeight * 0.5; let k = 0;
    for (let i = 0; i < secs.length; i++) { const r = secs[i].getBoundingClientRect(); if (r.top < mid) k = i; }
    return k;
  }
  function placeFor(sec) {
    // keep the form where the section has room: right on wide screens, centered behind on phones
    const wide = innerWidth > 980;
    const home = sec && sec.classList.contains('hero');
    if (!wide) return [0, home ? 1.4 : 0.6, 0.6];
    const cs = sec ? getComputedStyle(sec) : null;
    return [home ? 3.5 : 3.2, home ? 0.15 : 0, home ? 1.2 : 0.95];
  }

  function resize() { camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); renderer.setSize(innerWidth, innerHeight, false); }
  addEventListener('resize', resize); resize();

  let last = performance.now(), running = true, frames = 0, slow = 0, shown = false;
  function frame(now) {
    if (!running) return;
    const dt = Math.min(0.05, (now - last) / 1000); last = now; t += dt; frames++;
    if (frames > 30 && frames < 220) { if (dt > 1 / 36) slow++; if (frames === 219 && slow > 100) degrade(); }

    const si = active(), want = secIdx[si] || 0;
    if (want !== next && m > 0.55) { cur = next; next = want; m = 0; }
    m = Math.min(1, m + dt * 0.55);
    mat.uniforms.uA.value = cur; mat.uniforms.uB.value = next; mat.uniforms.uM.value = m;

    const [px, py, ps] = placeFor(secs[si]); off.tx = px; off.ty = py; off.ts = ps;
    off.x = damp(off.x, off.tx, 2.2, dt); off.y = damp(off.y, off.ty, 2.2, dt); off.s = damp(off.s, off.ts, 2.2, dt);

    const y = scrollY; vel = lerp(vel, clamp((y - lastY) / Math.max(dt, 1e-3) / 2200, -1.5, 1.5), 0.1); lastY = y;
    mouse.x = damp(mouse.x, mouse.tx, 5, dt); mouse.y = damp(mouse.y, mouse.ty, 5, dt); mouse.on = damp(mouse.on, mouse.ton, 3, dt);
    burst = Math.max(0, burst - dt * 1.2);

    rig.position.set(off.x, off.y, 0); rig.scale.setScalar(off.s);
    const flat = ['usmap', 'logo', 'star', 'shield', 'hex', 'dial'].includes(names[next]);
    rig.rotation.y = damp(rig.rotation.y, (flat ? Math.sin(t * 0.25) * 0.28 : t * 0.16) + mouse.x * 0.35, 3, dt);
    rig.rotation.x = damp(rig.rotation.x, -mouse.y * 0.18 + (flat ? 0 : Math.sin(t * 0.2) * 0.15) + vel * 0.25, 3, dt);
    camera.position.set(mouse.x * 0.35, mouse.y * 0.25, 10 - Math.min(1.2, Math.abs(vel) * 0.8));
    camera.lookAt(off.x * 0.25, 0, 0);

    // pointer in world space on the z=0 plane
    const h = Math.tan(camera.fov * Math.PI / 360) * camera.position.z;
    mat.uniforms.uMouse.value.set([mouse.x * h * camera.aspect, mouse.y * h, 0]);
    mat.uniforms.uMouseOn.value = mouse.on; mat.uniforms.uT.value = t; mat.uniforms.uVel.value = vel; mat.uniforms.uBurst.value = burst;

    renderer.render(scene, camera);
    if (!shown) { shown = true; stage.classList.add('live'); }
    requestAnimationFrame(frame);
  }
  function degrade() {
    if (dpr > 1) { dpr = 1; renderer.setPixelRatio(dpr); mat.uniforms.uPx.value = dpr; resize(); frames = 0; slow = 0; return; }
    running = false; stage.classList.remove('live'); html.classList.remove('v4-3d'); html.classList.add('v4-static');
  }
  document.addEventListener('visibilitychange', () => { if (document.hidden) running = false; else if (!running && html.classList.contains('v4-3d')) { running = true; last = performance.now(); requestAnimationFrame(frame); } });
  requestAnimationFrame(frame);

  window.__lmg3d = {
    state() { return { names, secIdx, cur, next, m, active: active() }; },
    renderAt(sec) { running = true; t = sec; m = 1; const w = secIdx[active()] || 0; cur = next = w; off.x = off.tx; off.y = off.ty; off.s = off.ts; last = performance.now(); frame(last); running = false; },
    settle() { const w = secIdx[active()] || 0; cur = next = w; m = 1; const [px, py, ps] = placeFor(secs[active()]); off.x = px; off.y = py; off.s = ps; },
    resume() { running = true; last = performance.now(); requestAnimationFrame(frame); }
  };
}
