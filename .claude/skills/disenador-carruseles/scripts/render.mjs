#!/usr/bin/env node
// Renderiza un carrusel a JPEG 1080x1350 a partir de <carpeta>/carrusel.json
// Uso: node render.mjs contenido/<ruta-del-post>
// Tipos de slide: portada, portada-lista, portada-collage, portada-infografia, especie, texto, mapa, conservacion, cierre (ver ../SKILL.md)
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

// require() encuentra playwright aunque esté instalado de forma global (NODE_PATH)
const { chromium } = createRequire(import.meta.url)('playwright');
const AQUI = path.dirname(fileURLToPath(import.meta.url));
const RAIZ = path.resolve(AQUI, '../../../..');
const CSS = path.resolve(AQUI, '../plantillas/estilo.css');

const carpeta = path.resolve(process.argv[2] || '.');
const spec = JSON.parse(fs.readFileSync(path.join(carpeta, 'carrusel.json'), 'utf8'));
const esc = (s = '') => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const url = (p) => {
  if (!p) return '';
  const abs = path.resolve(carpeta, p);
  if (!fs.existsSync(abs)) throw new Error(`No existe el archivo: ${p}`);
  return pathToFileURL(abs).href;
};
const UICN = ['LC', 'NT', 'VU', 'EN', 'CR', 'EW', 'EX'];
const UICN_NOMBRE = {
  es: { LC: 'Preocupación menor', NT: 'Casi amenazada', VU: 'Vulnerable', EN: 'En peligro', CR: 'En peligro crítico', EW: 'Extinta en estado silvestre', EX: 'Extinta', DD: 'Datos insuficientes', NE: 'No evaluada' },
  en: { LC: 'Least Concern', NT: 'Near Threatened', VU: 'Vulnerable', EN: 'Endangered', CR: 'Critically Endangered', EW: 'Extinct in the Wild', EX: 'Extinct', DD: 'Data Deficient', NE: 'Not Evaluated' },
  pt: { LC: 'Pouco preocupante', NT: 'Quase ameaçada', VU: 'Vulnerável', EN: 'Em perigo', CR: 'Criticamente em perigo', EW: 'Extinta na natureza', EX: 'Extinta', DD: 'Dados insuficientes', NE: 'Não avaliada' },
};
const idiomas = spec.idiomas || ['es'];
const [L1, L2] = idiomas;
// Texto principal y traducción. Campos: texto / texto_en / texto_pt
const t = (s, campo) => s[L1 === 'es' ? campo : `${campo}_${L1}`] ?? s[campo];
const tr = (s, campo) => (L2 ? s[`${campo}_${L2}`] : undefined);
const trP = (s, campo, cls = 'traduccion') => (tr(s, campo) ? `<p class="${cls}">${esc(tr(s, campo))}</p>` : '');

const rutaLogo = path.resolve(RAIZ, spec.logo || 'marca/logo.png');
const hayLogo = fs.existsSync(rutaLogo);
const logo = pathToFileURL(rutaLogo).href;
const handle = esc(spec.handle || '@americaendemica');

const pie = (s, i, n) => {
  if (s.tipo === 'portada-collage' || s.tipo === 'portada-infografia') return '';
  if (s.tipo === 'portada' || s.tipo === 'portada-lista') {
    return `${hayLogo ? `<img class="logo-esquina" src="${logo}">` : ''}
      <div class="pie" style="right:200px"><div class="credito" style="text-align:left;max-width:100%">${esc(s.credito || '')}</div></div>`;
  }
  return `<div class="pie">
      <div class="marca">${hayLogo ? `<img src="${logo}">` : ''}${handle}</div>
      <div class="credito">${esc(s.credito || '')}</div>
    </div>`;
};
const fondo = (s, velo = 'velo-abajo') =>
  s.foto ? `<div class="foto" data-cara="${s.cara || ''}" data-zoom="${s.zoom || 1}" style="background-image:url('${url(s.foto)}');background-position:${s.encuadre || 'center'}"></div><div class="${velo}"></div>` : '';
const bloqueTexto = (s, cls = '') => `
  ${t(s, 'etiqueta') ? `<div class="etiqueta">${esc(t(s, 'etiqueta'))}</div>` : ''}
  ${t(s, 'titulo') ? `<h2>${esc(t(s, 'titulo'))}</h2>` : ''}
  ${t(s, 'texto') ? `<p class="texto ${cls}" style="margin-top:${t(s, 'titulo') ? 28 : 0}px">${esc(t(s, 'texto'))}</p>` : ''}
  ${trP(s, 'texto')}`;
const tituloDoc = (s) => `
  <div class="titulo-doc ${s.invertido ? 'invertido' : ''}"${s.titulo_px ? ` style="font-size:${s.titulo_px}px"` : ''}>
    <span class="l1">${esc(t(s, 'titulo'))}</span>
    ${t(s, 'titulo2') ? `<span class="l2">${esc(t(s, 'titulo2'))}</span>` : ''}
  </div>
  ${tr(s, 'titulo') ? `<p class="traduccion">${esc(tr(s, 'titulo'))} ${esc(tr(s, 'titulo2') || '')}</p>` : ''}`;

// Fuegos artificiales decorativos (opcional): s.fuegos = [{x, y, r, color}] en px de la slide (1080x1350)
const fuegos = (s) => {
  if (!Array.isArray(s.fuegos) || !s.fuegos.length) return '';
  const g = s.fuegos.map(({ x, y, r = 120, color = '#F2C94C', rayos = 18 }) => {
    let out = '';
    for (let i = 0; i < rayos; i++) {
      const a = (i / rayos) * Math.PI * 2;
      const x1 = x + Math.cos(a) * r * 0.28, y1 = y + Math.sin(a) * r * 0.28;
      const x2 = x + Math.cos(a) * r, y2 = y + Math.sin(a) * r;
      out += `<line x1="${x1.toFixed(1)}" y1="${y1.toFixed(1)}" x2="${x2.toFixed(1)}" y2="${y2.toFixed(1)}" stroke="${color}" stroke-width="${(r / 40).toFixed(1)}" stroke-linecap="round"/>`;
      out += `<circle cx="${(x + Math.cos(a) * r * 1.12).toFixed(1)}" cy="${(y + Math.sin(a) * r * 1.12).toFixed(1)}" r="${(r / 28).toFixed(1)}" fill="${color}"/>`;
    }
    return `<g opacity="0.95" style="filter:drop-shadow(0 0 ${Math.round(r / 8)}px ${color})">${out}<circle cx="${x}" cy="${y}" r="${(r / 16).toFixed(1)}" fill="#FFF8E1"/></g>`;
  }).join('');
  return `<svg style="position:absolute;inset:0;width:100%;height:100%;pointer-events:none;z-index:2" viewBox="0 0 1080 1350">${g}</svg>`;
};

const PLANTILLAS = {
  // Una especie: foto a sangre + título en 2 líneas (blanco + amarillo)
  portada: (s) => `${fondo(s)}${fuegos(s)}
    <div class="contenido portada-centro">
      ${t(s, 'etiqueta') ? `<div class="etiqueta">${esc(t(s, 'etiqueta'))}</div>` : ''}
      ${tituloDoc(s)}
      ${s.cientifico ? `<p class="cientifico">${esc(s.cientifico)}</p>` : ''}
    </div>`,
  // Varias especies: mosaico de 2–6 fotos + título + chips de países
  'portada-lista': (s) => `
    <div class="mosaico n${s.fotos.length}">${s.fotos.map((f) => `<div data-cara="${f.cara || ''}" data-zoom="${f.zoom || 1}" style="background-image:url('${url(f.foto || f)}');background-position:${f.encuadre || 'center'}"></div>`).join('')}</div>
    <div class="velo-abajo" style="background:linear-gradient(180deg, rgba(14,36,10,0) 66%, rgba(14,36,10,.82) 80%, rgba(14,36,10,.96) 100%)"></div>
    <div class="contenido portada-centro">
      ${t(s, 'etiqueta') ? `<div class="etiqueta">${esc(t(s, 'etiqueta'))}</div>` : ''}
      ${tituloDoc(s)}
      ${s.paises ? `<div class="chips">${s.paises.map((p) => `<span class="chip">${esc(p)}</span>`).join('')}</div>` : ''}
    </div>`,

  // Portada de varias especies, estilo collage (ref. 04): recortes alrededor de un título serif grande
  'portada-collage': (s) => {
    // Todos los huecos quedan DENTRO del lienzo (margen 24 px): nunca se corta ningún animal (ni la cabeza)
    const SLOTS = [
      { x: 24, y: 24, w: 440, h: 410 }, { x: 600, y: 24, w: 456, h: 410 },
      { x: 24, y: 880, w: 440, h: 420 }, { x: 616, y: 870, w: 440, h: 430 },
      { x: 365, y: 1040, w: 350, h: 260 }, { x: 370, y: 120, w: 340, h: 290 },
      { x: 24, y: 490, w: 260, h: 330 }, { x: 796, y: 490, w: 260, h: 330 },
    ];
    const M = 24, W = 1080, H = 1350;
    const dentro = (p) => {
      const w = Math.min(p.w, W - 2 * M), h = Math.min(p.h, H - 2 * M);
      return { ...p, w, h, x: Math.min(Math.max(p.x, M), W - M - w), y: Math.min(Math.max(p.y, M), H - M - h) };
    };
    const items = s.especies.map((e, i) => {
      const p = dentro({ ...SLOTS[i % SLOTS.length], ...(e.pos || {}) });
      return `<div class="recorte" style="left:${p.x}px;top:${p.y}px;width:${p.w}px;height:${p.h}px;z-index:${p.z || 1}">
        <img src="${url(e.recorte)}" style="${e.voltear ? 'transform:scaleX(-1);' : ''}object-position:${e.alinear || 'center'}"></div>`;
    }).join('');
    return `<div class="fondo-crema"></div>${items}
      <div class="titulo-collage">${esc(t(s, 'titulo'))}${t(s, 'titulo2') ? `<br>${esc(t(s, 'titulo2'))}` : ''}</div>
      ${tr(s, 'titulo') ? `<p class="traduccion-collage">${esc(tr(s, 'titulo'))} ${esc(tr(s, 'titulo2') || '')}</p>` : ''}
      <div class="handle-collage">${handle}</div>`;
  },
  // Portada de varias especies, estilo infografía (ref. 03, sin mapa): cinta con título + especies con etiqueta y frase
  'portada-infografia': (s) => {
    // 2 columnas; si el número es impar, la última especie va centrada
    const n = s.especies.length;
    const filas = Math.ceil(n / 2);
    const top = 220, bottom = 1185;
    const alto = (bottom - top) / filas;
    const items = s.especies.map((e, i) => {
      const fila = Math.floor(i / 2);
      const sola = i === n - 1 && n % 2 === 1;
      const x = sola ? 300 : (i % 2 ? 550 : 50);
      const y = top + fila * alto;
      const hImg = alto - 92;
      return `<div class="info-item" style="left:${x}px;top:${y}px;width:480px;height:${alto}px">
        <div class="info-img" style="height:${hImg}px"><img src="${url(e.recorte)}" style="${e.voltear ? 'transform:scaleX(-1)' : ''}"></div>
        <div class="info-tag">${esc(t(e, 'nombre'))}</div>
        <div class="info-txt">${esc(t(e, 'frase') || '')}</div>
      </div>`;
    }).join('');
    return `<div class="fondo-info"></div>
      <div class="cinta"><span class="fuerte">${esc(t(s, 'titulo'))}</span>${t(s, 'titulo2') ? `<span class="suave">${esc(t(s, 'titulo2'))}</span>` : ''}</div>
      ${items}
      <div class="cinta-baja">${esc(t(s, 'lema') || 'Valoremos y cuidemos a las especies que solo existen aquí')}</div>
      <div class="firma-info">${hayLogo ? `<img src="${logo}">` : ''}<span>${handle}</span></div>`;
  },
  // Una especie dentro de una lista: número + país + nombre + dato + estado UICN
  especie: (s) => `${fondo(s)}
    <div class="contenido">
      ${t(s, 'pais') ? `<div class="pais">${esc(t(s, 'pais'))}</div>` : ''}
      <h2>${esc(t(s, 'titulo'))}</h2>
      ${s.cientifico ? `<p class="cientifico">${esc(s.cientifico)}</p>` : ''}
      ${t(s, 'texto') ? `<p class="texto mediano" style="margin-top:22px">${esc(t(s, 'texto'))}</p>` : ''}
      ${trP(s, 'texto')}
      ${s.estado ? `<div class="uicn-chip"><b>${esc(s.estado)}</b>${esc(UICN_NOMBRE[L1]?.[s.estado] || '')}${L2 ? ' · ' + esc(UICN_NOMBRE[L2]?.[s.estado] || '') : ''}</div>` : ''}
    </div>`,
  texto: (s) => `${fondo(s, s.velo || 'velo-abajo')}
    <div class="contenido ${s.posicion || ''}">${bloqueTexto(s)}</div>`,
  // Mapa en fondo crema; países con su bandera. leyenda: [{"n":1,"nombre":"Teporingo","pais":"México"}]
  mapa: (s) => `
    <div class="contenido arriba" style="top:70px"><div class="etiqueta">${esc(t(s, 'etiqueta') || '')}</div></div>
    <div class="mapa" style="${s.leyenda ? 'top:120px;height:700px' : ''}"><img src="${url(s.mapa)}" style="${s.leyenda ? 'height:700px' : ''}"></div>
    <div class="contenido mapa-texto" style="${s.leyenda ? 'bottom:120px' : ''}">
      ${t(s, 'titulo') ? `<h2 style="font-size:${s.leyenda ? 56 : 70}px">${esc(t(s, 'titulo'))}</h2>` : ''}
      ${t(s, 'texto') ? `<p class="texto mediano" style="margin-top:16px">${esc(t(s, 'texto'))}</p>` : ''}
      ${trP(s, 'texto')}
      ${s.leyenda ? `<div class="leyenda">${s.leyenda.map((l) => `<div><span>${l.n}</span>${esc(l.nombre)}${l.pais ? ` · ${esc(l.pais)}` : ''}</div>`).join('')}</div>` : ''}
    </div>`,
  conservacion: (s) => `${fondo(s, 'velo-total')}
    <div class="contenido">
      <div class="etiqueta">${esc(t(s, 'etiqueta'))}</div>
      <div class="uicn-nombre">${esc(UICN_NOMBRE[L1]?.[s.estado] || s.estado)}</div>
      ${L2 ? `<p class="traduccion" style="border:0;padding:0;margin-top:10px">${esc(UICN_NOMBRE[L2]?.[s.estado] || '')} · IUCN</p>` : ''}
      <div class="uicn">${UICN.map((c) => `<div class="${c === s.estado ? 'activo' : ''}">${c}</div>`).join('')}</div>
      ${t(s, 'texto') ? `<p class="texto mediano">${esc(t(s, 'texto'))}</p>` : ''}
      ${trP(s, 'texto')}
    </div>`,
  cierre: (s) => `${fondo(s, 'velo-total')}
    <div class="contenido centro">
      ${hayLogo ? `<img class="logo-cierre" src="${logo}">` : ''}
      ${bloqueTexto(s)}
      <div class="cierre-cta">${(t(s, 'cta') || []).map((c) => `<div><span>→</span> ${esc(c)}</div>`).join('')}</div>
    </div>`,
};

const salida = path.join(carpeta, 'slides');
fs.rmSync(salida, { recursive: true, force: true });
fs.mkdirSync(salida, { recursive: true });
const browser = await chromium.launch();
// Se renderiza a 2x (2160x2700) y luego se reduce con Lanczos a 1080x1350 (herramientas/calidad.py): letras más nítidas
const page = await browser.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 2 });
const css = fs.readFileSync(CSS, 'utf8') + (spec.css_extra || '');
const n = spec.slides.length;
if (n > 10) console.warn(`AVISO: ${n} slides; Instagram admite máximo 10 por carrusel vía API.`);
for (const [i, s] of spec.slides.entries()) {
  const cuerpo = PLANTILLAS[s.tipo]?.(s);
  if (!cuerpo) throw new Error(`tipo de slide desconocido: ${s.tipo}`);
  const clase = s.tipo === 'mapa' ? 'slide crema' : 'slide';
  const html = `<!DOCTYPE html><html><head><meta charset="utf-8"><style>${css}</style></head>
    <body><div class="${clase}">${cuerpo}${pie(s, i, n)}</div></body></html>`;
  const tmp = path.join(salida, `.slide${i + 1}.html`);
  fs.writeFileSync(tmp, html);
  await page.goto(pathToFileURL(tmp).href, { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  // Centrar el rostro: "cara": "x,y" (% de la foto) se coloca en el centro de la parte VISIBLE del hueco
  // (la parte que no tapa el bloque de título), sin dejar bordes vacíos. "zoom" (>1) acerca la foto.
  await page.evaluate(async () => {
    const titulo = document.querySelector('.portada-centro');
    const limite = titulo ? titulo.getBoundingClientRect().top - 30 : Infinity;
    for (const el of document.querySelectorAll('[data-cara]')) {
      if (!el.dataset.cara) continue;
      const m = getComputedStyle(el).backgroundImage.match(/url\("?(.*?)"?\)/);
      if (!m) continue;
      const im = new Image(); im.src = m[1]; await im.decode().catch(() => {});
      const r = el.getBoundingClientRect();
      const [fx, fy] = el.dataset.cara.split(',').map((v) => parseFloat(v) / 100);
      const visAbajo = Math.max(Math.min(r.bottom, limite), r.top + r.height * 0.3);
      const cx = r.width / 2, cy = (visAbajo - r.top) * 0.47;
      // escala mínima para que el rostro pueda llegar al centro visible sin dejar bordes vacíos
      const nw = im.naturalWidth, nh = im.naturalHeight;
      const necesaria = Math.max(r.width / nw, r.height / nh,
        cx / (fx * nw), (r.width - cx) / ((1 - fx) * nw), cy / (fy * nh), (r.height - cy) / ((1 - fy) * nh));
      // nunca ampliar la foto por encima de su resolución real (x1.0 respecto a la salida 1080x1350)
      const k = Math.min(Math.max(necesaria, Math.max(r.width / nw, r.height / nh) * parseFloat(el.dataset.zoom || 1)), Math.max(1, Math.max(r.width / nw, r.height / nh)));
      const W = nw * k, H = nh * k;
      const ox = Math.min(0, Math.max(r.width - W, cx - fx * W));
      const oy = Math.min(0, Math.max(r.height - H, cy - fy * H));
      el.style.backgroundSize = `${W}px ${H}px`;
      el.style.backgroundPosition = `${ox}px ${oy}px`;
      el.dataset.escala = k;
    }
  });
  // Control de calidad: ninguna foto de fondo debe ampliarse para cubrir la slide (se pixelaría)
  const ampliadas = await page.evaluate(async () => {
    const out = [];
    for (const el of document.querySelectorAll('.foto, .mosaico div')) {
      const m = getComputedStyle(el).backgroundImage.match(/url\("?(.*?)"?\)/);
      if (!m) continue;
      const im = new Image(); im.src = m[1]; await im.decode().catch(() => {});
      const r = el.getBoundingClientRect();
      const factor = el.dataset.escala ? parseFloat(el.dataset.escala) : Math.max(r.width / im.naturalWidth, r.height / im.naturalHeight);
      if (factor > 1.05) out.push(`${decodeURIComponent(m[1].split('/').slice(-3).join('/'))} se amplía x${factor.toFixed(2)}`);
    }
    return out;
  });
  for (const a of ampliadas) console.warn(`AVISO calidad (slide ${i + 1}): ${a}. Usar una foto más grande.`);
  const f = path.join(salida, `${String(i + 1).padStart(2, '0')}.png`);
  await page.screenshot({ path: f, type: 'png' });
  fs.unlinkSync(tmp);
  console.log(f);
}
await browser.close();
// Reducir a 1080x1350 con Lanczos y guardar JPEG de alta calidad sin submuestreo de color
const { execFileSync } = createRequire(import.meta.url)('node:child_process');
execFileSync('python3', [path.join(RAIZ, 'herramientas', 'calidad.py'), salida], { stdio: 'inherit' });
