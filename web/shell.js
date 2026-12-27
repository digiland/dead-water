// The page's side of the film: runs the WebGL calls Blood asks for, and keeps time.
export async function open(canvas, wasm, fontReady) {
  const gl = canvas.getContext('webgl2', { antialias: false, alpha: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
  if (!gl) { const err = new Error('This film needs WebGL 2, which this browser does not offer.'); err.permanent = true; throw err; }
  if (!gl.getExtension('EXT_color_buffer_float') && !gl.getExtension('EXT_color_buffer_half_float')) {
    const err = new Error('This film needs floating-point render targets, which this graphics chip does not offer.');
    err.permanent = true;
    throw err;
  }
  gl.getExtension('OES_texture_float_linear');
  gl.getExtension('OES_texture_half_float_linear');
  const aniso = gl.getExtension('EXT_texture_filter_anisotropic');
  let mem, ex, prog, contextLost = false;
  const onContextLost = e => { e.preventDefault(); contextLost = true; errors.push('WebGL context lost'); };
  canvas.addEventListener('webglcontextlost', onContextLost);
  const text = new TextDecoder(), str = (p, n) => text.decode(new Uint8Array(mem.buffer, p >>> 0, n));
  const f32 = (p, n) => new Float32Array(mem.buffer, p >>> 0, n), u32 = (p, n) => new Uint32Array(mem.buffer, p >>> 0, n);
  const programs = {}, targets = {}, textures = {}, kinds = {}, meshes = {}, blank = gl.createVertexArray();
  const places = gl.createBuffer(), errors = [];
  const compile = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); return s; };
  const make = (id, kind = gl.TEXTURE_2D) => { if (textures[id]) gl.deleteTexture(textures[id]); const t = gl.createTexture(); textures[id] = t; kinds[id] = kind; gl.activeTexture(gl.TEXTURE15); gl.bindTexture(kind, t); return t; };
  const filter = (k, min, mag, wrap) => { gl.texParameteri(k, gl.TEXTURE_MIN_FILTER, min); gl.texParameteri(k, gl.TEXTURE_MAG_FILTER, mag); gl.texParameteri(k, gl.TEXTURE_WRAP_S, wrap); gl.texParameteri(k, gl.TEXTURE_WRAP_T, wrap); };
  let lastCard = '';
  const env = {
    gl_program(id, vp, vn, fp, fn) {
      const p = gl.createProgram(), v = compile(gl.VERTEX_SHADER, str(vp, vn)), f = compile(gl.FRAGMENT_SHADER, str(fp, fn));
      gl.attachShader(p, v); gl.attachShader(p, f); gl.linkProgram(p); programs[id] = { p, v, f, at: {} };
    },
    gl_use(id) {
      prog = programs[id];
      if (!prog.ok) {
        if (!gl.getProgramParameter(prog.p, gl.LINK_STATUS)) {
          const m = `program ${id}: ` + gl.getShaderInfoLog(prog.v) + gl.getShaderInfoLog(prog.f) + gl.getProgramInfoLog(prog.p);
          if (prog.v) { gl.detachShader(prog.p, prog.v); gl.deleteShader(prog.v); prog.v = null; }
          if (prog.f) { gl.detachShader(prog.p, prog.f); gl.deleteShader(prog.f); prog.f = null; }
          errors.push(m); throw new Error(m);
        }
        if (prog.v) { gl.detachShader(prog.p, prog.v); gl.deleteShader(prog.v); prog.v = null; }
        if (prog.f) { gl.detachShader(prog.p, prog.f); gl.deleteShader(prog.f); prog.f = null; }
        prog.ok = true;
      }
      gl.useProgram(prog.p);
    },
    gl_uniform(np, nn, p, n) {
      const name = str(np, nn), l = prog.at[name] ??= { l: gl.getUniformLocation(prog.p, name) }; if (!l.l) return; const v = f32(p, n);
      if (n === 1) gl.uniform1fv(l.l, v); else if (n === 2) gl.uniform2fv(l.l, v); else if (n === 3) gl.uniform3fv(l.l, v); else if (n === 4) gl.uniform4fv(l.l, v); else gl.uniformMatrix4fv(l.l, false, v);
    },
    gl_sampler(np, nn, unit, id) {
      const name = str(np, nn), l = prog.at[name] ??= { l: gl.getUniformLocation(prog.p, name) }; if (!l.l || !textures[id]) return;
      gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(kinds[id], textures[id]); gl.uniform1i(l.l, unit);
    },
    gl_target(id, w, h, kind) {
      const prev = targets[id];
      const fb = prev?.fb ?? gl.createFramebuffer();
      if (prev?.rb) gl.deleteRenderbuffer(prev.rb);
      targets[id] = { fb, w, h, rb: null };
      gl.bindFramebuffer(gl.FRAMEBUFFER, fb); const T = gl.TEXTURE_2D;
      if (kind !== 3) {
        const mips = kind === 2 || kind === 4; make(id); gl.texStorage2D(T, mips ? Math.floor(Math.log2(Math.max(w, h))) + 1 : 1, gl.RGBA16F, w, h);
        filter(T, mips ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR, gl.LINEAR, kind === 4 ? gl.REPEAT : gl.CLAMP_TO_EDGE);
        if (kind === 2 && id === 1) gl.texParameteri(T, gl.TEXTURE_WRAP_S, gl.REPEAT);
        if (kind === 4 && aniso) gl.texParameterf(T, aniso.TEXTURE_MAX_ANISOTROPY_EXT, 8);
        gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, T, textures[id], 0);
      }
      if (kind === 1 || kind === 3) {
        make(id + 100); gl.texStorage2D(T, 1, gl.DEPTH_COMPONENT32F, w, h);
        if (kind === 3) { filter(T, gl.LINEAR, gl.LINEAR, gl.CLAMP_TO_EDGE); gl.texParameteri(T, gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE); gl.texParameteri(T, gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL); }
        else filter(T, gl.NEAREST, gl.NEAREST, gl.CLAMP_TO_EDGE);
        gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, T, textures[id + 100], 0);
      } else if (id === 6) { const rb = targets[id].rb = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, rb); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, w, h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, rb); }
      const status = gl.checkFramebufferStatus(gl.FRAMEBUFFER);
      if (status !== gl.FRAMEBUFFER_COMPLETE) { const m = `target ${id} (${w}x${h}, kind ${kind}) incomplete: 0x${status.toString(16)}`; errors.push(m); throw new Error(m); }
    },
    gl_bind(id) { const t = targets[id]; gl.bindFramebuffer(gl.FRAMEBUFFER, t ? t.fb : null); gl.viewport(0, 0, t ? t.w : canvas.width, t ? t.h : canvas.height); },
    gl_clear(r, g, b, a) { gl.depthMask(true); gl.clearColor(r, g, b, a); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); },
    gl_mips(id) { gl.activeTexture(gl.TEXTURE15); gl.bindTexture(gl.TEXTURE_2D, textures[id]); gl.generateMipmap(gl.TEXTURE_2D); },
    gl_volume(id, s, p, n) {
      const T = gl.TEXTURE_3D; make(id, T); const v = f32(p, n), b = new Uint8Array(n); for (let i = 0; i < n; i++) b[i] = Math.max(0, Math.min(255, v[i] * 255 + .5));
      gl.texStorage3D(T, Math.floor(Math.log2(s)) + 1, gl.RGBA8, s, s, s); gl.texSubImage3D(T, 0, 0, 0, 0, s, s, s, gl.RGBA, gl.UNSIGNED_BYTE, b); gl.generateMipmap(T); filter(T, gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR, gl.REPEAT); gl.texParameteri(T, gl.TEXTURE_WRAP_R, gl.REPEAT);
    },
    gl_image(id, s, p, n) {
      const T = gl.TEXTURE_2D; if (!textures[id]) { make(id); gl.texStorage2D(T, Math.floor(Math.log2(s)) + 1, gl.RGBA16F, s, s); filter(T, gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR, gl.REPEAT); }
      gl.activeTexture(gl.TEXTURE15); gl.bindTexture(T, textures[id]); gl.texSubImage2D(T, 0, 0, 0, s, s, gl.RGBA, gl.FLOAT, f32(p, n)); gl.generateMipmap(T);
    },
    gl_mesh(id, vp, vn, ip, n) {
      const vao = gl.createVertexArray(); gl.bindVertexArray(vao); const vb = gl.createBuffer(), ib = gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, vb); gl.bufferData(gl.ARRAY_BUFFER, f32(vp, vn), gl.STATIC_DRAW); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ib); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, u32(ip, n), gl.STATIC_DRAW);
      [[0, 3, 0], [1, 3, 12], [2, 2, 24]].forEach(([l, c, o]) => { gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, c, gl.FLOAT, false, 32, o); });
      gl.bindBuffer(gl.ARRAY_BUFFER, places); for (let i = 0; i < 4; i++) { gl.enableVertexAttribArray(4 + i); gl.vertexAttribPointer(4 + i, 4, gl.FLOAT, false, 64, i * 16); gl.vertexAttribDivisor(4 + i, 1); }
      gl.bindVertexArray(null); meshes[id] = { vao, vb, ib, n };
    },
    gl_draw(id, p, n) { const m = meshes[id]; gl.bindVertexArray(m.vao); gl.bindBuffer(gl.ARRAY_BUFFER, places); gl.bufferData(gl.ARRAY_BUFFER, f32(p, n), gl.STREAM_DRAW); gl.drawElementsInstanced(gl.TRIANGLES, m.n, gl.UNSIGNED_INT, 0, n / 16); },
    gl_points(n) { gl.bindVertexArray(blank); gl.drawArrays(gl.TRIANGLES, 0, n * 6); },
    gl_fill() { gl.bindVertexArray(blank); gl.drawArrays(gl.TRIANGLES, 0, 3); },
    gl_state(depth, blend) {
      if (depth) { gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.depthMask(depth === 1); } else { gl.disable(gl.DEPTH_TEST); gl.depthMask(false); }
      if (blend) { gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.ONE, blend === 1 ? gl.ONE : gl.SRC_ALPHA, gl.ZERO, gl.ONE); } else gl.disable(gl.BLEND);
    },
    // Letters come from the page's font: red is the letter, green a soft halo round it.
    gl_card(p, n) {
      const s = str(p, n); if (s === lastCard) return; lastCard = s; const W = 2048, H = Math.max(1, Math.round(W * (canvas.height || 1) / (canvas.width || 1))), c = new OffscreenCanvas(W, H), x = c.getContext('2d'); x.fillStyle = '#000'; x.fillRect(0, 0, W, H);
      const lines = s.split('|').map(l => [parseFloat(l), l.slice(l.indexOf(' ') + 1)]); const total = lines.reduce((a, l) => a + l[0] * 1.25, 0); let y = H * (.5 - total / 2); x.textAlign = 'center'; x.textBaseline = 'middle';
      const put = (style, blur) => { let yy = y; x.filter = blur ? `blur(${blur}px)` : 'none'; x.fillStyle = style; for (const [k, t] of lines) { const px = k * H; x.font = `${px}px Anton, Impact, sans-serif`; x.letterSpacing = px * (k > .3 ? .05 : k < .1 ? .30 : .16) + 'px'; yy += px * .625; x.fillText(t, W / 2, yy); yy += px * .625; } };
      x.globalCompositeOperation = 'lighter'; put('#0f0', 26); put('#0a0', 8); put('#f00', 0);
      const T = gl.TEXTURE_2D; make(60); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.texImage2D(T, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, c); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.generateMipmap(T); filter(T, gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR, gl.CLAMP_TO_EDGE);
    },
  };
  await fontReady;
  ex = (await WebAssembly.instantiate(wasm, { env })).instance.exports; mem = ex.memory; ex.__wasm_call_ctors?.();
  const N = 128 * 128, room = n => { const p = ex.blood_alloc(n * 4, 16) >>> 0; f32(p, n).fill(0); return [p, n]; };
  const h0 = room(N * 6), tw = room(128), a = room(N * 2), b = room(N * 2), tile = room(N * 4), still = room(16);
  ex.film_start(...h0, ...tw);
  const ensureContext = () => { if (contextLost || gl.isContextLost()) throw new Error('WebGL context lost'); };
  const film = {
    gl, errors, length: ex.film_length(),
    get lost() { return contextLost; },
    resize(w, h, sky = 4096) { ensureContext(); canvas.width = w; canvas.height = h; lastCard = ''; ex.film_resize(w, h, sky, ...still); },
    sub(t, i, n, steps) { ensureContext(); ex.film_frame(t, i, n, canvas.width, canvas.height, steps, ...h0, ...tw, ...a, ...b, ...tile, ...still); },
    develop(t) { ensureContext(); ex.film_develop(t, canvas.width, canvas.height, ...still); },
    frame(t, n = 4, steps = 16) { for (let i = 0; i < n; i++) film.sub(t, i, n, steps); film.develop(t); },
    destroy() {
      canvas.removeEventListener('webglcontextlost', onContextLost);
      for (const k of Object.keys(programs)) {
        const pr = programs[k];
        if (pr.v) gl.deleteShader(pr.v);
        if (pr.f) gl.deleteShader(pr.f);
        if (pr.p) gl.deleteProgram(pr.p);
        delete programs[k];
      }
      for (const k of Object.keys(targets)) {
        const tg = targets[k];
        if (tg.rb) gl.deleteRenderbuffer(tg.rb);
        if (tg.fb) gl.deleteFramebuffer(tg.fb);
        delete targets[k];
      }
      for (const k of Object.keys(textures)) { gl.deleteTexture(textures[k]); delete textures[k]; }
      for (const k of Object.keys(meshes)) {
        const m = meshes[k];
        if (m.vao) gl.deleteVertexArray(m.vao);
        if (m.vb) gl.deleteBuffer(m.vb);
        if (m.ib) gl.deleteBuffer(m.ib);
        delete meshes[k];
      }
      gl.deleteVertexArray(blank);
      gl.deleteBuffer(places);
    },
  };
  return film;
}
