import { pick, length } from './edit.js';
// The page's side of the film: runs the WebGL calls Blood asks for, and keeps time.
// `pictures`: [number, picture, whether it is a colour], brought from files.
export async function open(canvas, wasm, people, extra = [], pictures = []) {
  const gl = canvas.getContext('webgl2', { antialias: false, alpha: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
  if (!gl) throw new Error('This film needs WebGL 2, which this browser does not offer.');
  if (!gl.getExtension('EXT_color_buffer_float')) throw new Error('This film needs floating-point render targets, which this graphics chip does not offer.');
  gl.getExtension('OES_texture_float_linear');
  const aniso = gl.getExtension('EXT_texture_filter_anisotropic');
  let mem, ex, prog;
  const text = new TextDecoder(), str = (p, n) => text.decode(new Uint8Array(mem.buffer, p >>> 0, n));
  const f32 = (p, n) => new Float32Array(mem.buffer, p >>> 0, n), u32 = (p, n) => new Uint32Array(mem.buffer, p >>> 0, n);
  const programs = {}, targets = {}, textures = {}, kinds = {}, meshes = {}, bodies = {}, blank = gl.createVertexArray();
  const places = gl.createBuffer(), errors = [];
  const compile = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); return s; };
  const make = (id, kind = gl.TEXTURE_2D) => { if (textures[id]) gl.deleteTexture(textures[id]); const t = gl.createTexture(); textures[id] = t; kinds[id] = kind; gl.activeTexture(gl.TEXTURE15); gl.bindTexture(kind, t); return t; };
  const filter = (k, min, mag, wrap) => { gl.texParameteri(k, gl.TEXTURE_MIN_FILTER, min); gl.texParameteri(k, gl.TEXTURE_MAG_FILTER, mag); gl.texParameteri(k, gl.TEXTURE_WRAP_S, wrap); gl.texParameteri(k, gl.TEXTURE_WRAP_T, wrap); };
  let now = 0, lastCard = ''; const words = {}, tables = {}; const skip = new Set();
  const env = {
    gl_program(id, vp, vn, fp, fn) {
      const src = str(vp, vn) + str(fp, fn); if (programs[id] && programs[id].src !== src) console.error(`program ${id} is used for two different things`);
      const p = gl.createProgram(), v = compile(gl.VERTEX_SHADER, str(vp, vn)), f = compile(gl.FRAGMENT_SHADER, str(fp, fn));
      gl.attachShader(p, v); gl.attachShader(p, f); gl.linkProgram(p); programs[id] = { p, v, f, src, at: {} };
    },
    gl_use(id) { now = id;
      prog = programs[id];
      if (!prog.ok) { if (!gl.getProgramParameter(prog.p, gl.LINK_STATUS)) { const m = `program ${id}: ` + gl.getShaderInfoLog(prog.v) + gl.getShaderInfoLog(prog.f) + gl.getProgramInfoLog(prog.p); errors.push(m); throw new Error(m); } prog.ok = true; }
      gl.useProgram(prog.p);
    },
    gl_uniform(np, nn, p, n) {
      const name = str(np, nn), l = prog.at[name] ??= { l: gl.getUniformLocation(prog.p, name) }; if (!l.l) return; const v = f32(p, n); if (name.endsWith('V')) { if (l.n > n && !l.told) { l.told = true; console.error(`${name} of program ${now} comes shorter than before: the rest stays from two different things`); } l.n = Math.max(l.n ?? 0, n); }
      if (n === 1) gl.uniform1fv(l.l, v); else if (n === 2) gl.uniform2fv(l.l, v); else if (n === 3) gl.uniform3fv(l.l, v); else if (n === 4) gl.uniform4fv(l.l, v); else if ((name === 'uSkyD' || name.endsWith('V'))) gl.uniform4fv(l.l, v); else gl.uniformMatrix4fv(l.l, false, v);
    },
    gl_sampler(np, nn, unit, id) {
      const name = str(np, nn), l = prog.at[name] ??= { l: gl.getUniformLocation(prog.p, name) }; if (!l.l || !textures[id]) return;
      gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(kinds[id], textures[id]); gl.uniform1i(l.l, unit);
    },
    gl_target(id, w, h, kind) {
      if (targets[id] ? targets[id].kind !== kind : textures[id]) console.error(`picture ${id} is used for two different things`);
      if ((kind === 1 || kind === 3 || kind === 5) && textures[id + 100] && !targets[id]) console.error(`picture ${id + 100} is used for two different things`);
      const fb = targets[id]?.fb ?? gl.createFramebuffer(); targets[id] = { fb, w, h, kind }; gl.bindFramebuffer(gl.FRAMEBUFFER, fb); const T = gl.TEXTURE_2D;
      if (kind !== 3 && kind !== 5) {
        const mips = kind === 2 || kind === 4; make(id); gl.texStorage2D(T, mips ? Math.floor(Math.log2(Math.max(w, h))) + 1 : 1, gl.RGBA16F, w, h);
        filter(T, mips ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR, gl.LINEAR, kind === 4 ? gl.REPEAT : gl.CLAMP_TO_EDGE);
        if (kind === 2 && id === 1) gl.texParameteri(T, gl.TEXTURE_WRAP_S, gl.REPEAT);
        if (kind === 4 && aniso) gl.texParameterf(T, aniso.TEXTURE_MAX_ANISOTROPY_EXT, 8);
        gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, T, textures[id], 0);
      }
      if (kind === 1 || kind === 3 || kind === 5) {
        make(id + 100); gl.texStorage2D(T, 1, gl.DEPTH_COMPONENT32F, w, h);
        if (kind === 3) { filter(T, gl.LINEAR, gl.LINEAR, gl.CLAMP_TO_EDGE); gl.texParameteri(T, gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE); gl.texParameteri(T, gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL); }
        else filter(T, gl.NEAREST, gl.NEAREST, gl.CLAMP_TO_EDGE);
        gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, T, textures[id + 100], 0);
      } else if (id === 6) { const rb = targets[id].rb = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, rb); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, w, h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, rb); }
    },
    gl_bind(id) { const t = targets[id]; gl.bindFramebuffer(gl.FRAMEBUFFER, t ? t.fb : null); gl.viewport(0, 0, t ? t.w : canvas.width, t ? t.h : canvas.height); },
    gl_card(p, n) {
      const s = str(p, n); if (s === lastCard) return; lastCard = s; const W = 2048, H = Math.round(W * canvas.height / canvas.width), c = new OffscreenCanvas(W, H), x = c.getContext('2d'); x.fillStyle = '#000'; x.fillRect(0, 0, W, H);
      const lines = s.split('|').map(l => [parseFloat(l), l.slice(l.indexOf(' ') + 1)]); const total = lines.reduce((a, l) => a + l[0] * 1.25, 0); let y = H * (.5 - total / 2); x.textAlign = 'center'; x.textBaseline = 'middle';
      const put = (style, blur) => { let yy = y; x.filter = blur ? `blur(${blur}px)` : 'none'; x.fillStyle = style; for (const [k, t] of lines) { const px = k * H; x.font = `${px}px Anton, Impact, sans-serif`; x.letterSpacing = px * (k > .3 ? .05 : k < .1 ? .30 : .16) + 'px'; yy += px * .625; x.fillText(t, W / 2, yy); yy += px * .625; } };
      x.globalCompositeOperation = 'lighter'; put('#0f0', 26); put('#0a0', 8); put('#f00', 0);
      const T = gl.TEXTURE_2D; make(60); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.texImage2D(T, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, c); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.generateMipmap(T); filter(T, gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR, gl.CLAMP_TO_EDGE);
    },
    // Words on things: a sheet `w` by `h` with one piece of writing to a line: x, y, size (shares of the height), weight of the letters' spacing, l/c/r, face (i/m/a), colour, words.
    gl_words(id, p, n, w, h) {
      const s = str(p, n); if (words[id] === s) return; const c = new OffscreenCanvas(w, h), x = c.getContext('2d'); x.fillStyle = '#000'; x.fillRect(0, 0, w, h); x.textBaseline = 'middle';
      for (const l of s.split('\n')) { const q = l.split(' '); if (q.length < 8) continue; const px = +q[2] * h; x.font = `${px}px ${{ i: 'Inter', m: 'Mono', a: 'Anton' }[q[5]]}, sans-serif`; x.letterSpacing = +q[3] * px + 'px'; x.textAlign = { l: 'left', c: 'center', r: 'right' }[q[4]]; x.fillStyle = q[6]; x.fillText(q.slice(7).join(' '), +q[0] * w, +q[1] * h); }
      const T = gl.TEXTURE_2D; if (!words[id]) make(id); words[id] = s; gl.activeTexture(gl.TEXTURE15); gl.bindTexture(T, textures[id]); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.texImage2D(T, 0, gl.SRGB8_ALPHA8, gl.RGBA, gl.UNSIGNED_BYTE, c); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.generateMipmap(T); filter(T, gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR, gl.CLAMP_TO_EDGE); if (aniso) gl.texParameterf(T, aniso.TEXTURE_MAX_ANISOTROPY_EXT, 8);
    },
    gl_part(x, y, w, h) { gl.viewport(x, y, w, h); },
    gl_clear(r, g, b, a) { gl.depthMask(true); gl.clearColor(r, g, b, a); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); },
    gl_mips(id) { gl.activeTexture(gl.TEXTURE15); gl.bindTexture(gl.TEXTURE_2D, textures[id]); gl.generateMipmap(gl.TEXTURE_2D); },
    gl_volume(id, s, p, n) {
      const T = gl.TEXTURE_3D; make(id, T); const v = f32(p, n), b = new Uint8Array(n); for (let i = 0; i < n; i++) b[i] = Math.max(0, Math.min(255, v[i] * 255 + .5));
      gl.texStorage3D(T, 7, gl.RGBA8, s, s, s); gl.texSubImage3D(T, 0, 0, 0, 0, s, s, s, gl.RGBA, gl.UNSIGNED_BYTE, b); gl.generateMipmap(T); filter(T, gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR, gl.REPEAT); gl.texParameteri(T, gl.TEXTURE_WRAP_R, gl.REPEAT);
    },
    gl_image(id, s, p, n) {
      const T = gl.TEXTURE_2D; if (!textures[id]) { make(id); gl.texStorage2D(T, 8, gl.RGBA16F, s, s); filter(T, gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR, gl.REPEAT); }
      gl.activeTexture(gl.TEXTURE15); gl.bindTexture(T, textures[id]); gl.texSubImage2D(T, 0, 0, 0, s, s, gl.RGBA, gl.FLOAT, f32(p, n)); gl.generateMipmap(T);
    },
    gl_mesh(id, vp, vn, ip, n) {
      // Two worlds that keep different things under one number would spoil each other's pictures: say so.
      const old = meshes[id]; if (old && (old.n !== n || old.vn !== vn)) console.error(`mesh ${id} is used for two different things`);
      const vao = gl.createVertexArray(); gl.bindVertexArray(vao); const vb = gl.createBuffer(), ib = gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, vb); gl.bufferData(gl.ARRAY_BUFFER, f32(vp, vn), gl.STATIC_DRAW); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ib); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, u32(ip, n), gl.STATIC_DRAW);
      [[0, 3, 0], [1, 3, 12], [2, 2, 24]].forEach(([l, c, o]) => { gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, c, gl.FLOAT, false, 32, o); });
      gl.bindBuffer(gl.ARRAY_BUFFER, places); for (let i = 0; i < 4; i++) { gl.enableVertexAttribArray(4 + i); gl.vertexAttribPointer(4 + i, 4, gl.FLOAT, false, 64, i * 16); gl.vertexAttribDivisor(4 + i, 1); }
      gl.bindVertexArray(null); meshes[id] = { vao, n, vn };
    },
    gl_draw(id, p, n) { const m = meshes[id]; gl.bindVertexArray(m.vao); gl.bindBuffer(gl.ARRAY_BUFFER, places); gl.bufferData(gl.ARRAY_BUFFER, f32(p, n), gl.STREAM_DRAW); gl.drawElementsInstanced(gl.TRIANGLES, m.n, gl.UNSIGNED_INT, 0, n / 16); },
    gl_points(n) { gl.bindVertexArray(blank); gl.drawArrays(gl.TRIANGLES, 0, n * 6); },
    gl_fill() { if (skip.has(now)) return; gl.bindVertexArray(blank); gl.drawArrays(gl.TRIANGLES, 0, 3); },
    // Adding 8 to `depth` leaves out faces turned away from the lens.
    gl_state(depth, blend) {
      if (depth & 8) { gl.enable(gl.CULL_FACE); depth &= 7; } else gl.disable(gl.CULL_FACE);
      if (depth) { gl.enable(gl.DEPTH_TEST); gl.depthFunc(depth === 3 ? gl.EQUAL : gl.LEQUAL); gl.depthMask(depth === 1); } else { gl.disable(gl.DEPTH_TEST); gl.depthMask(false); }
      if (blend) { gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.ONE, blend === 1 ? gl.ONE : gl.SRC_ALPHA, gl.ZERO, gl.ONE); } else gl.disable(gl.BLEND);
    },
    gl_body(id, vp, vn, ip, n) {
      const old = bodies[id]; if (old && (old.n !== n || old.vn !== vn)) console.error(`body ${id} is used for two different things`);
      const vao = gl.createVertexArray(), flow = gl.createBuffer(), fixed = gl.createBuffer(), ib = gl.createBuffer(); gl.bindVertexArray(vao);
      gl.bindBuffer(gl.ARRAY_BUFFER, flow); gl.bufferData(gl.ARRAY_BUFFER, vn / 11 * 24, gl.DYNAMIC_DRAW); [0, 1].forEach(l => { gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, 3, gl.FLOAT, false, 24, l * 12); });
      gl.bindBuffer(gl.ARRAY_BUFFER, fixed); gl.bufferData(gl.ARRAY_BUFFER, f32(vp, vn), gl.STATIC_DRAW); [[2, 3, 0], [3, 4, 12], [4, 4, 28]].forEach(([l, c, o]) => { gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, c, gl.FLOAT, false, 44, o); });
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ib); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, u32(ip, n), gl.STATIC_DRAW); gl.bindVertexArray(null); bodies[id] = { vao, flow, n, vn };
    },
    gl_flow(id, p, n) { gl.bindBuffer(gl.ARRAY_BUFFER, bodies[id].flow); gl.bufferSubData(gl.ARRAY_BUFFER, 0, f32(p, n)); },
    gl_show(id) { if (skip.has(now)) return; const m = bodies[id]; gl.bindVertexArray(m.vao); gl.drawElements(gl.TRIANGLES, m.n, gl.UNSIGNED_INT, 0); },
    gl_lean(id, ip, n) { const ib = gl.createBuffer(); gl.bindVertexArray(null); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ib); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, u32(ip, n), gl.STATIC_DRAW); Object.assign(bodies[id], { ib, few: n }); },
    gl_show_lean(id) { const m = bodies[id]; gl.bindVertexArray(m.vao); const full = gl.getParameter(gl.ELEMENT_ARRAY_BUFFER_BINDING); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, m.ib); gl.drawElements(gl.TRIANGLES, m.few, gl.UNSIGNED_INT, 0); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, full); },
    // A table of numbers for shaders to look up, four to a cell.
    gl_table(id, w, h, p, n) {
      if (tables[id] && tables[id] !== `${w} ${h}`) console.error(`table ${id} is used for two different things`); tables[id] = `${w} ${h}`;
      const T = gl.TEXTURE_2D; if (!textures[id]) { make(id); gl.texStorage2D(T, 1, gl.RGBA32F, w, h); filter(T, gl.NEAREST, gl.NEAREST, gl.CLAMP_TO_EDGE); }
      gl.activeTexture(gl.TEXTURE15); gl.bindTexture(T, textures[id]); gl.texSubImage2D(T, 0, 0, 0, w, h, gl.RGBA, gl.FLOAT, f32(p, n));
    },
    gl_strands(count, verts) { if (skip.has(now)) return; gl.bindVertexArray(blank); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, verts, count); },
  };
  for (const [id, m, colour] of pictures) { const T = gl.TEXTURE_2D; make(id); gl.texImage2D(T, 0, colour ? gl.SRGB8_ALPHA8 : gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, m); gl.generateMipmap(T); filter(T, gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR, gl.CLAMP_TO_EDGE); if (aniso) gl.texParameterf(T, aniso.TEXTURE_MAX_ANISOTROPY_EXT, 8); }
  ex = (await WebAssembly.instantiate(wasm, { env })).instance.exports; mem = ex.memory; ex.__wasm_call_ctors?.();
  const room = n => { const p = ex.blood_alloc(n * 4, 16) >>> 0; f32(p, n).fill(0); return [p, n]; };
  const bin = room(people.byteLength / 4), topo = room(1200000), work = room(14900000), all = [...bin, ...topo, ...work];
  f32(...bin).set(new Float32Array(people));
  ex.wood_start(...all);
  // Each outdoor scene has its own data file, if it needs one, and six million numbers to work in.
  const scenes = [0, 1, 2].map(k => { let got; return () => { if (!got) { const d = extra[k], data = room(d ? d.byteLength / 4 : 4); if (d) f32(...data).set(new Float32Array(d)); got = [...data, ...room(5700000)]; if (k === 2 && extra[4]) f32(...got.slice(2)).set(new Float32Array(extra[4]), 1140000); } return got; }; });
  // The shots with both people also need her body and the strides.
  let both; const pair = () => both ??= [3, 4].flatMap(k => { const data = room(extra[k].byteLength / 4); f32(...data).set(new Float32Array(extra[k])); return data; });
  // The ninja has his own six million numbers, his suit and his moves.
  let nin; const ninja = () => nin ??= [extra[2], null, extra[5], extra[6]].flatMap(b => { if (!b) return room(5700000); const data = room(b.byteLength / 4); f32(...data).set(new Float32Array(b)); return data; });
  // Each trailer has numbers of its own to work in, and may draw people from any of the files.
  // The things of the prop maker (web/props.bin) and the written films (web/films.bin) lie behind the recordings, in the same row of numbers.
  const worlds = {}, files = {}, file = k => files[k] ??= (() => { const d = extra[k], more = k === 6 ? [extra[12], extra[11], extra[10]].filter(Boolean) : [], n = d ? d.byteLength / 4 : 4, data = room(more.reduce((a, b) => a + b.byteLength / 4, n)); let at = n; if (d) f32(...data).set(new Float32Array(d)); for (const b of more) { f32(...data).set(new Float32Array(b), at); at += b.byteLength / 4; } return data; })();
  const world = k => worlds[k] ??= [room(5700000), file(2), file(3), file(4), file(5), file(6), file(7), file(8), file(9)].flat();
  // The portrait: a table of ninety thousand hairs and what they grow from.
  let sat; const sit = () => sat ??= room(9000000);
  // The hunters' trailer goes back to places the first film has been: which shot, and which moment of it falls at `t`.
  // The frogs move at their real speed, and the boot goes in at the first second.
  const ease = x => { x = Math.min(Math.max(x, 0), 1); return x * x * (3 - 2 * x); };
  const again = { 700: [20, t => t], 708: [11, t => 2.5 * t - 4.6], 710: [21, t => t + 1], 711: [31, t => t], 712: [32, t => t - .25 * ease(t)], 713: [33, t => t + .12] };
  // Three more keep the first film's places, with new acting: 706 the two walking, 709 and 714 her face.
  const face = shot => shot === 709 || shot === 714;
  const film = {
    gl, errors, ex, all, skip, scenes, f32, file,
    resize(w, h, sky = 1024) { canvas.width = w; canvas.height = h; ex.wood_resize(w, h, sky); },
    length, pick,
    sub(shot, t, frame, i, n) { if (again[shot]) { const s = i / n * .5 / 24; return film.sub(again[shot][0], again[shot][1](t + s) - s, frame, i, n); } if (shot >= 960 && shot < 970) ex.wood_sit(shot, t, frame, i, n, canvas.width, canvas.height, ...all, ...sit()); else if (shot >= 300 && shot !== 706 && !face(shot)) ex.wood_world(shot, t, frame, i, n, canvas.width, canvas.height, ...all, ...world(shot >= 2000 ? 20 : shot >= 1000 ? 10 : shot / 100 | 0)); else if (shot >= 50 && shot < 60) ex.wood_ninja(shot, t, frame, i, n, canvas.width, canvas.height, ...all, ...ninja()); else if (shot >= 40 && shot < 50 || shot === 706) ex.wood_pair(shot, t, frame, i, n, canvas.width, canvas.height, ...all, ...scenes[2](), ...pair()); else if (shot >= 10 && shot < 40) { const k = (shot / 10 | 0) - 1; ex.wood_scene(shot, t, frame, i, n, canvas.width, canvas.height, ...scenes[k](), ...all); } else { if (i === 0 && (shot < 9 || shot > 700)) ex.wood_plate(shot, t, frame, canvas.width, canvas.height, ...scenes[2]()); ex.wood_sub(shot, t, frame, i, n, canvas.width, canvas.height, ...all); } },
    develop(shot, t, frame) { if (again[shot]) return film.develop(again[shot][0], again[shot][1](t), frame); if (shot >= 960 && shot < 970) return ex.wood_sit_develop(frame, canvas.width, canvas.height); ex.wood_develop(shot, t, frame, canvas.width, canvas.height, ...(shot >= 1000 ? file(6) : [0, 0])); },
    time(shot, t) { const a = performance.now(); film.sub(shot, t, 0, 1, 2); film.develop(shot, t, 0); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4)); return Math.round(performance.now() - a); },
    frame(shot, t, n) { const f = Math.round(t * 24); for (let i = 0; i < n; i++) film.sub(shot, t, f, i, n); film.develop(shot, t, f); },
  };
  return film;
}
