// Le parcours d'une partie (layout journey) dans l'apercu : Qui joue ?, Type de jeu, Choix du jeu et
// Options du jeu, dessines comme le jeu (include/cparcours.py : palette, Places, decor, etapes, boutons ;
// cplayersscreen.journey_places, cparcourstype.py, cparcoursjeu.py, cparcoursoptions.py), couche ou
// debout. Ce que le theme en dit : menus > journey (colonne, decor, voile) et menus > <ecran> > journey
// (places, places_portrait, hidden, buttons).
(function (root) {
  'use strict';
  const L = root.MenusLayout, D = root.MenusDraw, R = root.MenusRender;
  const Renderer = R.Renderer;
  const DATA = () => MENUS_DATA.journey;   // (const de menus-data.js : pas sur window)
  const int = Math.trunc;
  const RED = [226, 35, 45], GOLD = [245, 170, 20], WHITE = [245, 245, 247], INK = [20, 20, 24], DARK = [8, 10, 14];
  const COLOURS = ['accent', 'title', 'text', 'muted', 'veil', 'column', 'done', 'todo', 'tile', 'tile-selected',
                   'tile-text-selected', 'glass', 'button', 'button-text', 'favorite', 'ok', 'ko'];
  const TYPE_IMAGES = { classic: 'type_classic', fun: 'type_fun', sport: 'type_sport', favoris: 'type_favoris', favorites: 'type_favoris' };
  const STEPS = ['step-players', 'step-type', 'step-game', 'step-options'];
  // Les boutons du bas et leur texte, comme chaque ecran les dessine
  const BUTTONS = {
    players: { back: 'back', shake: 'shake', final: 'continue' },
    categories: { back: 'back' },
    games: { back: 'back', choose: 'choose-game' },
    options: { back: 'back', keep: 'keep-settings', favorite: 'journey-favorite', launch: 'launch-game' }
  };
  const PRIMARY = ['final', 'choose', 'launch'];

  // ------------------------------------------------------------------ couleurs (cchoice.py, cparcours.palette)
  const mix = (a, b, share) => [0, 1, 2].map(i => int(a[i] + (b[i] - a[i]) * share));
  const light = (c) => 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2] > 150;
  const visible = (c) => Array.isArray(c) && c.length >= 3 && !(c.length > 3 && c[3] === 0);
  const css = (c, alpha) => `rgba(${c[0]},${c[1]},${c[2]},${alpha === undefined ? 1 : alpha / 255})`;
  function colourValue(value) {
    if (typeof value === 'string' && /^#[0-9A-Fa-f]{6}$/.test(value)) return [1, 3, 5].map(i => parseInt(value.slice(i, i + 2), 16));
    if (Array.isArray(value) && value.length >= 3) return value.slice(0, 3).map(v => Math.max(0, Math.min(255, int(Number(v)))));
    return null;
  }
  function readable(text, background) {
    const distance = [0, 1, 2].reduce((sum, i) => sum + Math.abs(text[i] - background[i]), 0);
    return distance > 200 ? text : (light(background) ? INK : WHITE);
  }
  function roundEven(value) {
    const floor = Math.floor(value), rest = value - floor;
    if (Math.abs(rest - 0.5) < 1e-9) return floor % 2 === 0 ? floor : floor + 1;
    return Math.round(value);
  }
  // Les reglages communs aux 4 ecrans (cparcours.settings)
  Renderer.prototype.journeySettings = function () {
    const menu = this.menu('journey');
    const decor = DATA().decors.includes(menu.decor) ? menu.decor : 'game';
    const veil = Number.isFinite(parseInt(menu.veil, 10)) ? Math.max(0, Math.min(200, parseInt(menu.veil, 10))) : 100;
    return { column: menu.column !== false, decor: decor, image: String(menu.image || ''), veil: veil };
  };
  Renderer.prototype.journeyPalette = function () {
    const colors = this.ctx.colors, given = {}, alphas = {};
    for (const key of COLOURS) { const c = colourValue(colors['journey-' + key]); if (c) given[key] = c; }
    for (const key of ['column-alpha', 'glass-alpha']) {
      const value = parseInt(colors['journey-' + key], 10);
      if (!Number.isNaN(value)) alphas[key] = roundEven(Math.max(0, Math.min(100, value)) * 2.55);
    }
    const tileText = colourValue(visible(colors['tile-text']) ? colors['tile-text'] : colors['menu-text-black']) || [0, 0, 0];
    const tile = [colors['tile-bg'], colors['menu-buttons']].find(visible);
    const card = tile ? tile.slice(0, 3) : (light(tileText) ? [38, 38, 44] : [235, 235, 238]);
    const dark = given.veil ? !light(given.veil) : !light(card);
    const menuSelected = colors['menu-selected'];
    const bright = visible(menuSelected) && Math.max(...menuSelected.slice(0, 3)) - Math.min(...menuSelected.slice(0, 3)) >= 90;
    const accent = given.accent || (bright ? menuSelected.slice(0, 3) : RED);
    const favorite = given.favorite || (visible(colors['menu-favorite']) ? colors['menu-favorite'].slice(0, 3) : GOLD);
    const base = dark ? [DARK, WHITE, [200, 202, 212], [16, 18, 24]] : [[244, 245, 248], [22, 24, 32], [90, 94, 106], [255, 255, 255]];
    const shades = !!(given.column || given.muted);
    const veil = given.veil || base[0], text = given.text || base[1], muted = given.muted || base[2], column = given.column || base[3];
    const W = [255, 255, 255], K = [24, 26, 34];
    const own = dark ? {
      'veil-min': 120, 'veil-max': 235, 'column-alpha': 215, done: mix(column, W, 0.09), todo: mix(column, W, 0.2),
      'todo-text': shades ? mix(column, muted, 0.55) : [120, 124, 136], brand: shades ? mix(column, muted, 0.5) : [110, 114, 126],
      tile: mix(veil, W, 0.12), 'tile-selected': [250, 250, 252], 'tile-text-selected': INK,
      glass: given.veil ? mix(veil, [36, 38, 50], 0.5) : [20, 22, 30], 'glass-alpha': 160, 'glass-line': mix(veil, W, 0.22),
      button: mix(veil, W, 0.16), 'button-text': text
    } : {
      'veil-min': 150, 'veil-max': 240, 'column-alpha': 225, done: mix(column, K, 0.055), todo: mix(column, K, 0.18),
      'todo-text': shades ? mix(column, muted, 0.6) : [150, 154, 166], brand: shades ? mix(column, muted, 0.6) : [150, 154, 166],
      tile: mix(veil, W, 0.78), 'tile-selected': [22, 24, 32], 'tile-text-selected': WHITE,
      glass: [255, 255, 255], 'glass-alpha': 190, 'glass-line': [255, 255, 255], button: mix(veil, K, 0.1), 'button-text': text
    };
    const strength = this.journeySettings().veil / 100;
    const limited = (v) => Math.max(0, Math.min(255, int(v)));
    own['veil-min'] = limited(own['veil-min'] * strength);
    own['veil-max'] = limited(own['veil-max'] * strength);
    own['veil-bottom'] = limited(200 * strength);
    Object.assign(own, { dark: dark, veil: veil, text: text, muted: muted, column: column, accent: accent, favorite: favorite,
                         ok: [60, 180, 100], ko: [190, 60, 60] });
    Object.assign(own, given, alphas);
    if (!own.title) own.title = own.text;
    own['accent-text'] = readable(WHITE, accent);
    own['step-sub'] = mix(accent, W, 0.72);
    own.buttonChosen = !!given.button;
    return own;
  };

  // ------------------------------------------------------------------ places (cparcours.Places)
  function columnKey(portrait) { return portrait ? 'column_size_portrait' : 'column_size'; }
  Renderer.prototype.journeyPlaces = function (column) {
    const width = this.ctx.width, height = this.ctx.height, portrait = height > width;
    const unit = Math.min(width, height) / 1080;
    const px = (v) => roundEven(v * unit);
    const [usual, smallest, biggest] = DATA().columnSizes[portrait ? 'portrait' : 'landscape'];
    const wanted = parseInt(this.menu('journey')[columnKey(portrait)], 10);
    const size = Number.isNaN(wanted) ? usual : Math.max(smallest, Math.min(biggest, wanted));
    const p = { width: width, height: height, portrait: portrait, unit: unit, px: px,
                column: column ? (portrait ? [0, 0, width, px(size)] : [0, 0, px(size), height]) : null };
    if (portrait) {
      Object.assign(p, { left: px(50), right: width - px(50), top: p.column ? p.column[3] : 0, buttonsY: height - px(110), buttonH: px(84) });
      p.back = [p.left, p.buttonsY, px(400), p.buttonH];
      p.primary = [p.left + px(430), p.buttonsY, p.right - p.left - px(430), p.buttonH];
    } else {
      Object.assign(p, { left: (p.column ? p.column[2] : 0) + px(70), right: width - px(60), top: 0, buttonsY: height - px(120), buttonH: px(80) });
      p.back = [p.left, p.buttonsY, px(240), p.buttonH];
      p.primary = [p.right - px(380), p.buttonsY, px(380), p.buttonH];
    }
    p.titleAt = (y, size) => [p.left, px(y), p.right - p.left, Math.ceil(px(size) * 1.25) + 1];
    return p;
  };
  const DEFAULTS = {
    // cplayersscreen.journey_places
    players(p) {
      const px = p.px, f = p.primary, title = p.titleAt(p.top / p.unit + 40, 110);
      if (p.portrait) {
        const top = p.top + px(170);
        return { title: title, tiles: [p.left, top, p.right - p.left, f[1] - px(150) - top],
                 sets: [p.left, f[1] - px(130), px(200), px(110)], mode: [p.left + px(220), f[1] - px(130), px(200), px(110)],
                 back: p.back, shake: [p.right - px(300), f[1] - px(115), px(300), px(84)], final: f };
      }
      const top = px(200), back = [f[0] - px(20) - px(240), f[1], px(240), f[3]];
      return { title: title, tiles: [p.left, top, p.right - p.left, f[1] - px(40) - top],
               sets: [p.left, f[1] - px(20), px(170), px(100)], mode: [p.left + px(190), f[1] - px(20), px(170), px(100)],
               back: back, shake: [back[0] - px(20) - px(240), f[1], px(240), f[3]], final: f };
    },
    // cparcourstype.default_places
    categories(p) {
      const px = p.px;
      const top = p.portrait ? p.top + px(130) : px(180), left = !p.portrait && p.column ? p.column[2] : 0;
      return { title: p.titleAt(p.top / p.unit + (p.portrait ? 15 : 40), p.portrait ? 90 : 96),
               panels: [left, top, p.width - left, (p.portrait ? p.buttonsY - px(70) : p.height) - top], back: p.back };
    },
    // cparcoursjeu.default_places (HEAD 228, ROW_NAME 52)
    games(p) {
      const px = p.px, size = px(150), big = int(size * 1.25);
      const rowY = p.height - (p.portrait ? px(380) : px(360)), top = p.top + (p.portrait ? px(30) : 0);
      const head = [p.left, top + px(30), p.right - p.left, px(228)], ruleY = head[1] + head[3] + px(32);
      return { head: head, rule: [p.left, ruleY, p.right - p.left, rowY - big + size - px(40) - ruleY],
               row: [p.left, rowY - (big - size), p.width - p.left, big + px(52)], back: p.back, choose: p.primary };
    },
    // cparcoursoptions.default_places
    options(p) {
      const px = p.px, x0 = p.left;
      let panel, card, rects;
      if (p.portrait) {
        panel = [px(40), p.top + px(140), p.width - px(80), p.height - p.top - px(140) - px(530)];
        card = [px(40), panel[1] + panel[3] + px(50), panel[2], px(230)];
        const low = p.height - px(220), high = p.height - px(110), half = p.width - px(80) - px(20), w = px(300);
        rects = { back: [px(40), low, w, px(84)], keep: [px(60) + w, low, half - w, px(84)],
                  favorite: [px(40), high, w, px(84)], launch: [px(60) + w, high, half - w, px(84)] };
      } else {
        const total = p.right - px(10) - x0, cardW = int(total * 0.268);
        panel = [x0, px(170), total - cardW - px(20), p.buttonsY - px(30) - px(170)];
        card = [panel[0] + panel[2] + px(20), px(170), cardW, panel[3]];
        const y = p.buttonsY, h = p.buttonH;
        rects = { back: [x0, y, px(200), h], keep: [x0 + px(220), y, px(410), h], favorite: [x0 + px(650), y, px(360), h], launch: p.primary };
        if (rects.favorite[0] + rects.favorite[2] > rects.launch[0] - px(20)) {
          const room = rects.launch[0] - px(20) - (x0 + px(220)), part = Math.floor(room * 3 / 5);
          rects.keep = [x0 + px(220), y, part - px(10), h];
          rects.favorite = [rects.keep[0] + rects.keep[2] + px(20), y, room - part - px(10), h];
        }
      }
      return Object.assign({ title: p.titleAt(p.top / p.unit + (p.portrait ? 20 : 40), p.portrait ? 90 : 96), panel: panel, card: card }, rects);
    }
  };
  // Ce que le theme dit d'un ecran (cparcours.saved_part) : Qui joue ? garde ce qui etait retire de
  // l'ecran de toujours tant que rien d'autre n'est choisi pour le parcours
  Renderer.prototype.journeyPart = function (name) {
    const menu = this.menu(name), given = L.isDict(menu.journey) ? menu.journey : {};
    if (name === 'players' && !('hidden' in given) && Array.isArray(menu.hidden)) return Object.assign({}, given, { hidden: menu.hidden.slice() });
    return given;
  };
  Renderer.prototype.journeyHidden = function (name) {
    const part = this.journeyPart(name), removable = DATA().screens[name].removable;
    const hidden = (Array.isArray(part.hidden) ? part.hidden : []).filter(id => id !== 'column' && removable.includes(id));
    if (!this.journeySettings().column) hidden.push('column');
    return hidden;
  };
  function placed(given, defaults, p) {
    const out = {}, chosen = given[p.portrait ? 'places_portrait' : 'places'];
    for (const [name, rect] of Object.entries(defaults)) out[name] = rect.slice();
    for (const [name, place] of Object.entries(L.isDict(chosen) ? chosen : {})) {
      if (!(name in out) || !L.isDict(place)) continue;
      const v = ['x', 'y', 'width', 'height'].map(k => parseFloat(place[k]));
      if (v.some(Number.isNaN)) continue;
      out[name] = [int(v[0] * p.width), int(v[1] * p.height), Math.max(8, int(v[2] * p.width)), Math.max(8, int(v[3] * p.height))];
    }
    return out;
  }

  // ------------------------------------------------------------------ textes
  // cchoice.fitted : le texte a cette hauteur, plus petit s'il depasse la largeur
  Renderer.prototype.jText = function (text, size, width) {
    const ctx = this.ctx;
    text = String(text);
    size = int(size);
    for (;;) {
      const shown = Math.max(8, size);
      ctx.setFont(null, shown);
      const m = ctx.measure(text);
      if (width === undefined || m.w <= width || size <= 10) return { text: text, size: shown, w: m.w, h: m.h, ascent: m.ascent };
      size = int(size * 0.92);
    }
  };
  Renderer.prototype.jPut = function (label, x, y, colour, alpha) {
    const c = this.ctx.ctx;
    this.ctx.setFont(null, label.size);
    c.textBaseline = 'alphabetic';
    c.fillStyle = css(colour, alpha);
    c.fillText(label.text, x, y + label.ascent);
  };
  Renderer.prototype.jCut = function (text, size, width) {
    // Coupe en lignes dans cette largeur (mots entiers)
    const ctx = this.ctx, lines = [];
    ctx.setFont(null, Math.max(8, int(size)));
    let current = '';
    for (const word of String(text).split(/\s+/).filter(Boolean)) {
      const attempt = (current + ' ' + word).trim();
      if (!current || ctx.measure(attempt).w <= width) current = attempt;
      else { lines.push(current); current = word; }
    }
    if (current) lines.push(current);
    return lines;
  };
  Renderer.prototype.jWrapped = function (text, size, width, most) {
    // cchoice.wrapped : au plus most lignes, la derniere finie par « … »
    const rows = this.jCut(text, size, width), ctx = this.ctx;
    if (rows.length > most) {
      rows.length = most;
      let last = rows[most - 1];
      ctx.setFont(null, Math.max(8, int(size)));
      while (last && ctx.measure(last + '…').w > width) last = last.slice(0, -1);
      rows[most - 1] = last.replace(/[ ,.;:]+$/, '') + '…';
    }
    return rows.map(row => this.jText(row, size));
  };

  // ------------------------------------------------------------------ formes
  function canvasOf(width, height) {
    const canvas = document.createElement('canvas');
    canvas.width = Math.max(1, int(width)); canvas.height = Math.max(1, int(height));
    const c = canvas.getContext('2d');
    c.imageSmoothingEnabled = true; c.imageSmoothingQuality = 'high';
    return [canvas, c];
  }
  function blur(canvas, share) {
    // cparcours.blur : reduite de moitie en moitie, puis agrandie (lisse, sans paves)
    const width = canvas.width, height = canvas.height, sizes = [];
    let current = [width, height], small = canvas;
    const to = (size) => { const [next, c] = canvasOf(size[0], size[1]); c.drawImage(small, 0, 0, next.width, next.height); small = next; };
    while (current[0] > Math.max(4, Math.floor(width / share) * 2)) {
      current = [Math.max(1, Math.floor(current[0] / 2)), Math.max(1, Math.floor(current[1] / 2))];
      sizes.push(current);
      to(current);
    }
    for (const size of [[width, height]].concat(sizes.slice(0, -1)).reverse()) to(size);
    return small;
  }
  function drawCover(c, img, width, height) {
    const share = Math.max(width / img.naturalWidth, height / img.naturalHeight);
    const w = img.naturalWidth * share, h = img.naturalHeight * share;
    c.drawImage(img, (width - w) / 2, (height - h) / 2, w, h);
  }
  const KEPT = new Map();   // images floues gardees (glisser un element redessine l'ecran a chaque fois)
  function kept(key, make) {
    if (KEPT.has(key)) { const value = KEPT.get(key); KEPT.delete(key); KEPT.set(key, value); return value; }
    const value = make();
    KEPT.set(key, value);
    while (KEPT.size > 24) KEPT.delete(KEPT.keys().next().value);
    return value;
  }
  Renderer.prototype.jBox = function (rect, radius, fill, stroke, width) {
    this.ctx.roundRect(rect, [radius, radius, radius, radius], fill, stroke, width);
  };
  Renderer.prototype.jGlow = function (rect, colour, dark, spread, strength, radius) {
    // Une lueur autour de ce qui est choisi (une ombre sur un ecran clair)
    const pad = Math.max(2, int(spread)), width = rect[2] + 2 * pad, height = rect[3] + 2 * pad;
    const share = strength / 255;
    const surface = kept(['glow', rect[2], rect[3], colour, dark, pad, strength, radius].join(), () => {
      const [canvas, c] = canvasOf(Math.max(4, width / 4), Math.max(4, height / 4));
      if (dark) { c.fillStyle = '#000'; c.fillRect(0, 0, canvas.width, canvas.height); }
      c.fillStyle = dark ? css(colour.map(v => int(v * share))) : `rgba(0,0,0,${70 / 255 * share})`;
      c.beginPath();
      const box = [int(pad / 4), int(pad / 4), Math.max(1, int(rect[2] / 4)), Math.max(1, int(rect[3] / 4))];
      if (c.roundRect) c.roundRect(...box, Math.max(0, int(radius / 4))); else c.rect(...box);
      c.fill();
      return blur(canvas, 4);
    });
    const c = this.ctx.ctx;
    c.save();
    if (dark) c.globalCompositeOperation = 'lighter';
    c.drawImage(surface, rect[0] - pad, rect[1] - pad, width, height);
    c.restore();
  };
  Renderer.prototype.jLines = function (points, colour, width) {
    const c = this.ctx.ctx;
    c.beginPath();
    points.forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y)));
    c.strokeStyle = css(colour); c.lineWidth = width; c.stroke();
  };
  Renderer.prototype.jTick = function ([x, y], size, colour) {
    this.jLines([[x - size * 0.45, y], [x - size * 0.12, y + size * 0.33], [x + size * 0.5, y - size * 0.35]], colour, Math.max(2, int(size * 0.2)));
  };
  Renderer.prototype.jStar = function ([x, y], radius, colour) {
    const c = this.ctx.ctx;
    c.beginPath();
    for (let i = 0; i < 10; i++) {
      const angle = Math.PI / 2 + i * Math.PI / 5, length = i % 2 === 0 ? radius : radius * 0.42;
      c.lineTo(x + length * Math.cos(angle), y - length * Math.sin(angle));
    }
    c.closePath(); c.fillStyle = css(colour); c.fill();
  };
  Renderer.prototype.jSave = function ([x, y], size, colour) {
    const h = int(size * 1.05), left = x - int(size / 2), top = y - int(h / 2);
    this.jBox([left, top, size, h], Math.max(1, int(size / 6)), null, css(colour), Math.max(2, int(size / 8)));
    this.ctx.fillRect([left + int(size / 4), top, int(size / 2), int(size * 0.36)], colour);
  };
  Renderer.prototype.jChevron = function ([x, y], size, colour, direction, width) {
    const half = size / 2;
    this.jLines([[x - half / 2 * direction, y - half], [x + half / 2 * direction, y], [x - half / 2 * direction, y + half]], colour, Math.max(2, int(width)));
  };
  Renderer.prototype.jRound = function (url, [x, y], radius) {
    const img = D.image(url);
    if (!img) return;
    const c = this.ctx.ctx;
    c.save();
    c.beginPath(); c.arc(x, y, radius, 0, Math.PI * 2); c.clip();
    c.drawImage(img, x - radius, y - radius, 2 * radius, 2 * radius);
    c.restore();
  };
  Renderer.prototype.jLogo = function (url, side, centre, alpha, grey) {
    // Une image dans un carre, ses proportions gardees
    const img = D.image(url);
    if (!img) return;
    const share = side / Math.max(img.naturalWidth, img.naturalHeight), w = int(img.naturalWidth * share), h = int(img.naturalHeight * share);
    const c = this.ctx.ctx;
    c.save();
    if (alpha !== undefined) c.globalAlpha *= alpha;
    if (grey) c.filter = 'grayscale(1)';
    c.drawImage(img, centre[0] - int(w / 2), centre[1] - int(h / 2), w, h);
    c.restore();
  };

  // ------------------------------------------------------------------ decor, voile, etapes, boutons
  // Une image nommee dans les fichiers : un chemin, ou un nom des images du theme ou du jeu (type_classic)
  const isPath = (name) => name.includes('/') || /\.(png|jpe?g|bmp|gif|webp)$/i.test(name);
  Renderer.prototype.journeyPicture = function (name) {
    name = String(name || '');
    if (!name) return null;
    if (isPath(name)) return this.imageUrl(name);
    for (const extension of ['png', 'jpg', 'jpeg', 'webp']) { const url = this.imageUrl(`images/${name}.${extension}`); if (url) return url; }
    return null;
  };
  Renderer.prototype.journeyLogo = function (logo) {
    logo = String(logo || '');
    if (!logo) return null;
    return this.imageUrl(isPath(logo) ? logo : this.logoPath(logo));
  };
  Renderer.prototype.journeySource = function (game, decor) {
    const chosen = this.journeySettings();
    if (decor === 'none') return ['none', null];
    if (decor === 'image') { const url = this.journeyPicture(chosen.image); if (url) return ['image', url]; }
    if (decor === 'game' && game) {
      const url = this.journeyPicture('background_' + game.replace(/ /g, '_').replace(/!/g, ''));
      if (url) return ['image', url];
      const logo = this.journeyLogo(game.replace(/ /g, '_'));
      if (logo) return ['logo', logo];
    }
    const global = this.ctx.colors['bg-global'];
    if (Array.isArray(global)) return ['theme', global.slice(0, 3)];
    return ['theme', this.imageUrl(this.ctx.themeBackground)];
  };
  Renderer.prototype.drawDecor = function (source, colours, p, panels) {
    const size = [Math.max(16, Math.floor(p.width / 4)), Math.max(16, Math.floor(p.height / 4))];
    const [small, c] = canvasOf(size[0], size[1]);
    const [kind, value] = source;
    c.fillStyle = css(kind === 'theme' && Array.isArray(value) ? value : colours.veil);
    c.fillRect(0, 0, size[0], size[1]);
    const img = kind === 'none' || Array.isArray(value) ? null : D.image(value);
    if (img) {
      c.drawImage(kept([kind, value, size, colours.veil].join(), () => {
        const [base, b] = canvasOf(size[0], size[1]);
        b.fillStyle = css(colours.veil); b.fillRect(0, 0, size[0], size[1]);
        if (kind === 'logo') {
          const unit = Math.min(...size) / 270, w = int(1300 / 4 * unit), h = int(w * img.naturalHeight / Math.max(1, img.naturalWidth));
          if (p.portrait) b.drawImage(img, int(-110 / 4 * unit), int(300 / 4 * unit), w, h);
          else b.drawImage(img, size[0] - int(1120 / 4 * unit), int(-150 / 4 * unit), w, h);
        } else drawCover(b, img, size[0], size[1]);
        return blur(base, 16);
      }), 0, 0);
    }
    c.drawImage(journeyVeil(colours, p, size, panels || []), 0, 0);
    const shown = this.ctx.ctx;
    shown.imageSmoothingEnabled = true;
    shown.drawImage(small, 0, 0, p.width, p.height);
    for (const rect of panels || []) this.jBox(rect, p.px(30), null, css(colours['glass-line']), Math.max(1, p.px(2)));
  };
  // cparcours.veil_of : plus dense du cote des textes et en bas
  function journeyVeil(colours, p, size, panels) {
    const [veil, c] = canvasOf(size[0], size[1]);
    const low = colours['veil-min'], high = colours['veil-max'];
    if (p.portrait) {
      for (let y = 0; y < size[1]; y++) {
        const share = y / size[1];
        c.fillStyle = css(colours.veil, int(high - (high - low) * Math.min(1, Math.max(0, 1 - Math.abs(share - 0.45) * 2))));
        c.fillRect(0, y, size[0], 1);
      }
    } else {
      const start = (p.column ? p.column[2] : 0) / 4;
      for (let x = 0; x < size[0]; x++) {
        c.fillStyle = css(colours.veil, int(low + (high - low) * Math.min(1, Math.max(0, 1 - (x - start) / (size[0] * 0.7)))));
        c.fillRect(x, 0, 1, size[1]);
      }
      const bottom = int(size[1] * 0.352);
      for (let y = 0; y < bottom; y++) {
        c.fillStyle = css(colours.veil, int(colours['veil-bottom'] * y / bottom));
        c.fillRect(0, size[1] - bottom + y, size[0], 1);
      }
    }
    // La colonne et les panneaux remplacent le voile dessous (pygame.draw sur une surface transparente)
    const replace = (rect, radius, colour, alpha) => {
      for (const [mode, fill] of [['destination-out', '#000'], ['source-over', css(colour, alpha)]]) {
        c.globalCompositeOperation = mode;
        c.beginPath();
        if (radius && c.roundRect) c.roundRect(...rect, radius); else c.rect(...rect);
        c.fillStyle = fill; c.fill();
      }
    };
    const quarter = (r) => [Math.floor(r[0] / 4), Math.floor(r[1] / 4), Math.max(1, Math.floor(r[2] / 4)), Math.max(1, Math.floor(r[3] / 4))];
    if (p.column) replace(quarter(p.column), 0, colours.column, colours['column-alpha']);
    for (const rect of panels) replace(quarter(rect), Math.max(1, Math.floor(p.px(30) / 4)), colours.glass, colours['glass-alpha']);
    return veil;
  }
  // Les etapes (cparcours.steps) : les exemples montres (3 joueurs, Classiques, Cricket)
  Renderer.prototype.journeySteps = function (current) {
    const tr = (key) => this.ctx.translate(key);
    return STEPS.map((key, index) => {
      if (index === current) return [tr(key), '', [], 'current'];
      if (index > current) return [tr(key), '', [], 'todo'];
      if (index === 0) return [tr(key), tr('journey-players').replace('{count}', '3'), R.JOURNEY_AVATARS.map(a => this.imageUrl(a)), 'done'];
      if (index === 1) {
        const button = this.typeButtons().find(b => this.typeResult(b) === 'classic');
        return [tr(key), tr(button ? this.buttonText(button) : 'cat-classic'), [this.journeyLogo(button ? button.logo : 'menu_classic')], 'done'];
      }
      return [tr(key), DATA().game, [this.journeyLogo(DATA().game)], 'done'];
    });
  };
  Renderer.prototype.drawSteps = function (colours, p, current) {
    if (!p.column) return;
    const px = p.px, entries = this.journeySteps(current);
    if (p.portrait) {
      this.jPut(this.jText('RASPYDARTS', px(22)), px(24), px(16), colours.brand);
      const width = Math.floor((p.width - px(24) * 2 - px(12) * 3) / 4);
      entries.forEach((entry, i) => this.stepCard(colours, p, [px(24) + i * (width + px(12)), px(52), width, Math.max(px(56), p.column[3] - px(72))], i, entry, true));
      return;
    }
    this.jPut(this.jText('RASPYDARTS', px(26)), px(36), px(34), colours.brand);
    let y = px(90);
    entries.forEach((entry, i) => {
      const height = entry[3] === 'todo' ? px(72) : px(104);
      this.stepCard(colours, p, [px(20), y, Math.max(px(100), p.column[2] - px(40)), height], i, entry, false);
      y += height + px(12);
    });
  };
  Renderer.prototype.stepCard = function (colours, p, rect, index, entry, small) {
    const px = p.px, [label, value, icons, state] = entry, [x, y, w, h] = rect;
    const pad = small ? px(16) : px(18), radius = pad;
    const left = (text, at, colour) => this.jPut(text, x + pad, at - int(text.h / 2), colour);
    if (state === 'current') {
      this.jGlow(rect, colours.accent, colours.dark, px(20), 90, radius);
      this.jBox(rect, radius, css(colours.accent));
      const head = this.ctx.translate('journey-step').replace('{number}', String(index + 1)).toUpperCase();
      this.jPut(this.jText(head, small ? px(18) : px(20)), x + pad, y + (small ? px(12) : px(14)), colours['step-sub']);
      left(this.jText(label, small ? px(34) : px(42), w - 2 * pad), y + (small ? px(74) : px(66)), colours['accent-text']);
      return;
    }
    if (state === 'todo') {
      this.jBox(rect, radius, null, css(colours.todo), Math.max(1, px(2)));
      left(this.jText(label, small ? px(30) : px(32), w - 2 * pad), y + int(h / 2), colours['todo-text']);
      return;
    }
    this.jBox(rect, radius, css(colours.done));
    this.jPut(this.jText(label.toUpperCase(), small ? px(18) : px(20)), x + pad, y + (small ? px(12) : px(14)), colours.muted);
    const middle = y + (small ? px(76) : px(68)), r = small ? px(17) : px(20), step = small ? px(20) : px(26);
    const shown = icons.filter(Boolean).slice(0, 3);
    let at = x + pad + r - px(6);
    for (const icon of shown) {
      this.ctx.circle([at, middle], r + Math.max(1, px(2)), colours.done);
      this.jRound(icon, [at, middle], r);
      at += step;
    }
    const start = shown.length ? at - step + r + px(8) : x + pad;
    const text = this.jText(value, small ? px(28) : px(34), x + w - px(10) - start);
    this.jPut(text, start, middle - int(text.h / 2), colours.text);
    this.jTick([x + w - px(22), y + px(22)], small ? px(18) : px(20), colours.ok);
  };
  // Le bouton d'un ecran du parcours (cparcours.look_button) : son nom et son aspect choisis, sinon une pilule
  Renderer.prototype.journeyButtons = function (name) {
    const own = this.journeyPart(name).buttons;
    if (L.isDict(own) && Object.keys(own).length) return own;
    const always = name === 'players' ? this.menu(name).buttons : null;
    return L.isDict(always) ? always : {};
  };
  Renderer.prototype.journeyButton = function (name, place, rect, colours, p, focus) {
    const ctx = this.ctx, look = this.journeyButtons(name)[place];
    let text = BUTTONS[name][place];
    if (L.isDict(look)) {
      const button = Object.assign({ text: text }, look, { id: place });
      text = this.buttonText(button);
      if (Object.keys(look).some(k => k !== 'id' && k !== 'text')) {
        if (R.STYLE_KEYS.some(k => k in button) || button.icon || button.style) {
          const units = new L.Units([ctx.width, ctx.height], this.menus.resolution);
          ctx.styledButton(rect, this.footerStyle(this.menu(name), button), ctx.translate(text), R.buttonIcon(button), focus ? 'selected' : 'normal', units, null, {});
        } else ctx.footerButton(focus, text, 'return', rect);
        return;
      }
    }
    const px = p.px, radius = int(rect[3] / 2), icon = name === 'options' ? { keep: 'save', favorite: 'star' }[place] : null;
    const colour = focus ? colours['accent-text'] : colours['button-text'];
    if (focus) this.jGlow(rect, colours.accent, colours.dark, px(24), 100, radius);
    this.jBox(rect, radius, css(focus ? colours.accent : colours.button));
    if (PRIMARY.includes(place) && !focus) this.jBox(rect, radius, null, css(colours.accent), Math.max(2, px(4)));
    if (focus) {
      const ring = px(5);
      this.jBox([rect[0] - ring, rect[1] - ring, rect[2] + 2 * ring, rect[3] + 2 * ring], radius + ring, null, css(colours.text), Math.max(2, px(3)));
    }
    const label = this.jText(ctx.translate(text), px(36), rect[2] - radius - (icon ? px(46) : 0));
    const x = rect[0] + int(rect[2] / 2) + (icon ? px(18) : 0) - int(label.w / 2), middle = rect[1] + int(rect[3] / 2);
    this.jPut(label, x, middle - int(label.h / 2), colour);
    if (icon === 'star') this.jStar([x - px(28), middle], px(15), colours.favorite);
    if (icon === 'save') this.jSave([x - px(30), middle], px(24), colour);
  };
  Renderer.prototype.journeyTitle = function (key, rect, size, colours, p) {
    const wanted = Math.min(p.px(size), Math.max(8, int(rect[3] / 1.25)));
    this.jPut(this.jText(this.ctx.translate(key), wanted, rect[2]), rect[0], rect[1], colours.title);
  };

  // ------------------------------------------------------------------ un ecran
  // name : players, categories, games ou options ; focus : un bouton montre choisi
  Renderer.prototype.drawJourney = function (name, focus) {
    const draw = () => {
      const settings = this.journeySettings(), colours = this.journeyPalette(), p = this.journeyPlaces(settings.column);
      const defaults = DEFAULTS[name](p), hidden = this.journeyHidden(name);
      const places = placed(this.journeyPart(name), defaults, p);
      SCREENS[name].call(this, { settings: settings, colours: colours, p: p, places: places, hidden: hidden, focus: focus });
      defaults.column = places.column = this.journeyPlaces(true).column;
      return { zones: places, count: Object.keys(places).length, players: true, places: places, hidden: hidden, defaults: defaults, unit: p.unit, portrait: p.portrait };
    };
    return name === 'players' ? this.withSkin('players', draw) : draw();
  };
  const otherDecor = (decor) => (['none', 'image'].includes(decor) ? decor : 'theme');
  const SCREENS = {
    players({ settings, colours, p, places, hidden, focus }) {
      const ctx = this.ctx, source = this.journeySource(null, otherDecor(settings.decor));
      if (source[0] === 'none' || settings.decor === 'image') this.drawDecor(source, colours, p);
      else {
        // Le fond de l'ecran lui-meme, tel quel ; la colonne des etapes par-dessus
        const background = this.menu('players').background;
        if (background !== undefined && background !== null) ctx.background(background); else ctx.background();
        if (p.column) { ctx.ctx.fillStyle = css(colours.column, colours['column-alpha']); ctx.ctx.fillRect(...p.column); }
      }
      this.drawSteps(colours, p, 0);
      if (!hidden.includes('title')) this.journeyTitle('journey-who', places.title, 110, colours, p);
      this.playersTiles(places.tiles, false);
      this.sideBoxes(places, hidden, null);
      for (const id of ['back', 'shake', 'final']) if (!hidden.includes(id)) this.journeyButton('players', id, places[id], colours, p, focus === id);
    },
    categories({ settings, colours, p, places, hidden, focus }) {
      this.drawDecor(this.journeySource(null, otherDecor(settings.decor)), colours, p);
      this.drawSteps(colours, p, 1);
      if (!hidden.includes('title')) this.journeyTitle('journey-type', places.title, p.portrait ? 90 : 96, colours, p);
      const buttons = this.typeButtons(), area = places.panels, count = buttons.length;
      const side = p.portrait ? area[3] : area[2];
      const big = count > 1 ? int(side * Math.min(0.5, 1.47 / count)) : side, small = count > 1 ? Math.floor((side - big) / (count - 1)) : side;
      let position = p.portrait ? area[1] : area[0];
      const end = p.portrait ? area[1] + area[3] : area[0] + area[2];
      buttons.forEach((button, i) => {
        const length = i === count - 1 ? end - position : (i === 0 ? big : small);
        const rect = p.portrait ? [area[0], position, area[2], length] : [position, area[1], length, area[3]];
        this.typePanel(button, rect, i === 0, colours, p, p.portrait ? [area[2], big] : [big, area[3]]);
        position += length;
      });
      // (Retour sur les images : sombre, comme elles)
      const back = !p.portrait && !colours.buttonChosen ? Object.assign({}, colours, { button: [16, 16, 20], 'button-text': [255, 255, 255], text: [255, 255, 255] }) : colours;
      this.journeyButton('categories', 'back', places.back, back, p, focus === 'back');
    },
    games({ settings, colours, p, places, hidden, focus }) {
      const game = DATA().game, px = p.px, ctx = this.ctx;
      this.drawDecor(this.journeySource(game, settings.decor), colours, p);
      this.drawSteps(colours, p, 2);
      // Le jeu : son logo, son nom, jouable ou non (hp : les pixels de son bloc)
      const head = places.head, share = head[3] / Math.max(1, px(228)), hp = (v) => Math.max(1, roundEven(px(v) * share));
      this.jLogo(this.journeyLogo(game), hp(170), [head[0] + hp(85), head[1] + hp(10) + hp(85)]);
      const nameX = head[0] + hp(190), right = head[0] + head[2];
      this.jPut(this.jText(game, p.portrait ? hp(130) : hp(150), Math.max(8, right - nameX - hp(80))), nameX, head[1], colours.title);
      const chipText = this.jText(ctx.translate('game-playable').replace('{count}', '3'), hp(30));
      const chip = [nameX + hp(6), head[1] + hp(180), chipText.w + hp(44), hp(48)];
      this.jBox(chip, int(chip[3] / 2), css(colours.ok));
      this.jPut(chipText, chip[0] + int(chip[2] / 2) - int(chipText.w / 2), chip[1] + int(chip[3] / 2) - int(chipText.h / 2), [255, 255, 255]);
      const [low, high] = DATA().players[game] || [1, 8];
      const range = this.jText(ctx.translate('game-players-range').replace('{low}', low).replace('{high}', high), hp(30), Math.max(8, right - chip[0] - chip[2] - hp(20)));
      this.jPut(range, chip[0] + chip[2] + hp(20), chip[1] + int(chip[3] / 2) - int(range.h / 2), colours.muted);
      if (!hidden.includes('rule')) this.drawRule(places.rule, colours, p);
      this.drawRow(places.row, game, colours, p);
      for (const id of ['back', 'choose']) this.journeyButton('games', id, places[id], colours, p, focus === id);
    },
    options({ settings, colours, p, places, hidden, focus }) {
      const card = !hidden.includes('card');
      this.drawDecor(this.journeySource(DATA().game, settings.decor), colours, p, card ? [places.panel, places.card] : [places.panel]);
      this.drawSteps(colours, p, 3);
      if (!hidden.includes('title')) this.journeyTitle('journey-options', places.title, p.portrait ? 90 : 96, colours, p);
      this.drawOptionRows(places.panel, colours, p);
      if (card) this.drawOptionCard(places.card, colours, p);
      for (const id of ['back', 'keep', 'favorite', 'launch']) if (!hidden.includes(id)) this.journeyButton('options', id, places[id], colours, p, focus === id);
    }
  };

  // ------------------------------------------------------------------ Type de jeu : les volets
  Renderer.prototype.typeButtons = function () { return this.items('categories').filter(b => !R.FOOTERS[b.footer]); };
  Renderer.prototype.typeResult = function (button) { return String(button.action || '').replace(/^category:/, ''); };
  Renderer.prototype.typeDescription = function (button) {
    let text = button.description;
    if (L.isDict(text)) text = text[this.language] || text.en || Object.values(text)[0] || '';
    return text ? this.ctx.translate(String(text)) : '';
  };
  Renderer.prototype.typePanel = function (button, rect, chosen, colours, p, side) {
    const ctx = this.ctx, c = ctx.ctx, px = p.px, [x, y, w, h] = rect;
    const logo = this.journeyLogo(button.logo), result = this.typeResult(button);
    const own = this.journeyPicture(button.image || TYPE_IMAGES[result] || TYPE_IMAGES[String(button.id)]);
    const picture = own ? D.image(own) : null;
    c.save();
    c.beginPath(); c.rect(x, y, w, h); c.clip();
    if (picture) {
      const share = Math.max(side[0] / picture.naturalWidth, side[1] / picture.naturalHeight);
      const pw = picture.naturalWidth * share, ph = picture.naturalHeight * share;
      c.imageSmoothingQuality = 'high';
      c.drawImage(picture, x + (w - pw) / 2, y + (h - ph) / 2, pw, ph);
      if (!chosen) { c.globalCompositeOperation = 'multiply'; c.fillStyle = 'rgb(120,120,128)'; c.fillRect(x, y, w, h); c.globalCompositeOperation = 'source-over'; }
    } else {
      // Sans image : son logo flou, assombri
      c.fillStyle = css(DARK); c.fillRect(x, y, w, h);
      const img = own ? null : D.image(logo);
      if (img) {
        const size = [Math.max(8, Math.floor(w / 4)), Math.max(8, Math.floor(h / 4))];
        c.drawImage(kept(['type', logo, size].join(), () => { const [base, b] = canvasOf(size[0], size[1]); drawCover(b, img, size[0], size[1]); return blur(base, 6); }), x, y, w, h);
      }
      c.fillStyle = css(DARK, chosen ? 90 : 175); c.fillRect(x, y, w, h);
    }
    if (chosen) ctx.fillRect(p.portrait ? [x, y, px(10), h] : [x, y, w, px(8)], colours.accent);
    const [logoSide, nameSize, gap] = p.portrait ? (chosen ? [px(210), px(84), px(8)] : [px(130), px(56), px(4)]) : (chosen ? [px(170), px(84), px(10)] : [px(130), px(58), px(8)]);
    const room = w - 2 * px(24), centre = x + int(w / 2);
    const name = this.jText(ctx.translate(this.buttonText(button)), nameSize, room);
    const description = chosen ? this.typeDescription(button) : '';
    let lines = description ? this.jCut(description, px(34), room) : [];
    if (lines.length > 2) { lines = lines.slice(0, 2); lines[1] = lines[1].replace(/[.,;:]+$/, '') + '…'; }
    lines = lines.map(line => this.jText(line, px(34), room));
    const games = result === 'favorites' || result === 'favoris' ? this.favoriteList || [] : this.data.games[result];
    const count = games ? games.length : null;
    const countText = count === null ? '' : ctx.translate(count === 1 ? 'games-count-one' : 'games-count').replace('{count}', String(count));
    const pillH = chosen ? px(50) : px(44);
    // (l'ombre de chaque texte compte dans sa hauteur)
    const offset = (size) => Math.max(2, Math.floor(size / 22));
    const block = logoSide + gap + name.h + offset(nameSize) + lines.reduce((sum, line) => sum + line.h + offset(px(34)), 0) + px(14) + (countText ? pillH : 0);
    let at = p.portrait || !picture ? y + int((h - block) / 2) : Math.max(y + px(16), Math.min(y + int(h * 0.42), Math.min(p.buttonsY, y + h) - px(16) - block));
    this.jLogo(logo, logoSide, [centre, at + int(logoSide / 2)]);
    at += logoSide + gap;
    const put = (label, size, colour) => {
      const o = offset(size), left = centre - int((label.w + o) / 2);
      this.jPut(label, left + o, at + o, [0, 0, 0], 170);
      this.jPut(label, left, at, colour);
      at += label.h + o;
    };
    put(name, nameSize, [255, 255, 255]);
    for (const line of lines) put(line, px(34), [235, 237, 245]);
    at += px(14);
    if (countText) {
      const label = this.jText(countText, px(30)), width = Math.max(px(150), label.w + px(40));
      this.jBox([centre - int(width / 2), at, width, pillH], int(pillH / 2), css(chosen ? [255, 255, 255] : mix(DARK, [255, 255, 255], 0.25)));
      this.jPut(label, centre - int(label.w / 2), at + int(pillH / 2) - int(label.h / 2), chosen ? INK : [255, 255, 255]);
    }
    ctx.fillRect(p.portrait ? [x, y, w, Math.max(1, px(3))] : [x, y, Math.max(1, px(3)), h], [0, 0, 0]);
    c.restore();
  };

  // ------------------------------------------------------------------ Choix du jeu : la regle, la rangee
  Renderer.prototype.journeyTexts = function () { return DATA().texts[this.language] || DATA().texts.en; };
  Renderer.prototype.drawRule = function (rect, colours, p) {
    const px = p.px, [x, y, w, h] = rect, bottom = y + h;
    const head = this.jText(this.ctx.translate('game-rule').toUpperCase(), px(26));
    this.jPut(head, x, y, colours.accent);
    const top = y + head.h + px(8), paragraphs = [];
    for (let line of this.journeyTexts().description.split('-----')[0].split('\n')) {
      line = line.trim();
      if (!line) continue;
      const last = paragraphs[paragraphs.length - 1];
      if (last && !/[.!?:]$/.test(last) && !/^([-•*–]|\d+[.)/])/.test(line)) paragraphs[paragraphs.length - 1] = last + ' ' + line;
      else paragraphs.push(line);
    }
    const columns = p.portrait ? 1 : 2, gap = px(40), width = Math.floor((w - (columns - 1) * gap) / columns), smallest = px(18);
    let size = px(32), rows, step, per;
    for (;;) {
      step = int(size * 1.18);
      rows = [].concat(...paragraphs.map(line => this.jCut(line, size, width)));
      per = Math.max(1, Math.floor((bottom - top) / step));
      if (rows.length <= per * columns || size <= smallest) break;
      size = Math.max(smallest, size - Math.max(1, px(2)));
    }
    rows.slice(0, per * columns).forEach((row, n) => this.jPut(this.jText(row, size), x + Math.floor(n / per) * (width + gap), top + (n % per) * step, colours.text));
  };
  Renderer.prototype.drawRow = function (row, game, colours, p) {
    const px = p.px, c = this.ctx.ctx;
    const size = Math.max(px(40), int((row[3] - px(52)) / 1.25)), big = int(size * 1.25), gap = Math.max(2, int(px(20) * size / Math.max(1, px(150))));
    const y = row[1] + big - size, limit = row[0] + row[2] - int(size * 1.35);
    const entries = this.data.games.classic || [], selected = Math.max(0, entries.indexOf(game));
    let first = 0;
    const fits = () => {
      let x = row[0] + Math.min(2, first) * (size + gap);
      for (let n = first; n <= selected; n++) { const width = n === selected ? big : size; if (x + width > limit) return false; x += width + gap; }
      return true;
    };
    while (first < selected && !fits()) first++;
    const tile = (index, x, top, side, chosen, alpha) => {
      const [low, high, pairs] = DATA().players[entries[index]] || [1, 12, false], playable = low <= 3 && high >= 3 && !pairs;
      c.save();
      if (alpha !== undefined) c.globalAlpha = alpha / 255;
      this.jBox([x, top, side, side], int(side * (chosen ? 0.15 : 0.147)), css(chosen ? colours['tile-selected'] : colours.tile));
      const logoSide = int(side * 0.76);
      this.jLogo(this.journeyLogo(entries[index]), logoSide, [x + int(side / 2), top + int(side * 0.08) + int(logoSide / 2)], playable ? undefined : 90 / 255, !playable);
      if ((this.favoriteList || []).includes(entries[index])) this.jStar([x + int(side * 0.17), top + int(side * 0.17)], int(side * 0.1), colours.favorite);
      c.restore();
    };
    let x = row[0];
    for (const [index, alpha] of [[first - 2, 50], [first - 1, 120]]) if (index >= 0) { tile(index, x, y, size, false, alpha); x += size + gap; }
    let index = first;
    for (; index < entries.length; index++) {
      const chosen = index === selected, side = chosen ? big : size;
      if (x + side > limit) break;
      const top = y - (side - size);
      if (chosen) this.jGlow([x, top, side, side], colours.accent, colours.dark, px(26), 110, px(26));
      tile(index, x, top, side, chosen);
      if (chosen) {
        const label = this.jText(game, px(30), side + 2 * gap + size);
        this.jPut(label, x + int(side / 2) - int(label.w / 2), y + size + px(12), colours.text);
      }
      x += side + gap;
    }
    for (const alpha of [120, 50]) { if (index >= entries.length) break; tile(index++, x, y, size, false, alpha); x += size + gap; }
  };

  // ------------------------------------------------------------------ Options du jeu : les options, l'explication
  const OPTION = 1;   // (l'option choisie : Affichage, comme dans l'editeur du jeu)
  Renderer.prototype.drawOptionRows = function (panel, colours, p) {
    const px = p.px, c = this.ctx.ctx, options = this.journeyTexts().options, menu = this.menu('options');
    const [rowH, gap, textSize] = p.portrait ? [px(84), px(12), px(38)] : [px(90), px(14), px(34)];
    const wanted = parseInt(p.portrait ? menu.columns_portrait : menu.columns, 10);
    const columns = Math.max(1, Math.min(3, Number.isNaN(wanted) ? (p.portrait ? 1 : 2) : wanted));
    const inner = [panel[0] + px(20), panel[1] + px(20), panel[2] - 2 * px(20), panel[3] - 2 * px(20)];
    const width = Math.floor((inner[2] - (columns - 1) * px(20)) / columns), rows = Math.max(1, Math.ceil(options.length / columns));
    const step = rowH + gap, fit = Math.max(1, Math.floor((inner[3] + gap) / step)), bottom = inner[1] + inner[3];
    const view = rows <= fit ? inner[3] : (fit - 1) * step + int(rowH / 2);
    const rects = options.map((o, i) => [inner[0] + Math.floor(i / rows) * (width + px(20)), inner[1] + (i % rows) * step, width, rowH]);
    const row = (i, selected) => {
      const [x, y, w, h] = rects[i], middle = y + int(h / 2);
      if (selected) {
        this.jGlow(rects[i], colours.accent, colours.dark, px(18), 80, px(20));
        this.jBox(rects[i], px(20), css(colours['tile-selected']));
      }
      const colour = selected ? colours['tile-text-selected'] : colours.text;
      this.jChevron([x + w - px(162), middle], px(22), colour, -1, px(3));
      this.jChevron([x + w - px(22), middle], px(22), colour, 1, px(3));
      const value = this.jText(options[i].value, textSize, px(104));
      this.jPut(value, x + w - px(92) - int(value.w / 2), middle - int(value.h / 2), colour);
      const label = this.jText(options[i].label, textSize, w - px(26) - px(200));
      this.jPut(label, x + px(26), middle - int(label.h / 2), colour);
    };
    c.save();
    c.beginPath(); c.rect(...inner); c.clip();
    options.forEach((o, i) => { if (rects[i][1] <= bottom) row(i, false); });
    if (rows > fit) {
      const height = px(60), base = colours.dark ? [24, 26, 34] : [250, 250, 252], fade = c.createLinearGradient(0, bottom - height, 0, bottom);
      fade.addColorStop(0, css(base, 0)); fade.addColorStop(1, css(base, 230));
      c.fillStyle = fade; c.fillRect(inner[0], bottom - height, inner[2], height);
    }
    c.restore();
    if (OPTION < options.length && rects[OPTION][1] < inner[1] + view) {
      c.save(); c.beginPath(); c.rect(...panel); c.clip(); row(OPTION, true); c.restore();
    }
    const more = rects.filter(r => r[1] + r[3] > inner[1] + view).length;
    if (more) {
      const text = this.ctx.translate(more === 1 ? 'journey-more-options-one' : 'journey-more-options').replace('{count}', String(more));
      const label = this.jText(text, px(28)), box = [0, 0, label.w + px(80), px(50)];
      box[0] = panel[0] + int(panel[2] / 2) - int(box[2] / 2); box[1] = panel[1] + panel[3] - int(box[3] / 2);
      const middle = box[1] + int(box[3] / 2), x = box[0] + box[2] - px(36);
      this.jBox(box, int(box[3] / 2), css(colours['tile-selected']));
      this.jPut(label, box[0] + px(26), middle - int(label.h / 2), colours['tile-text-selected']);
      this.jLines([[x - px(12), middle - px(6)], [x, middle + px(6)], [x + px(12), middle - px(6)]], colours['tile-text-selected'], Math.max(2, px(3)));
    }
  };
  Renderer.prototype.drawOptionCard = function (box, colours, p) {
    const px = p.px, tr = (key) => this.ctx.translate(key), option = this.journeyTexts().options[OPTION];
    if (!option) return;
    const pad = px(35), x = box[0] + pad, width = box[2] - 2 * pad, bottom = box[1] + box[3];
    let y = box[1] + pad;
    const head = this.jText(option.label.toUpperCase(), px(26), width);
    this.jPut(head, x, y, colours.accent);
    y += head.h + px(10);
    const reserve = (option.values ? (p.portrait ? px(40) : px(90)) : 0) + (option.advice ? px(70) : 0), size = px(34), step = int(size * 1.15);
    for (const line of this.jWrapped(option.help || tr('option-no-help'), size, width, Math.max(1, Math.floor((bottom - pad - reserve - y) / step)))) { this.jPut(line, x, y, colours.text); y += step; }
    y += px(20);
    if (option.values && p.portrait) {
      const line = this.jText(tr('option-values').replace('{values}', option.values), px(30), width);
      this.jPut(line, x, Math.min(y, bottom - pad - line.h), colours.muted);
      y += line.h + px(8);
    } else if (option.values) {
      const title = this.jText(tr('journey-values').toUpperCase(), px(22));
      this.jPut(title, x, y, colours.muted);
      y += title.h + px(4);
      for (const line of this.jWrapped(option.values, px(32), width, 2)) { this.jPut(line, x, y, colours.text); y += line.h; }
      y += px(14);
    }
    if (option.advice && y < bottom - pad - px(30)) {
      for (const line of this.jWrapped(tr('option-advice').replace('{advice}', option.advice), px(28), width, Math.max(1, Math.floor((bottom - pad - y) / px(32))))) { this.jPut(line, x, y, colours.ok); y += line.h; }
    }
  };

  root.MenusJourney = { columnKey: columnKey, BUTTONS: BUTTONS, DEFAULTS: DEFAULTS, placed: placed };
})(typeof window !== 'undefined' ? window : globalThis);
