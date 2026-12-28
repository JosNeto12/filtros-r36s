// FILTROS_R36S - filtro generado por la app "Filtros"
#define COLOR __COLOR__
#define EFECTO __EFECTO__
#define FUERZA __FUERZA__
#define SOMBRA __SOMBRA__
#define SUAVE __SUAVE__
#define T0 vec3(__T0__)
#define T1 vec3(__T1__)
#define T2 vec3(__T2__)
#define T3 vec3(__T3__)
#if __VERSION__ >= 130
#define TEX texture
#else
#define TEX texture2D
#endif
#if defined(VERTEX)
#if __VERSION__ >= 130
#define VIN in
#define VOUT out
#else
#define VIN attribute
#define VOUT varying
#endif
VIN vec4 VertexCoord;
VIN vec4 TexCoord;
VOUT vec2 vTex;
VOUT vec2 vSal;
uniform mat4 MVPMatrix;
uniform vec2 OutputSize;
void main() {
  gl_Position = MVPMatrix * VertexCoord;
  vTex = TexCoord.xy;
  // en los juegos verticales la imagen sale girada: el ancho y el alto se cambian
  vSal = abs(MVPMatrix[0][0]) < abs(MVPMatrix[0][1]) ? OutputSize.yx : OutputSize;
}
#elif defined(FRAGMENT)
#ifdef GL_ES
#ifdef GL_FRAGMENT_PRECISION_HIGH
precision highp float;
#else
precision mediump float;
#endif
#endif
#if __VERSION__ >= 130
#define FIN in
out vec4 Color;
#else
#define FIN varying
#define Color gl_FragColor
#endif
FIN vec2 vTex;
FIN vec2 vSal;
uniform sampler2D Texture;
uniform vec2 TextureSize;
uniform vec2 InputSize;
vec3 leer(vec2 p) { return TEX(Texture, clamp(p, vec2(0.5), InputSize - 0.5) / TextureSize).rgb; }
float luz(vec3 c) { return dot(c, vec3(0.299, 0.587, 0.114)); }
vec3 colorear(vec3 c) {
#if COLOR == 1
  float l = clamp(luz(c), 0.0, 1.0) * 3.0;
  return l < 1.0 ? mix(T0, T1, l) : (l < 2.0 ? mix(T1, T2, l - 1.0) : mix(T2, T3, l - 2.0));
#elif COLOR == 2
  c *= c;
  return sqrt(vec3(dot(c, vec3(0.78, 0.17, 0.05)), dot(c, vec3(0.10, 0.72, 0.18)), dot(c, vec3(0.12, 0.20, 0.68))));
#elif COLOR == 3
  c = c * c * (0.35 + 0.65 * c);
  return sqrt(vec3(dot(c, vec3(0.80, 0.16, 0.04)), dot(c, vec3(0.09, 0.74, 0.17)), dot(c, vec3(0.10, 0.20, 0.70))));
#elif COLOR == 4
  c *= c;
  return min(sqrt(vec3(dot(c, vec3(0.88, 0.10, 0.02)), dot(c, vec3(0.05, 0.85, 0.10)), dot(c, vec3(0.05, 0.12, 0.83)))) * 1.04, 1.0);
#elif COLOR == 5
  c = vec3(dot(c, vec3(0.82, 0.13, 0.05)), dot(c, vec3(0.10, 0.78, 0.12)), dot(c, vec3(0.10, 0.18, 0.72)));
  return mix(vec3(0.33, 0.36, 0.33), c, 0.72);
#elif COLOR == 6
  return clamp(mix(vec3(luz(c)), c, 1.35), 0.0, 1.0);
#elif COLOR == 7
  return min(c * vec3(1.07, 1.0, 0.86), 1.0);
#elif COLOR == 8
  return min(c * vec3(0.90, 0.99, 1.09), 1.0);
#elif COLOR == 9
  return vec3(luz(c));
#elif COLOR == 10
  return min(luz(c) * vec3(1.12, 0.98, 0.76), 1.0);
#else
  return c;
#endif
}
// Cuanto de la linea (de grosor g, al final de cada pixel del juego) cae en este pixel de pantalla
vec2 F(vec2 x, float g) { return floor(x) * g + max(fract(x) - (1.0 - g), 0.0); }
vec2 linea(vec2 p, vec2 h, float g) { return (F(p + h, g) - F(p - h, g)) / (2.0 * h); }
void main() {
  vec2 uv = vTex * TextureSize / InputSize;
  float borde = 1.0;
#if EFECTO == 6
  vec2 d = uv * 2.0 - 1.0;
  d *= 1.0 + vec2(0.022, 0.032) * (d.yx * d.yx);
  uv = d * 0.5 + 0.5;
  vec2 m = smoothstep(vec2(0.0), vec2(0.008), uv) * smoothstep(vec2(0.0), vec2(0.008), 1.0 - uv);
  borde = m.x * m.y * (1.0 - 0.16 * dot(d, d) * 0.5);
#endif
  vec2 p = uv * InputSize;
  vec2 esc = max(vSal / InputSize, vec2(1.0));
#if SUAVE == 1
  vec2 q = p;
#else
  vec2 r = 0.5 - 0.5 / esc;
  vec2 c = fract(p) - 0.5;
  vec2 q = floor(p) + (c - clamp(c, -r, r)) * esc + 0.5;
#endif
  vec3 col = leer(q);
#if EFECTO == 7
  col = mix(col, (leer(q - vec2(1.0, 0.0)) + leer(q + vec2(1.0, 0.0))) * 0.5, 0.5 * FUERZA + 0.08);
#endif
#if SOMBRA == 1
  col *= 1.0 - max(luz(col) - luz(leer(q - vec2(0.8))), 0.0) * 0.22;
#endif
  col = colorear(col);
#if EFECTO > 0 && EFECTO != 7
  // si el juego ya casi llena la pantalla no hay lugar para lineas
  float f = FUERZA * smoothstep(1.3, 1.9, esc.y);
#if EFECTO == 1
  col *= 1.0 - f * linea(p, 0.5 / esc, 0.36).y;
#elif EFECTO == 2 || EFECTO == 3
  vec2 k = linea(p, 0.5 / esc, 0.32);
#if EFECTO == 2
#if COLOR == 1
  col = mix(col, T3, f * 0.62 * max(k.x, k.y));
#else
  col = mix(col, vec3(1.0), f * 0.45 * max(k.x, k.y));
#endif
#else
  col *= 1.0 - f * max(k.x, k.y);
#endif
#elif EFECTO == 4
  vec3 s = vec3(linea(p + vec2(0.667, 0.0), 0.5 / esc, 0.334).x, linea(p + vec2(0.333, 0.0), 0.5 / esc, 0.334).x, linea(p, 0.5 / esc, 0.334).x);
  col *= mix(vec3(1.0), s * 1.35 + 0.25, f * 0.75) * (1.0 - f * 0.55 * linea(p, 0.5 / esc, 0.32).y);
  col = min(col * (1.0 + 0.28 * f), 1.0);
#else
  float l = luz(col);
  col *= 1.0 - f * (0.95 - 0.45 * l) * linea(p + vec2(0.0, 0.0), 0.5 / esc, 0.42).y;
  float z = mod(floor(vTex.x * TextureSize.x / InputSize.x * vSal.x), 3.0);
  vec3 mas = z < 0.5 ? vec3(1.0, 0.62, 0.62) : (z < 1.5 ? vec3(0.62, 1.0, 0.62) : vec3(0.62, 0.62, 1.0));
  col = min(col * mix(vec3(1.0), mas, f * 0.6) * (1.0 + 0.38 * f), 1.0);
#endif
#endif
  Color = vec4(col * borde, 1.0);
}
#endif
