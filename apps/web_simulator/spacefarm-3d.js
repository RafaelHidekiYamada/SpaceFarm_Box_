"use strict";

(function exposeSpaceFarm3D(global) {
  const VERTEX_SHADER = `
    attribute vec3 aPosition;
    attribute vec3 aNormal;
    attribute vec2 aUv;
    uniform mat4 uMvp;
    uniform mat4 uModelView;
    varying vec3 vNormal;
    varying vec3 vViewPosition;
    varying vec2 vUv;

    void main() {
      vec4 viewPosition = uModelView * vec4(aPosition, 1.0);
      vViewPosition = viewPosition.xyz;
      vNormal = mat3(uModelView) * aNormal;
      vUv = aUv;
      gl_Position = uMvp * vec4(aPosition, 1.0);
    }
  `;

  const FRAGMENT_SHADER = `
    precision highp float;
    uniform sampler2D uTexture;
    uniform bool uUseTexture;
    uniform vec3 uBaseColor;
    uniform vec3 uLightColor;
    uniform vec3 uRimColor;
    uniform float uAmbient;
    uniform float uAlpha;
    uniform float uMaterialMode;
    varying vec3 vNormal;
    varying vec3 vViewPosition;
    varying vec2 vUv;

    void main() {
      vec3 normal = normalize(vNormal);
      vec3 lightDirection = normalize(vec3(0.72, 0.34, 1.0));
      float diffuse = max(dot(normal, lightDirection), 0.0);
      float backLight = max(dot(normal, normalize(vec3(-0.55, -0.15, 0.45))), 0.0);
      vec3 viewDirection = normalize(-vViewPosition);
      float rim = pow(1.0 - max(dot(normal, viewDirection), 0.0), 3.0);
      vec4 sampled = uUseTexture ? texture2D(uTexture, vUv) : vec4(uBaseColor, 1.0);
      if (uMaterialMode > 0.5 && uMaterialMode < 1.5) {
        float centerVein = pow(max(0.0, 1.0 - abs(vUv.x - 0.5) * 18.0), 3.0);
        float sideVeins = pow(max(0.0, sin(vUv.y * 42.0 + abs(vUv.x - 0.5) * 19.0)), 10.0);
        float organicNoise = sin(vUv.x * 87.0 + vUv.y * 53.0) * sin(vUv.y * 119.0) * 0.025;
        sampled.rgb *= 0.91 + vUv.y * 0.09 + organicNoise;
        sampled.rgb += vec3(0.11, 0.19, 0.08) * centerVein;
        sampled.rgb += vec3(0.035, 0.075, 0.025) * sideVeins * (1.0 - centerVein);
      }
      if (uMaterialMode > 1.5) {
        float soilGrain = sin(vUv.x * 173.0) * sin(vUv.y * 127.0) * 0.07;
        sampled.rgb *= 0.94 + soilGrain;
      }
      vec3 lit = sampled.rgb * (uAmbient + diffuse * 0.92 + backLight * 0.12) * uLightColor;
      lit += uRimColor * rim * 0.34;
      vec3 halfDirection = normalize(lightDirection + viewDirection);
      float specular = pow(max(dot(normal, halfDirection), 0.0), uMaterialMode > 0.5 ? 28.0 : 42.0);
      lit += vec3(specular * (uMaterialMode > 0.5 ? 0.1 : 0.055));
      gl_FragColor = vec4(lit, sampled.a * uAlpha);
    }
  `;

  function mat4Identity() {
    return new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]);
  }

  function clamp01(value) {
    return Math.max(0, Math.min(1, value));
  }

  function smoothstep01(value) {
    const bounded = clamp01(value);
    return bounded * bounded * (3 - 2 * bounded);
  }

  function mat4Multiply(a, b) {
    const out = new Float32Array(16);
    for (let column = 0; column < 4; column += 1) {
      for (let row = 0; row < 4; row += 1) {
        out[column * 4 + row] =
          a[row] * b[column * 4] +
          a[4 + row] * b[column * 4 + 1] +
          a[8 + row] * b[column * 4 + 2] +
          a[12 + row] * b[column * 4 + 3];
      }
    }
    return out;
  }

  function mat4Perspective(fieldOfView, aspect, near, far) {
    const f = 1 / Math.tan(fieldOfView / 2);
    const rangeInverse = 1 / (near - far);
    return new Float32Array([
      f / aspect, 0, 0, 0,
      0, f, 0, 0,
      0, 0, (near + far) * rangeInverse, -1,
      0, 0, near * far * rangeInverse * 2, 0,
    ]);
  }

  function mat4Translate(x, y, z) {
    const matrix = mat4Identity();
    matrix[12] = x;
    matrix[13] = y;
    matrix[14] = z;
    return matrix;
  }

  function createProceduralPlanetTexture(kind) {
    const canvas = document.createElement("canvas");
    canvas.width = 1024;
    canvas.height = 512;
    const context = canvas.getContext("2d");
    const image = context.createImageData(canvas.width, canvas.height);
    const mars = kind === "mars";

    for (let y = 0; y < canvas.height; y += 1) {
      for (let x = 0; x < canvas.width; x += 1) {
        const index = (y * canvas.width + x) * 4;
        const latitude = Math.abs(y / canvas.height - 0.5) * 2;
        const noise =
          Math.sin(x * 0.071 + Math.sin(y * 0.031) * 3.1) * 0.45 +
          Math.sin(y * 0.113 + x * 0.017) * 0.32 +
          Math.sin((x + y) * 0.027) * 0.23;
        const rawGrain = Math.sin(x * 12.9898 + y * 78.233) * 43758.5453;
        const grain = rawGrain - Math.floor(rawGrain) - 0.5;
        if (mars) {
          const dust = 0.72 + noise * 0.13 + grain * 0.08 - latitude * 0.08;
          image.data[index] = 176 * dust;
          image.data[index + 1] = 88 * dust;
          image.data[index + 2] = 52 * dust;
        } else {
          const albedo = 0.72 + noise * 0.1 + grain * 0.075 - latitude * 0.035;
          image.data[index] = 202 * albedo;
          image.data[index + 1] = 205 * albedo;
          image.data[index + 2] = 202 * albedo;
        }
        image.data[index + 3] = 255;
      }
    }
    context.putImageData(image, 0, 0);

    let seed = mars ? 1971 : 1969;
    const random = () => {
      seed = (seed * 1664525 + 1013904223) >>> 0;
      return seed / 4294967296;
    };

    const craterCount = mars ? 130 : 360;
    for (let index = 0; index < craterCount; index += 1) {
      const x = random() * canvas.width;
      const y = random() * canvas.height;
      const radius = 1.1 + Math.pow(random(), 3.2) * (mars ? 15 : 20);
      const gradient = context.createRadialGradient(
        x - radius * 0.22,
        y - radius * 0.25,
        radius * 0.1,
        x,
        y,
        radius,
      );
      gradient.addColorStop(0, mars ? "rgba(71, 34, 25, .34)" : "rgba(45, 49, 51, .34)");
      gradient.addColorStop(0.58, mars ? "rgba(91, 43, 27, .25)" : "rgba(65, 69, 70, .25)");
      gradient.addColorStop(0.76, mars ? "rgba(246, 154, 102, .23)" : "rgba(242, 244, 235, .24)");
      gradient.addColorStop(1, "rgba(255,255,255,0)");
      context.fillStyle = gradient;
      context.beginPath();
      context.arc(x, y, radius, 0, Math.PI * 2);
      context.fill();
    }
    return canvas;
  }

  function mat4Scale(x, y, z) {
    return new Float32Array([x, 0, 0, 0, 0, y, 0, 0, 0, 0, z, 0, 0, 0, 0, 1]);
  }

  function mat4RotateX(angle) {
    const cosine = Math.cos(angle);
    const sine = Math.sin(angle);
    return new Float32Array([
      1, 0, 0, 0,
      0, cosine, sine, 0,
      0, -sine, cosine, 0,
      0, 0, 0, 1,
    ]);
  }

  function mat4RotateY(angle) {
    const cosine = Math.cos(angle);
    const sine = Math.sin(angle);
    return new Float32Array([
      cosine, 0, -sine, 0,
      0, 1, 0, 0,
      sine, 0, cosine, 0,
      0, 0, 0, 1,
    ]);
  }

  function mat4RotateZ(angle) {
    const cosine = Math.cos(angle);
    const sine = Math.sin(angle);
    return new Float32Array([
      cosine, sine, 0, 0,
      -sine, cosine, 0, 0,
      0, 0, 1, 0,
      0, 0, 0, 1,
    ]);
  }

  function compose(...matrices) {
    return matrices.reduce((result, matrix) => mat4Multiply(result, matrix), mat4Identity());
  }

  function compileShader(gl, type, source) {
    const shader = gl.createShader(type);
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) {
      throw new Error(gl.getShaderInfoLog(shader) || "Falha ao compilar shader.");
    }
    return shader;
  }

  function createProgram(gl) {
    const program = gl.createProgram();
    gl.attachShader(program, compileShader(gl, gl.VERTEX_SHADER, VERTEX_SHADER));
    gl.attachShader(program, compileShader(gl, gl.FRAGMENT_SHADER, FRAGMENT_SHADER));
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
      throw new Error(gl.getProgramInfoLog(program) || "Falha ao vincular shaders.");
    }
    return program;
  }

  function createSphere(segments = 112, rings = 72) {
    const positions = [];
    const normals = [];
    const uvs = [];
    const indices = [];

    for (let ring = 0; ring <= rings; ring += 1) {
      const v = ring / rings;
      const latitude = v * Math.PI;
      const sinLatitude = Math.sin(latitude);
      const cosLatitude = Math.cos(latitude);
      for (let segment = 0; segment <= segments; segment += 1) {
        const u = segment / segments;
        const longitude = u * Math.PI * 2;
        const x = -Math.cos(longitude) * sinLatitude;
        const y = cosLatitude;
        const z = Math.sin(longitude) * sinLatitude;
        positions.push(x, y, z);
        normals.push(x, y, z);
        uvs.push(u, 1 - v);
      }
    }

    for (let ring = 0; ring < rings; ring += 1) {
      for (let segment = 0; segment < segments; segment += 1) {
        const first = ring * (segments + 1) + segment;
        const second = first + segments + 1;
        indices.push(first, second, first + 1, second, second + 1, first + 1);
      }
    }
    return { positions, normals, uvs, indices };
  }

  function createCube() {
    const faces = [
      [[-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1], [0, 0, 1]],
      [[1, -1, -1], [-1, -1, -1], [-1, 1, -1], [1, 1, -1], [0, 0, -1]],
      [[-1, 1, 1], [1, 1, 1], [1, 1, -1], [-1, 1, -1], [0, 1, 0]],
      [[-1, -1, -1], [1, -1, -1], [1, -1, 1], [-1, -1, 1], [0, -1, 0]],
      [[1, -1, 1], [1, -1, -1], [1, 1, -1], [1, 1, 1], [1, 0, 0]],
      [[-1, -1, -1], [-1, -1, 1], [-1, 1, 1], [-1, 1, -1], [-1, 0, 0]],
    ];
    const positions = [];
    const normals = [];
    const uvs = [];
    const indices = [];
    faces.forEach((face, faceIndex) => {
      face.slice(0, 4).forEach((position, index) => {
        positions.push(...position);
        normals.push(...face[4]);
        uvs.push(index === 1 || index === 2 ? 1 : 0, index >= 2 ? 1 : 0);
      });
      const offset = faceIndex * 4;
      indices.push(offset, offset + 1, offset + 2, offset, offset + 2, offset + 3);
    });
    return { positions, normals, uvs, indices };
  }

  function createCylinder(segments = 24) {
    const positions = [];
    const normals = [];
    const uvs = [];
    const indices = [];
    for (let index = 0; index <= segments; index += 1) {
      const angle = (index / segments) * Math.PI * 2;
      const x = Math.cos(angle);
      const z = Math.sin(angle);
      positions.push(x, -0.5, z, x, 0.5, z);
      normals.push(x, 0, z, x, 0, z);
      uvs.push(index / segments, 0, index / segments, 1);
    }
    for (let index = 0; index < segments; index += 1) {
      const offset = index * 2;
      indices.push(offset, offset + 1, offset + 2, offset + 1, offset + 3, offset + 2);
    }
    return { positions, normals, uvs, indices };
  }

  function createDisc(segments = 48) {
    const positions = [0, 0, 0];
    const normals = [0, 1, 0];
    const uvs = [0.5, 0.5];
    const indices = [];
    for (let index = 0; index <= segments; index += 1) {
      const angle = (index / segments) * Math.PI * 2;
      const x = Math.cos(angle);
      const z = Math.sin(angle);
      positions.push(x, 0, z);
      normals.push(0, 1, 0);
      uvs.push(x * 0.5 + 0.5, z * 0.5 + 0.5);
    }
    for (let index = 1; index <= segments; index += 1) {
      indices.push(0, index + 1, index);
    }
    return { positions, normals, uvs, indices };
  }

  function createLeaf(lengthSegments = 24, widthSegments = 12, morphology = "broad") {
    const positions = [];
    const normals = [];
    const uvs = [];
    const indices = [];
    for (let lengthIndex = 0; lengthIndex <= lengthSegments; lengthIndex += 1) {
      const t = lengthIndex / lengthSegments;
      const baseEnvelope = Math.pow(Math.sin(Math.PI * t), morphology === "arabidopsis" ? 0.88 : 0.72);
      const tipBias = morphology === "arabidopsis" ? 0.55 + t * 0.62 : 1;
      const serration = morphology === "arabidopsis"
        ? 1 + Math.sin(t * Math.PI * 9) * 0.065 * Math.sin(Math.PI * t)
        : 1;
      const widthEnvelope = baseEnvelope * tipBias * serration;
      for (let widthIndex = 0; widthIndex <= widthSegments; widthIndex += 1) {
        const side = (widthIndex / widthSegments) * 2 - 1;
        const x = side * widthEnvelope;
        const y = t;
        const centralFold = (1 - Math.abs(side)) * (morphology === "arabidopsis" ? 0.13 : 0.08);
        const z = Math.sin(Math.PI * t) * 0.2 + centralFold - side * side * 0.065;
        positions.push(x, y, z);
        const nx = -side * 0.16;
        const ny = -Math.cos(Math.PI * t) * 0.1;
        const nz = 1;
        const normalLength = Math.hypot(nx, ny, nz);
        normals.push(nx / normalLength, ny / normalLength, nz / normalLength);
        uvs.push((side + 1) / 2, t);
      }
    }
    for (let lengthIndex = 0; lengthIndex < lengthSegments; lengthIndex += 1) {
      for (let widthIndex = 0; widthIndex < widthSegments; widthIndex += 1) {
        const first = lengthIndex * (widthSegments + 1) + widthIndex;
        const second = first + widthSegments + 1;
        indices.push(first, second, first + 1, second, second + 1, first + 1);
      }
    }
    return { positions, normals, uvs, indices };
  }

  class WebGLScene {
    constructor(canvas) {
      this.canvas = canvas;
      this.gl = canvas.getContext("webgl", {
        alpha: true,
        antialias: true,
        powerPreference: "high-performance",
      });
      if (!this.gl) throw new Error("WebGL indisponível.");
      this.program = createProgram(this.gl);
      this.locations = {
        position: this.gl.getAttribLocation(this.program, "aPosition"),
        normal: this.gl.getAttribLocation(this.program, "aNormal"),
        uv: this.gl.getAttribLocation(this.program, "aUv"),
        mvp: this.gl.getUniformLocation(this.program, "uMvp"),
        modelView: this.gl.getUniformLocation(this.program, "uModelView"),
        texture: this.gl.getUniformLocation(this.program, "uTexture"),
        useTexture: this.gl.getUniformLocation(this.program, "uUseTexture"),
        baseColor: this.gl.getUniformLocation(this.program, "uBaseColor"),
        lightColor: this.gl.getUniformLocation(this.program, "uLightColor"),
        rimColor: this.gl.getUniformLocation(this.program, "uRimColor"),
        ambient: this.gl.getUniformLocation(this.program, "uAmbient"),
        alpha: this.gl.getUniformLocation(this.program, "uAlpha"),
        materialMode: this.gl.getUniformLocation(this.program, "uMaterialMode"),
      };
      this.meshCache = new Map();
      this.textureCache = new Map();
      this.running = true;
      this.lastWidth = 0;
      this.lastHeight = 0;
      this.gl.enable(this.gl.DEPTH_TEST);
      this.gl.enable(this.gl.CULL_FACE);
      this.gl.enable(this.gl.BLEND);
      this.gl.blendFunc(this.gl.SRC_ALPHA, this.gl.ONE_MINUS_SRC_ALPHA);
      this.animate = this.animate.bind(this);
      requestAnimationFrame(this.animate);
    }

    createMesh(name, geometry) {
      if (this.meshCache.has(name)) return this.meshCache.get(name);
      const gl = this.gl;
      const mesh = {
        positionBuffer: gl.createBuffer(),
        normalBuffer: gl.createBuffer(),
        uvBuffer: gl.createBuffer(),
        indexBuffer: gl.createBuffer(),
        count: geometry.indices.length,
      };
      gl.bindBuffer(gl.ARRAY_BUFFER, mesh.positionBuffer);
      gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(geometry.positions), gl.STATIC_DRAW);
      gl.bindBuffer(gl.ARRAY_BUFFER, mesh.normalBuffer);
      gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(geometry.normals), gl.STATIC_DRAW);
      gl.bindBuffer(gl.ARRAY_BUFFER, mesh.uvBuffer);
      gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(geometry.uvs), gl.STATIC_DRAW);
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, mesh.indexBuffer);
      gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint16Array(geometry.indices), gl.STATIC_DRAW);
      this.meshCache.set(name, mesh);
      return mesh;
    }

    loadTexture(path) {
      if (this.textureCache.has(path)) return this.textureCache.get(path);
      const gl = this.gl;
      const record = { texture: gl.createTexture(), ready: false };
      this.textureCache.set(path, record);
      gl.bindTexture(gl.TEXTURE_2D, record.texture);
      gl.texImage2D(
        gl.TEXTURE_2D,
        0,
        gl.RGBA,
        1,
        1,
        0,
        gl.RGBA,
        gl.UNSIGNED_BYTE,
        new Uint8Array([108, 116, 124, 255]),
      );
      const upload = (source) => {
        gl.bindTexture(gl.TEXTURE_2D, record.texture);
        gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, source);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.REPEAT);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
        gl.generateMipmap(gl.TEXTURE_2D);
        record.ready = true;
        this.onTextureReady?.(path);
      };
      const uploadFallback = () => {
        upload(createProceduralPlanetTexture(path.includes("mars") ? "mars" : "moon"));
      };
      const image = new Image();
      image.onload = () => {
        try {
          const maxSize = Math.min(gl.getParameter(gl.MAX_TEXTURE_SIZE), 4096);
          let source = image;
          if (image.width > maxSize) {
            const scaler = document.createElement("canvas");
            scaler.width = maxSize;
            scaler.height = Math.round(image.height * (maxSize / image.width));
            const context = scaler.getContext("2d");
            context.drawImage(image, 0, 0, scaler.width, scaler.height);
            source = scaler;
          }
          upload(source);
        } catch (error) {
          console.warn(`Texture ${path} was blocked; using procedural fallback.`, error);
          uploadFallback();
        }
      };
      image.onerror = uploadFallback;
      image.src = path;
      return record;
    }

    resize() {
      const ratio = Math.min(window.devicePixelRatio || 1, 2);
      const width = Math.max(1, Math.floor(this.canvas.clientWidth * ratio));
      const height = Math.max(1, Math.floor(this.canvas.clientHeight * ratio));
      if (width !== this.lastWidth || height !== this.lastHeight) {
        this.canvas.width = width;
        this.canvas.height = height;
        this.lastWidth = width;
        this.lastHeight = height;
        this.gl.viewport(0, 0, width, height);
      }
      return width / height;
    }

    beginFrame(clearColor = [0, 0, 0, 0]) {
      const aspect = this.resize();
      this.gl.clearColor(...clearColor);
      this.gl.clear(this.gl.COLOR_BUFFER_BIT | this.gl.DEPTH_BUFFER_BIT);
      this.gl.useProgram(this.program);
      return mat4Perspective(Math.PI / 4, aspect, 0.1, 100);
    }

    drawMesh(mesh, projection, modelView, material = {}) {
      const gl = this.gl;
      const locations = this.locations;
      const bindAttribute = (buffer, location, size) => {
        gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
        gl.enableVertexAttribArray(location);
        gl.vertexAttribPointer(location, size, gl.FLOAT, false, 0, 0);
      };
      bindAttribute(mesh.positionBuffer, locations.position, 3);
      bindAttribute(mesh.normalBuffer, locations.normal, 3);
      bindAttribute(mesh.uvBuffer, locations.uv, 2);
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, mesh.indexBuffer);
      gl.uniformMatrix4fv(locations.modelView, false, modelView);
      gl.uniformMatrix4fv(locations.mvp, false, mat4Multiply(projection, modelView));
      gl.uniform3fv(locations.baseColor, material.color || [0.7, 0.75, 0.8]);
      gl.uniform3fv(locations.lightColor, material.lightColor || [1, 0.98, 0.94]);
      gl.uniform3fv(locations.rimColor, material.rimColor || [0.23, 0.72, 1]);
      gl.uniform1f(locations.ambient, material.ambient ?? 0.15);
      gl.uniform1f(locations.alpha, material.alpha ?? 1);
      gl.uniform1f(locations.materialMode, material.mode ?? 0);
      const texture = material.texture;
      gl.uniform1i(locations.useTexture, texture ? 1 : 0);
      if (texture) {
        gl.activeTexture(gl.TEXTURE0);
        gl.bindTexture(gl.TEXTURE_2D, texture.texture);
        gl.uniform1i(locations.texture, 0);
      }
      if (material.doubleSided) gl.disable(gl.CULL_FACE);
      else gl.enable(gl.CULL_FACE);
      gl.drawElements(gl.TRIANGLES, mesh.count, gl.UNSIGNED_SHORT, 0);
      gl.enable(gl.CULL_FACE);
    }

    animate(time) {
      if (!this.running) return;
      this.render(time * 0.001);
      requestAnimationFrame(this.animate);
    }
  }

  class PlanetRenderer extends WebGLScene {
    constructor(canvas, options = {}) {
      super(canvas);
      this.environment = "moon";
      this.rotationX = -0.08;
      this.rotationY = -0.2;
      this.zoom = 1;
      this.autoRotation = true;
      this.sphere = this.createMesh("sphere", createSphere());
      this.cube = this.createMesh("cube", createCube());
      this.textures = {
        moon: this.loadTexture(options.moonTexture || "assets/moon_8k_color_hq.jpg"),
        mars: this.loadTexture(options.marsTexture || "assets/mars_8k_color_hq.jpg"),
      };
      this.onTextureReady = () => {
        options.onReady?.();
      };
    }

    setEnvironment(environment) {
      this.environment = environment;
    }

    setView(rotationX, rotationY, zoom) {
      this.rotationX = rotationX * Math.PI / 180;
      this.rotationY = rotationY * Math.PI / 180;
      this.zoom = zoom;
    }

    setInteracting(interacting) {
      if (interacting) this.autoRotation = false;
    }

    drawStation(projection, time, gateway = false) {
      const baseView = compose(
        mat4Translate(0, 0, -5.2 / this.zoom),
        mat4RotateX(this.rotationX),
        mat4RotateY(this.rotationY + time * 0.06),
        mat4RotateZ(gateway ? 0.28 : -0.18),
      );
      const silver = { color: [0.62, 0.73, 0.8], rimColor: [0.15, 0.75, 1], ambient: 0.24 };
      const solar = { color: gateway ? [0.18, 0.48, 0.72] : [0.08, 0.32, 0.58], rimColor: [0.15, 0.68, 1], ambient: 0.2 };
      this.drawMesh(this.cube, projection, compose(baseView, mat4Scale(0.52, 0.38, 0.45)), silver);
      this.drawMesh(this.cube, projection, compose(baseView, mat4Translate(-1.45, 0, 0), mat4Scale(0.95, 0.08, 0.5)), solar);
      this.drawMesh(this.cube, projection, compose(baseView, mat4Translate(1.45, 0, 0), mat4Scale(0.95, 0.08, 0.5)), solar);
      this.drawMesh(this.cube, projection, compose(baseView, mat4Translate(0, 0.75, 0), mat4Scale(0.11, 0.55, 0.11)), silver);
      if (gateway) {
        this.drawMesh(this.cube, projection, compose(baseView, mat4Translate(0, -0.8, 0), mat4Scale(0.26, 0.5, 0.26)), silver);
      }
    }

    render(time) {
      const projection = this.beginFrame([0, 0, 0, 0]);
      if (this.autoRotation) this.rotationY += 0.00045;
      if (this.environment === "iss" || this.environment === "gateway") {
        this.drawStation(projection, time, this.environment === "gateway");
        return;
      }

      const modelView = compose(
        mat4Translate(0, 0, -3.25 / this.zoom),
        mat4RotateX(this.rotationX),
        mat4RotateY(this.rotationY),
      );
      const materials = {
        moon: {
          texture: this.textures.moon,
          color: [0.7, 0.72, 0.74],
          lightColor: [1.04, 1.02, 0.98],
          rimColor: [0.25, 0.7, 1],
          ambient: 0.09,
        },
        mars: {
          texture: this.textures.mars,
          color: [0.78, 0.35, 0.19],
          lightColor: [1.06, 0.85, 0.7],
          rimColor: [1, 0.3, 0.12],
          ambient: 0.12,
        },
        europa: {
          color: [0.72, 0.83, 0.85],
          lightColor: [0.9, 0.97, 1.05],
          rimColor: [0.3, 0.8, 1],
          ambient: 0.18,
        },
      };
      this.drawMesh(this.sphere, projection, modelView, materials[this.environment] || materials.moon);
    }
  }

  class PlantRenderer extends WebGLScene {
    constructor(canvas) {
      super(canvas);
      this.growth = 0.45;
      this.targetGrowth = 0.45;
      this.crop = "lettuce";
      this.day = 11;
      this.targetDay = 11;
      this.conditions = { validated: false, stress: 8, hydration: 60 };
      this.rotation = -0.35;
      this.lastRenderTime = 0;
      this.cylinder = this.createMesh("cylinder", createCylinder());
      this.disc = this.createMesh("disc", createDisc());
      this.leaf = this.createMesh("leaf", createLeaf());
      this.arabidopsisLeaf = this.createMesh("arabidopsis-leaf", createLeaf(28, 14, "arabidopsis"));
      this.fruit = this.createMesh("fruit", createSphere(28, 18));
    }

    setGrowth(growth, crop, day, conditions = {}) {
      this.targetGrowth = Math.max(0.01, Math.min(1, growth));
      this.crop = crop;
      this.targetDay = day;
      this.conditions = { ...this.conditions, ...conditions };
    }

    drawPlant(projection, time) {
      const growth = this.growth;
      const stress = clamp01((this.conditions.stress || 0) / 100);
      const hydration = clamp01((this.conditions.hydration || 60) / 100);
      const camera = compose(
        mat4Translate(0, -0.28, -4.15),
        mat4RotateX(-0.28),
        mat4RotateY(this.rotation + Math.sin(time * 0.2) * 0.1),
      );
      const potMaterial = {
        color: [0.09, 0.16, 0.18],
        lightColor: [0.72, 0.88, 0.9],
        rimColor: [0.08, 0.66, 0.72],
        ambient: 0.2,
      };
      const soilMaterial = {
        color: [0.14 + hydration * 0.045, 0.075 + hydration * 0.028, 0.035],
        lightColor: [0.78, 0.68, 0.55],
        rimColor: [0.08, 0.3, 0.2],
        ambient: 0.24,
        mode: 2,
      };
      const stemMaterial = {
        color: [0.12, 0.48, 0.22],
        lightColor: [0.82, 1.05, 0.84],
        rimColor: [0.18, 1, 0.54],
        ambient: 0.18,
      };
      const rootMaterial = {
        color: [0.56, 0.42, 0.23],
        lightColor: [0.9, 0.76, 0.57],
        rimColor: [0.4, 0.28, 0.1],
        ambient: 0.21,
      };
      const fruitMaterial = {
        color: this.crop === "strawberry" ? [0.82, 0.06, 0.08] : [0.9, 0.16, 0.08],
        lightColor: [1.06, 0.76, 0.68],
        rimColor: [1, 0.32, 0.18],
        ambient: 0.2,
      };
      const seedMaterial = {
        color: [0.39, 0.23, 0.1],
        lightColor: [0.9, 0.73, 0.5],
        rimColor: [0.3, 0.2, 0.08],
        ambient: 0.25,
      };

      this.drawMesh(
        this.cylinder,
        projection,
        compose(camera, mat4Translate(0, -1.08, 0), mat4Scale(1.18, 0.6, 1.18)),
        potMaterial,
      );
      this.drawMesh(
        this.disc,
        projection,
        compose(camera, mat4Translate(0, -0.765, 0), mat4Scale(1.12, 1, 1.12)),
        soilMaterial,
      );

      if (growth < 0.075) {
        this.drawMesh(
          this.fruit,
          projection,
          compose(
            camera,
            mat4Translate(0, -0.69 + growth * 0.28, 0),
            mat4RotateZ(0.42),
            mat4Scale(0.13, 0.085, 0.1),
          ),
          seedMaterial,
        );
      }

      const arabidopsis = this.crop === "arabidopsis";
      const rosette = arabidopsis || this.crop === "lettuce" || this.crop === "microgreens";
      const stemHeight = rosette ? 0.05 + growth * (arabidopsis ? 0.62 : 0.86) : 0.18 + growth * 2.25;
      if (growth > 0.035) {
        this.drawMesh(
          this.cylinder,
          projection,
          compose(
            camera,
            mat4Translate(0, -0.76 + stemHeight / 2, 0),
            mat4Scale(0.035 + growth * 0.035, stemHeight, 0.035 + growth * 0.035),
          ),
          stemMaterial,
        );
      }

      const maxLeaves = arabidopsis ? 22 : rosette ? 18 : 14;
      const leafMesh = arabidopsis ? this.arabidopsisLeaf : this.leaf;
      for (let index = 0; index < maxLeaves; index += 1) {
        const emergenceThreshold = 0.045 + (index / maxLeaves) * 0.78;
        const emergence = smoothstep01((growth - emergenceThreshold) / 0.16);
        if (emergence <= 0.002) continue;
        const tier = index / Math.max(maxLeaves - 1, 1);
        const age = 1 - tier;
        const angle = index * 2.399 + time * 0.025;
        const sideScale = (
          (arabidopsis ? 0.23 : 0.31) +
          growth * (arabidopsis ? 0.57 : rosette ? 0.75 : 0.5)
        ) * (1 - tier * (rosette ? 0.16 : 0.3)) * emergence;
        const height = rosette
          ? -0.705 + stemHeight * (0.08 + tier * (arabidopsis ? 0.34 : 0.48))
          : -0.65 + stemHeight * (0.2 + tier * 0.72);
        const sway = Math.sin(time * 0.72 + index) * (0.018 + hydration * 0.012);
        const stressTint = stress * age * clamp01((this.day - 12) / 8);
        const leafMaterial = {
          color: [
            0.07 + stressTint * 0.23,
            (arabidopsis ? 0.44 : this.crop === "tomato" ? 0.39 : 0.52) - stressTint * 0.16,
            0.12 - stressTint * 0.035,
          ],
          lightColor: [0.82 + tier * 0.08, 1.02, 0.8],
          rimColor: [0.12, 0.92, 0.45],
          ambient: 0.19,
          mode: 1,
          doubleSided: true,
        };
        const model = compose(
          camera,
          mat4Translate(0, height, 0),
          mat4RotateY(angle),
          mat4RotateZ((index % 2 ? -1 : 1) * ((rosette ? 1.16 : 0.83) + sway)),
          mat4RotateX(rosette ? -0.56 + tier * 0.22 : -0.28),
          mat4Scale(
            sideScale,
            ((arabidopsis ? 0.72 : rosette ? 0.96 : 0.78) + growth * 0.72) * emergence,
            sideScale,
          ),
        );
        this.drawMesh(leafMesh, projection, model, leafMaterial);
      }

      if ((this.crop === "tomato" || this.crop === "strawberry") && growth > 0.52) {
        const fruitCount = Math.max(2, Math.floor((growth - 0.42) * 8));
        for (let index = 0; index < fruitCount; index += 1) {
          const angle = index * 2.13 + 0.8;
          const height = -0.08 + (index % 3) * 0.42;
          const radius = 0.1 + growth * (this.crop === "tomato" ? 0.11 : 0.075);
          this.drawMesh(
            this.fruit,
            projection,
            compose(
              camera,
              mat4Translate(Math.cos(angle) * 0.38, height, Math.sin(angle) * 0.38),
              mat4Scale(radius, radius * (this.crop === "strawberry" ? 1.18 : 1), radius),
            ),
            fruitMaterial,
          );
        }
      }

      const rootCount = arabidopsis ? 11 : 8;
      for (let index = 0; index < rootCount; index += 1) {
        const emergence = smoothstep01((growth - index * 0.035) / 0.22);
        if (emergence <= 0.002) continue;
        const angle = (index / rootCount) * Math.PI * 2;
        const rootLength = (0.18 + growth * (0.38 + (index % 3) * 0.1)) * emergence;
        const model = compose(
          camera,
          mat4Translate(Math.cos(angle) * 0.13, -0.83, Math.sin(angle) * 0.13),
          mat4RotateY(-angle),
          mat4RotateZ(Math.PI - 0.42 + (index % 2) * 0.16),
          mat4Scale(0.012 + emergence * 0.008, rootLength, 0.012 + emergence * 0.008),
        );
        this.drawMesh(this.cylinder, projection, model, rootMaterial);
      }
    }

    render(time) {
      const delta = this.lastRenderTime ? Math.min(time - this.lastRenderTime, 0.1) : 0.016;
      this.lastRenderTime = time;
      const response = 1 - Math.exp(-delta * 4.6);
      this.growth += (this.targetGrowth - this.growth) * response;
      this.day += (this.targetDay - this.day) * response;
      const projection = this.beginFrame([0, 0, 0, 0]);
      this.drawPlant(projection, time);
    }
  }

  global.SpaceFarm3D = {
    PlanetRenderer,
    PlantRenderer,
  };
})(window);
