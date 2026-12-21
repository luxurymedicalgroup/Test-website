// Page-themed 3D centerpieces. Each builder returns { g, update(t, dt, focus, vel), burst?() }.
// focus goes 0 -> 1 as the visitor scrolls past the hero; burst() runs on a click in empty space.
import {
  Group, Object3D, Vector3, Quaternion, Color, Mesh, InstancedMesh, LineSegments, Line, Points,
  SphereGeometry, CylinderGeometry, IcosahedronGeometry, OctahedronGeometry, TorusGeometry,
  BoxGeometry, LatheGeometry, ExtrudeGeometry, Shape, Vector2, BufferGeometry, BufferAttribute,
  EdgesGeometry, WireframeGeometry, QuadraticBezierCurve3, LineBasicMaterial, MeshPhysicalMaterial,
  AdditiveBlending, MathUtils
} from 'three';

const { clamp, lerp } = MathUtils;
const o = new Object3D(), up = new Vector3(0, 1, 0), va = new Vector3(), vb = new Vector3();

// thin cylinder between two points (instanced)
function bond(mesh, i, a, b, r = 1) {
  o.position.lerpVectors(a, b, 0.5);
  o.quaternion.setFromUnitVectors(up, vb.copy(b).sub(a).normalize());
  o.scale.set(r, a.distanceTo(b), r); o.updateMatrix(); mesh.setMatrixAt(i, o.matrix);
}
function put(mesh, i, p, s = 1, rot) {
  o.position.copy(p); o.quaternion.identity(); if (rot) o.rotation.set(rot.x, rot.y, rot.z); o.scale.setScalar(s); o.updateMatrix(); mesh.setMatrixAt(i, o.matrix);
}
// metal shader with a vertex-shader hook (cheap per-frame deformation on the GPU)
function shaderMat(base, uniforms, head, body) {
  const m = base.clone();
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, uniforms);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\n' + head)
      .replace('#include <begin_vertex>', '#include <begin_vertex>\n' + body);
  };
  return m;
}

// ---- Weight loss: liquid-gold form that slims and settles as you scroll, with a tightening measure ring
function metabolic(M, mobile) {
  const g = new Group();
  const u = { uT: { value: 0 }, uF: { value: 0 } };
  const blob = new Mesh(new IcosahedronGeometry(1.35, mobile ? 20 : 40), shaderMat(M.gold, u,
    'uniform float uT,uF;',
    `float n=sin(position.x*2.1+uT*1.1)*sin(position.y*2.4+uT*1.3)*sin(position.z*1.9+uT*.9);
     n+=.5*sin(position.y*4.+uT*2.);
     transformed+=normal*n*.22*(1.-uF*.7);
     transformed.xz*=1.-uF*.28; transformed.y*=1.+uF*.12;`));
  const rings = [0, 1, 2].map((i) => { const r = new Mesh(new TorusGeometry(1.9 + i * 0.12, 0.014, 6, 140), M.goldBright); r.rotation.x = Math.PI / 2; g.add(r); return r; });
  const ticks = new InstancedMesh(new BoxGeometry(0.012, 0.12, 0.012), M.goldBright, 72);
  g.add(blob, ticks);
  return { g, update(t, dt, f) {
    u.uT.value = t; u.uF.value = lerp(u.uF.value, f, 0.06);
    blob.rotation.y = t * 0.25;
    const shrink = 1 - u.uF.value * 0.25;
    rings.forEach((r, i) => { r.scale.setScalar(shrink + Math.sin(t * 1.4 + i) * 0.015); r.position.y = (i - 1) * 0.5 * (1 - u.uF.value) + Math.sin(t + i) * 0.05; });
    for (let i = 0; i < 72; i++) { const a = (i / 72) * Math.PI * 2 + t * 0.3; va.set(Math.cos(a) * 2.25 * shrink, 0, Math.sin(a) * 2.25 * shrink); put(ticks, i, va, i % 6 ? 0.6 : 1.4); }
    ticks.instanceMatrix.needsUpdate = true;
  } };
}

// ---- Injury recovery: a shattered gem that heals itself as you scroll; click to break it again
function fracture(M, mobile, broken = false) {
  const geo = new IcosahedronGeometry(1.4, 1).toNonIndexed();
  const p = geo.attributes.position, n = p.count, off = new Float32Array(n * 3);
  for (let i = 0; i < n; i += 3) {
    va.set(0, 0, 0); for (let k = 0; k < 3; k++) va.add(new Vector3(p.getX(i + k), p.getY(i + k), p.getZ(i + k)));
    va.normalize().multiplyScalar(0.7 + Math.random() * 1.3).add(new Vector3(Math.random() - 0.5, Math.random() - 0.5, Math.random() - 0.5).multiplyScalar(0.6));
    for (let k = 0; k < 3; k++) off.set([va.x, va.y, va.z], (i + k) * 3);
  }
  geo.setAttribute('aOff', new BufferAttribute(off, 3));
  const u = { uS: { value: 1 }, uT: { value: 0 } };
  const m = shaderMat(M.gold, u, 'attribute vec3 aOff;uniform float uS,uT;',
    'transformed+=aOff*uS*(1.+.15*sin(uT*1.5+aOff.x*4.));');
  m.flatShading = true; m.side = 2;
  const shell = new Mesh(geo, m);
  const core = new Mesh(new IcosahedronGeometry(0.62, 2), M.goldBright);
  const glow = new Mesh(new SphereGeometry(0.9, 24, 16), new MeshPhysicalMaterial({ color: '#F3DFA6', transparent: true, opacity: 0.12, blending: AdditiveBlending, depthWrite: false }));
  const g = new Group(); g.add(shell, core, glow);
  let kick = 0;
  return { g, burst() { kick = 1; }, update(t, dt, f) {
    kick *= Math.exp(-dt * 0.9);
    const target = broken ? 0.9 : clamp(1 - f * 1.3, 0, 1) * 0.85 + 0.04;
    u.uS.value = lerp(u.uS.value, Math.max(target, kick), 0.05); u.uT.value = t;
    shell.rotation.set(t * 0.17, t * 0.23, 0);
    core.rotation.y = -t * 0.5; core.scale.setScalar(1 + Math.sin(t * 2.2) * 0.06);
    glow.scale.setScalar(1 + u.uS.value * 0.6 + Math.sin(t * 2.2) * 0.05);
  } };
}

// ---- Performance: an energy reactor; beads race the torus faster when you scroll
function reactor(M, mobile) {
  const g = new Group();
  const core = new Mesh(new SphereGeometry(0.55, 32, 24), M.goldBright);
  const torus = new Mesh(new TorusGeometry(1.5, 0.16, 24, 120), M.obsidian);
  const rings = [2.0, 2.3].map((r, i) => { const m = new Mesh(new TorusGeometry(r, 0.01, 6, 160), M.goldBright); g.add(m); return m; });
  const N = mobile ? 40 : 90, beads = new InstancedMesh(new SphereGeometry(0.05, 8, 6), M.goldBright, N);
  g.add(core, torus, beads);
  let speed = 1;
  return { g, burst() { speed = 6; }, update(t, dt, f, vel) {
    speed = lerp(speed, 1 + Math.abs(vel || 0) * 5, 0.04);
    torus.rotation.set(Math.PI / 2 + Math.sin(t * 0.4) * 0.3, t * 0.2, 0);
    rings[0].rotation.set(t * 0.7, t * 0.4, 0); rings[1].rotation.set(-t * 0.5, 0, t * 0.6);
    core.scale.setScalar(1 + Math.sin(t * 6 * speed) * 0.04);
    for (let i = 0; i < N; i++) {
      const a = (i / N) * Math.PI * 2 + t * 1.2 * speed, b = a * 3 + t * 2;
      va.set((1.5 + Math.cos(b) * 0.3) * Math.cos(a), Math.sin(b) * 0.3, (1.5 + Math.cos(b) * 0.3) * Math.sin(a)).applyEuler(torus.rotation);
      put(beads, i, va, 0.7 + 0.6 * Math.sin(i * 1.7 + t * 4));
    }
    beads.instanceMatrix.needsUpdate = true;
  } };
}

// ---- Memberships: five faceted gems, one per membership, rising in an arc; Gold is featured
function tiers(M, mobile) {
  const g = new Group();
  const silver = new MeshPhysicalMaterial({ color: '#C9CDD3', metalness: 1, roughness: 0.18, envMapIntensity: 1.4 });
  const plat = new MeshPhysicalMaterial({ color: '#ECEBE6', metalness: 1, roughness: 0.08, iridescence: 0.8, envMapIntensity: 1.6 });
  const mats = [M.obsidian, M.obsidian, silver, M.gold, plat];
  const gems = mats.map((m, i) => {
    const gem = new Mesh(new OctahedronGeometry(0.42 + i * 0.07, 0), m); gem.scale.y = 1.5;
    const ped = new Mesh(new CylinderGeometry(0.4, 0.46, 0.06, 40), M.goldBright);
    const halo = new Mesh(new TorusGeometry(0.62 + i * 0.07, 0.008, 6, 90), M.goldBright); halo.rotation.x = Math.PI / 2;
    const s = new Group(); s.add(gem, ped, halo); ped.position.y = -0.95 - i * 0.05; halo.position.y = ped.position.y + 0.06;
    const a = (i - 2) * 0.62; s.position.set(Math.sin(a) * 2.1, (i - 2) * 0.42, Math.cos(a) * 0.8 - 0.8);
    g.add(s); return { s, gem, halo };
  });
  return { g, burst() { gems.forEach((x, i) => { x.jump = 1 + i * 0.15; }); }, update(t, dt, f) {
    g.rotation.y = Math.sin(t * 0.25) * 0.35;
    gems.forEach((x, i) => {
      x.jump = (x.jump || 0) * Math.exp(-dt * 2);
      x.gem.rotation.y = t * (0.5 + i * 0.1);
      x.gem.position.y = Math.sin(t * 1.2 + i) * 0.08 + Math.sin(Math.min(1, x.jump) * Math.PI) * 0.8;
      const feat = i === 3 ? 1 + Math.sin(t * 2.4) * 0.06 : 1;
      x.halo.scale.setScalar(feat); x.halo.rotation.z = t;
    });
  } };
}

// ---- First responders: an extruded seven-point badge with a sweeping beacon
function badge(M, mobile) {
  const s = new Shape(), P = 7;
  for (let i = 0; i <= P * 2; i++) { const r = i % 2 ? 0.72 : 1.45, a = (i / (P * 2)) * Math.PI * 2 + Math.PI / 2; const x = Math.cos(a) * r, y = Math.sin(a) * r; i ? s.lineTo(x, y) : s.moveTo(x, y); }
  const star = new Mesh(new ExtrudeGeometry(s, { depth: 0.22, bevelEnabled: true, bevelThickness: 0.08, bevelSize: 0.06, bevelSegments: 3 }), M.gold);
  star.geometry.center();
  const disc = new Mesh(new CylinderGeometry(0.62, 0.62, 0.42, 48), M.obsidian); disc.rotation.x = Math.PI / 2;
  const rim = new Mesh(new TorusGeometry(0.62, 0.05, 12, 64), M.goldBright);
  const beam = new Mesh(new CylinderGeometry(0.02, 0.9, 5, 32, 1, true), new MeshPhysicalMaterial({ color: '#F3DFA6', transparent: true, opacity: 0.09, blending: AdditiveBlending, depthWrite: false, side: 2 }));
  beam.position.y = 0; beam.geometry.translate(0, 2.5, 0);
  const g = new Group(); g.add(star, disc, rim, beam);
  let spin = 0;
  return { g, burst() { spin = Math.PI * 2; }, update(t, dt) {
    spin *= Math.exp(-dt * 2.5);
    star.rotation.y = Math.sin(t * 0.5) * 0.5 + spin; disc.rotation.z = star.rotation.y; rim.rotation.y = star.rotation.y;
    beam.rotation.z = Math.sin(t * 0.9) * 1.2; beam.rotation.x = Math.cos(t * 0.7) * 0.4;
  } };
}

// ---- Peptides: an amino-acid chain that folds from a straight strand into a helix
function peptide(M, mobile) {
  const N = mobile ? 26 : 40, g = new Group();
  const back = new InstancedMesh(new SphereGeometry(0.14, 16, 12), M.gold, N);
  const side = new InstancedMesh(new IcosahedronGeometry(0.09, 0), M.obsidian, N);
  const bonds = new InstancedMesh(new CylinderGeometry(0.025, 0.025, 1, 6), M.goldBright, N * 2);
  g.add(back, side, bonds);
  const P = [], S = [];
  let fold = 0, kick = 0;
  return { g, burst() { kick = 1; }, update(t, dt, f) {
    kick *= Math.exp(-dt * 1.4);
    fold = lerp(fold, clamp(0.35 + 0.5 * Math.sin(t * 0.35) * 0.5 + f * 0.6 - kick, 0, 1), 0.05);
    for (let i = 0; i < N; i++) {
      const u = i / (N - 1), a = i * 1.75 + t * 0.4;
      const straight = new Vector3((u - 0.5) * 7, Math.sin(u * 9 + t) * 0.25, Math.cos(u * 7 + t * 0.8) * 0.25);
      const coil = new Vector3(Math.cos(a) * 0.75, (u - 0.5) * 4.6, Math.sin(a) * 0.75);
      const p = straight.lerp(coil, fold * fold * (3 - 2 * fold)); P[i] = p;
      const out = new Vector3(Math.cos(a), 0, Math.sin(a)).multiplyScalar(0.42).add(new Vector3(0, i % 2 ? 0.3 : -0.3, 0).multiplyScalar(1 - fold));
      S[i] = p.clone().add(out);
      put(back, i, p, 1 + 0.4 * Math.max(0, Math.sin(t * 2 - i * 0.4)) ** 6); put(side, i, S[i], 1, { x: t, y: i, z: 0 });
    }
    let b = 0; for (let i = 0; i < N; i++) { if (i < N - 1) bond(bonds, b++, P[i], P[i + 1]); bond(bonds, b++, P[i], S[i], 0.6); }
    bonds.count = b;
    back.instanceMatrix.needsUpdate = side.instanceMatrix.needsUpdate = bonds.instanceMatrix.needsUpdate = true;
  } };
}

// ---- Learn: a neural lattice; light runs through it layer by layer
function lattice(M, mobile) {
  const layers = [5, 7, 7, 5], g = new Group(), nodes = [];
  layers.forEach((n, l) => { for (let i = 0; i < n; i++) nodes.push({ l, p: new Vector3((l - 1.5) * 1.35, (i - (n - 1) / 2) * 0.55, Math.sin(i * 1.7 + l) * 0.5) }); });
  const mesh = new InstancedMesh(new SphereGeometry(0.11, 16, 12), M.gold, nodes.length);
  const pos = [];
  nodes.forEach((a) => nodes.forEach((b) => { if (b.l === a.l + 1 && Math.random() < 0.7) pos.push(a.p.x, a.p.y, a.p.z, b.p.x, b.p.y, b.p.z); }));
  const lg = new BufferGeometry(); lg.setAttribute('position', new BufferAttribute(new Float32Array(pos), 3));
  const lm = new LineBasicMaterial({ color: '#F3DFA6', transparent: true, opacity: 0.22, blending: AdditiveBlending, depthWrite: false });
  const lines = new LineSegments(lg, lm);
  const panes = [0, 1, 2].map((i) => { const m = new LineSegments(new EdgesGeometry(new BoxGeometry(1.1, 1.4, 0.02)), M.lineGold); m.position.set(-2.6 + i * 0.25, 0.9 - i * 0.6, -0.6 - i * 0.4); g.add(m); return m; });
  g.add(mesh, lines);
  let boost = 0;
  return { g, burst() { boost = 1; }, update(t, dt) {
    boost *= Math.exp(-dt * 1.5);
    const wave = (t * (0.9 + boost * 3)) % 5;
    nodes.forEach((n, i) => put(mesh, i, va.copy(n.p).add(vb.set(0, Math.sin(t + i) * 0.05, 0)), 1 + 0.7 * Math.max(0, 1 - Math.abs(wave - n.l - 0.5) * 1.6)));
    mesh.instanceMatrix.needsUpdate = true;
    lm.opacity = 0.18 + 0.12 * Math.sin(t * 2) + boost * 0.3;
    g.rotation.y = Math.sin(t * 0.3) * 0.5;
    panes.forEach((p, i) => { p.rotation.y = 0.5 + Math.sin(t * 0.5 + i) * 0.2; });
  } };
}

// ---- Locations: a wireframe globe, Denver pin and flight arcs to the rest of the country
function globe(M, mobile) {
  const g = new Group(), R = 1.6;
  const wire = new LineSegments(new WireframeGeometry(new SphereGeometry(R, 24, 16)), new LineBasicMaterial({ color: '#C9A45C', transparent: true, opacity: 0.16, depthWrite: false }));
  const core = new Mesh(new SphereGeometry(R * 0.97, 48, 32), M.obsidian);
  const ll = (lat, lon, r = R) => { const p = (90 - lat) * Math.PI / 180, th = (lon + 180) * Math.PI / 180; return new Vector3(-r * Math.sin(p) * Math.cos(th), r * Math.cos(p), r * Math.sin(p) * Math.sin(th)); };
  const den = ll(39.74, -104.99);
  const cities = [[40.7, -74], [34, -118.2], [41.9, -87.6], [29.8, -95.4], [25.8, -80.2], [47.6, -122.3], [33.4, -112], [39.2, -106.8], [38.8, -104.8], [40.6, -105.1], [61.2, -149.9], [21.3, -157.8]];
  const pins = new InstancedMesh(new SphereGeometry(0.035, 8, 6), M.goldBright, cities.length + 1);
  const arcs = new Group();
  cities.forEach((c, i) => {
    const e = ll(c[0], c[1]); put(pins, i, e);
    const mid = den.clone().add(e).multiplyScalar(0.5).normalize().multiplyScalar(R * (1.15 + den.distanceTo(e) * 0.25));
    const pts = new QuadraticBezierCurve3(den, mid, e).getPoints(40);
    const l = new Line(new BufferGeometry().setFromPoints(pts), new LineBasicMaterial({ color: '#F3DFA6', transparent: true, opacity: 0.5, blending: AdditiveBlending, depthWrite: false }));
    l.geometry.setDrawRange(0, 0); l.userData.d = i * 0.35; arcs.add(l);
  });
  put(pins, cities.length, den, 2.4);
  const ping = new Mesh(new TorusGeometry(0.08, 0.008, 6, 40), M.goldBright); ping.position.copy(den); ping.lookAt(den.clone().multiplyScalar(2));
  const spin = new Group(); spin.add(core, wire, pins, arcs, ping); g.add(spin);
  spin.rotation.set(0.35, 1.9, 0);
  let fast = 0;
  return { g, burst() { fast = 1; }, update(t, dt) {
    fast *= Math.exp(-dt * 1.2);
    spin.rotation.y += dt * (0.12 + fast * 2.5);
    arcs.children.forEach((l) => { const k = ((t * 0.35 + l.userData.d) % 2.2) / 1.2; l.geometry.setDrawRange(0, Math.floor(clamp(k, 0, 1) * 41)); l.material.opacity = k > 1 ? Math.max(0, 1 - (k - 1) * 1.2) * 0.5 : 0.5; });
    const k = (t * 0.8) % 1; ping.scale.setScalar(1 + k * 5); ping.material = M.goldBright;
  } };
}

// ---- About: three interlocked rings around one core (one team)
function team(M, mobile) {
  const g = new Group(), core = new Mesh(new IcosahedronGeometry(0.5, 3), M.goldBright);
  const rings = [M.gold, M.obsidian, M.gold].map((m, i) => { const r = new Mesh(new TorusGeometry(1.35, 0.11, 20, 120), m); r.rotation.set(i * 1.05, i * 0.6, 0); g.add(r); return r; });
  g.add(core); let k = 0;
  return { g, burst() { k = 1; }, update(t, dt) {
    k *= Math.exp(-dt * 1.5);
    rings.forEach((r, i) => { r.rotation.x += dt * (0.25 + i * 0.07 + k * 3); r.rotation.y += dt * (0.17 - i * 0.05); r.scale.setScalar(1 + k * 0.3 * Math.sin(t * 8 + i)); });
    core.scale.setScalar(1 + Math.sin(t * 1.8) * 0.05);
  } };
}

// ---- Partners: two chain links holding together
function links(M, mobile) {
  const g = new Group();
  const a = new Mesh(new TorusGeometry(1, 0.2, 24, 100), M.gold), b = new Mesh(new TorusGeometry(1, 0.2, 24, 100), M.obsidian);
  a.scale.set(1, 1.35, 1); b.scale.set(1, 1.35, 1); a.position.x = -0.62; b.position.x = 0.62; b.rotation.y = Math.PI / 2;
  const holder = new Group(); holder.add(a, b); g.add(holder); let k = 0;
  return { g, burst() { k = 1; }, update(t, dt) {
    k *= Math.exp(-dt * 1.6);
    holder.rotation.set(Math.sin(t * 0.4) * 0.3, t * 0.25, Math.PI / 2 + Math.sin(t * 0.3) * 0.2);
    a.position.x = -0.62 - k * 0.5 + Math.sin(t * 1.2) * 0.04; b.position.x = 0.62 + k * 0.5 - Math.sin(t * 1.2) * 0.04;
  } };
}

// ---- Hormone support: the four-ring steroid skeleton, gently rebalancing
function steroid(M, mobile) {
  const g = new Group(), pts = [];
  const hex = (cx, cy, s = 0.62, n = 6, rot = 0) => { const r = []; for (let i = 0; i < n; i++) { const a = rot + (i / n) * Math.PI * 2; r.push(new Vector3(cx + Math.cos(a) * s, cy + Math.sin(a) * s, 0)); } return r; };
  const rings = [hex(-1.6, -0.36, 0.62, 6, Math.PI / 6), hex(-0.53, 0.26, 0.62, 6, Math.PI / 6), hex(0.55, -0.36, 0.62, 6, Math.PI / 6), hex(1.53, 0.2, 0.55, 5, Math.PI / 10)];
  const key = (v) => v.x.toFixed(1) + ',' + v.y.toFixed(1);
  const map = new Map(), edges = [];
  rings.forEach((r) => r.forEach((v, i) => { const w = r[(i + 1) % r.length]; [v, w].forEach((x) => { if (!map.has(key(x))) map.set(key(x), x); }); edges.push([map.get(key(v)), map.get(key(w))]); }));
  const atoms = [...map.values()];
  const am = new InstancedMesh(new SphereGeometry(0.12, 16, 12), M.gold, atoms.length);
  const bm = new InstancedMesh(new CylinderGeometry(0.035, 0.035, 1, 8), M.goldBright, edges.length);
  atoms.forEach((p, i) => put(am, i, p)); edges.forEach((e, i) => bond(bm, i, e[0], e[1]));
  const extra = new InstancedMesh(new SphereGeometry(0.09, 12, 8), M.obsidian, 4);
  [[-2.3, 0.1], [2.1, 0.75], [-0.53, 1.05], [0.55, 0.5]].forEach((p, i) => put(extra, i, va.set(p[0], p[1], 0.2)));
  g.add(am, bm, extra);
  let k = 0;
  return { g, burst() { k = 1; }, update(t, dt) {
    k *= Math.exp(-dt * 1.2);
    g.rotation.set(Math.sin(t * 0.5) * 0.35, t * 0.3, Math.sin(t * 0.7) * 0.12 + Math.sin(t * 6) * k * 0.4);
  } };
}

// ---- Dosing calculator: a precision dial of rotating tick rings and a needle
function dial(M, mobile) {
  const g = new Group(), rings = [];
  [[1.9, 120, 0.14], [1.55, 60, 0.22], [1.2, 40, 0.1]].forEach(([r, n, h], j) => {
    const m = new InstancedMesh(new BoxGeometry(0.018, h, 0.018), j === 1 ? M.gold : M.goldBright, n);
    for (let i = 0; i < n; i++) { const a = (i / n) * Math.PI * 2; o.position.set(Math.cos(a) * r, Math.sin(a) * r, 0); o.rotation.set(0, 0, a + Math.PI / 2); o.scale.set(1, i % 5 ? 1 : 1.8, 1); o.updateMatrix(); m.setMatrixAt(i, o.matrix); }
    const grp = new Group(); grp.add(m); g.add(grp); rings.push(grp);
  });
  const face = new Mesh(new CylinderGeometry(1.05, 1.05, 0.08, 64), M.obsidian); face.rotation.x = Math.PI / 2;
  const needle = new Mesh(new BoxGeometry(0.04, 1.5, 0.04), M.goldBright); needle.geometry.translate(0, 0.7, 0); needle.position.z = 0.08;
  const hub = new Mesh(new SphereGeometry(0.1, 16, 12), M.gold); hub.position.z = 0.1;
  g.add(face, needle, hub); let k = 0;
  return { g, burst() { k = 1; }, update(t, dt, f) {
    k *= Math.exp(-dt * 1.3);
    rings[0].rotation.z = t * 0.1; rings[1].rotation.z = -t * 0.06; rings[2].rotation.z = t * 0.2;
    needle.rotation.z = -0.6 - f * 2 + Math.sin(t * 0.8) * 0.15 + Math.sin(t * 14) * k * 0.6;
    g.rotation.set(-0.25 + Math.sin(t * 0.3) * 0.08, -0.35 + Math.sin(t * 0.25) * 0.15, 0);
  } };
}

// ---- Eligibility quiz: five option-gems orbit a core and light up one at a time
function choices(M, mobile) {
  const g = new Group(), core = new Mesh(new IcosahedronGeometry(0.55, 0), M.obsidian); core.material = M.obsidian;
  const gems = new InstancedMesh(new OctahedronGeometry(0.26, 0), M.gold, 5);
  const orbit = new Mesh(new TorusGeometry(1.7, 0.01, 6, 160), M.goldBright); orbit.rotation.x = Math.PI / 2 - 0.3;
  g.add(core, gems, orbit); let k = 0;
  return { g, burst() { k = 1; }, update(t, dt) {
    k *= Math.exp(-dt);
    const pick = Math.floor(t / 1.6) % 5;
    for (let i = 0; i < 5; i++) {
      const a = (i / 5) * Math.PI * 2 + t * 0.35;
      va.set(Math.cos(a) * 1.7, 0, Math.sin(a) * 1.7).applyEuler(orbit.rotation.clone().set(-0.3, 0, 0));
      if (i === pick) va.multiplyScalar(1 - 0.25 * Math.sin(((t % 1.6) / 1.6) * Math.PI));
      va.multiplyScalar(1 + k * 0.6);
      put(gems, i, va, i === pick ? 1.5 : 1, { x: t, y: t * 1.3 + i, z: 0 });
    }
    gems.instanceMatrix.needsUpdate = true; core.rotation.set(t * 0.3, t * 0.5, 0);
  } };
}

// ---- Membership experience: a concierge service bell that rings when you click
function bell(M, mobile) {
  const prof = []; for (let i = 0; i <= 24; i++) { const a = (i / 24) * Math.PI / 2; prof.push(new Vector2(Math.cos(a) * 1.15 + 0.02, Math.sin(a) * 1.1)); }
  const dome = new Mesh(new LatheGeometry(prof, 64), M.gold); dome.material = M.gold;
  const knob = new Mesh(new SphereGeometry(0.13, 20, 14), M.goldBright); knob.position.y = 1.17;
  const stem = new Mesh(new CylinderGeometry(0.04, 0.04, 0.12, 12), M.goldBright); stem.position.y = 1.08;
  const base = new Mesh(new CylinderGeometry(1.45, 1.5, 0.14, 64), M.obsidian); base.position.y = -0.08;
  const wave = [0, 1, 2].map(() => { const r = new Mesh(new TorusGeometry(1.4, 0.01, 6, 100), M.goldBright); r.rotation.x = Math.PI / 2; r.visible = false; return r; });
  const top = new Group(); top.add(dome, knob, stem);
  const g = new Group(); g.add(top, base, ...wave);
  let ring = 0, rt = 9;
  const ding = () => { ring = 1; rt = 0; };
  return { g, burst: ding, update(t, dt) {
    rt += dt; ring *= Math.exp(-dt * 2.5);
    if (t % 7 < dt) ding(); // rings itself now and then
    top.rotation.z = Math.sin(rt * 30) * 0.05 * ring; top.position.y = -0.04 * ring;
    wave.forEach((w, i) => { const k = rt * 1.2 - i * 0.18; w.visible = k > 0 && k < 1; w.scale.setScalar(1 + k * 1.6); w.position.y = 0.2 + k * 0.4; });
    g.rotation.set(0.35, t * 0.2, 0);
  } };
}

// ---- Safety, privacy, editorial: a shield with a scanning beam and hex grid
function shield(M, mobile) {
  const s = new Shape(); s.moveTo(0, 1.55); s.bezierCurveTo(0.6, 1.3, 1.1, 1.35, 1.3, 1.25); s.bezierCurveTo(1.35, 0.1, 1.0, -0.9, 0, -1.6); s.bezierCurveTo(-1.0, -0.9, -1.35, 0.1, -1.3, 1.25); s.bezierCurveTo(-1.1, 1.35, -0.6, 1.3, 0, 1.55);
  const body = new Mesh(new ExtrudeGeometry(s, { depth: 0.2, bevelEnabled: true, bevelThickness: 0.08, bevelSize: 0.08, bevelSegments: 4 }), M.obsidian); body.geometry.center();
  const rim = new LineSegments(new EdgesGeometry(body.geometry, 30), M.lineGold);
  const cross = new Group();
  [[0.22, 1.1], [0.8, 0.22]].forEach(([w, h]) => { const m = new Mesh(new BoxGeometry(w, h, 0.12), M.gold); m.position.z = 0.2; cross.add(m); });
  const scan = new Mesh(new BoxGeometry(2.9, 0.02, 0.5), new MeshPhysicalMaterial({ color: '#F3DFA6', transparent: true, opacity: 0.55, blending: AdditiveBlending, depthWrite: false }));
  const g = new Group(); g.add(body, rim, cross, scan); let k = 0;
  return { g, burst() { k = 1; }, update(t, dt) {
    k *= Math.exp(-dt * 1.5);
    g.rotation.y = Math.sin(t * 0.45) * 0.55 + k * Math.PI * 2 * (1 - k);
    scan.position.y = Math.sin(t * 1.3) * 1.45; scan.scale.x = 1 - Math.abs(scan.position.y) * 0.32;
  } };
}

// ---- GLP-1 strength guide: a gold dumbbell doing reps
function dumbbell(M, mobile) {
  const g = new Group(), bar = new Mesh(new CylinderGeometry(0.07, 0.07, 3, 24), M.goldBright); bar.rotation.z = Math.PI / 2;
  g.add(bar);
  [-1, 1].forEach((sd) => [0, 1, 2].forEach((i) => {
    const r = 0.75 - i * 0.14, p = new Mesh(new CylinderGeometry(r, r, 0.16, 48), i === 1 ? M.obsidian : M.gold);
    p.rotation.z = Math.PI / 2; p.position.x = sd * (1.05 + i * 0.18); g.add(p);
  }));
  const holder = new Group(); holder.add(g); let k = 0;
  return { g: holder, burst() { k = 1; }, update(t, dt) {
    k *= Math.exp(-dt * 1.5);
    const rep = Math.sin(t * 1.4) * 0.5 + 0.5;
    g.position.y = (rep - 0.5) * 0.7 + Math.sin(k * Math.PI) * 0.8; g.rotation.set(0.3, t * 0.3, Math.sin(t * 0.7) * 0.15 + k * 2);
  } };
}

// Route (first path segment) -> centerpiece
export function themeFor(route) {
  const seg = (route || '').split('/').filter(Boolean)[0] || '';
  const r = seg.replace(/\.html$/, '');
  if (r === '' || r === 'index') return 'helix';
  return ({
    'medical-weight-loss': 'metabolic', 'injury-recovery': 'fracture', performance: 'reactor',
    'memberships-pricing': 'tiers', 'first-responders': 'badge', 'peptide-library': 'peptide',
    learn: 'lattice', locations: 'globe', about: 'team', partners: 'links', 'hormone-support': 'steroid',
    'patient-tools': 'dial', 'eligibility-quiz': 'choices', 'membership-experience': 'bell',
    'safety-and-eligibility': 'shield', 'editorial-policy': 'shield', 'privacy-policy': 'shield', 'data-deletion': 'shield',
    'glp-1-strength-guide': 'dumbbell', faq: 'holo', '404': 'broken'
  })[r] || 'holo';
}

export function buildTheme(name, M, mobile) {
  switch (name) {
    case 'metabolic': return metabolic(M, mobile);
    case 'fracture': return fracture(M, mobile);
    case 'broken': return fracture(M, mobile, true);
    case 'reactor': return reactor(M, mobile);
    case 'tiers': return tiers(M, mobile);
    case 'badge': return badge(M, mobile);
    case 'peptide': return peptide(M, mobile);
    case 'lattice': return lattice(M, mobile);
    case 'globe': return globe(M, mobile);
    case 'team': return team(M, mobile);
    case 'links': return links(M, mobile);
    case 'steroid': return steroid(M, mobile);
    case 'dial': return dial(M, mobile);
    case 'choices': return choices(M, mobile);
    case 'bell': return bell(M, mobile);
    case 'shield': return shield(M, mobile);
    case 'dumbbell': return dumbbell(M, mobile);
    default: return null;
  }
}
