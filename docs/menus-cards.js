// Type de jeu, Choix du jeu et Options du jeu presentes en cartes (layout cards) dans l'apercu, dessines comme
// le jeu (include/cchoice.py, cgamechoice.py, coptionschoice.py) et modifies comme dans son editeur
// (include/cchoiceeditor.py) : menus > <ecran> > places (places_portrait debout), columns, details, hidden.
(function (root) {
  'use strict';
  const D = root.MenusDraw, R = root.MenusRender, J = root.MenusJourney;
  const Renderer = R.Renderer;
  const DATA = () => MENUS_DATA.cards;     // (const de menus-data.js : pas sur window)
  const SHARED = () => MENUS_DATA.journey;
  const int = Math.trunc;
  const PLAYERS = 3, OPTION = 1;           // (comme l'editeur du jeu : 3 joueurs, la deuxieme option choisie)
  const WHITE = [255, 255, 255], BLACK = [0, 0, 0];
  const STEPS = ['step-players', 'step-type', 'step-game', 'step-options', 'step-play'];
  const STEP_OF_MENU = { categories: 2, games: 3, options: 4 };
  const BAR_HEIGHT = 0.1, HELP_TOP = 0.122, HELP_HEIGHT = 0.052, GAP = 0.0085;

  // ------------------------------------------------------------------ couleurs (cchoice.colours)
  const mix = (a, b, share) => [0, 1, 2].map(i => int(a[i] + (b[i] - a[i]) * share));
  const light = (c) => 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2] > 150;
  const visible = (c) => Array.isArray(c) && c.length >= 3 && !(c.length > 3 && c[3] === 0);
  const distance = (a, b) => [0, 1, 2].reduce((sum, i) => sum + Math.abs(a[i] - b[i]), 0);
  const css = (c, alpha) => `rgba(${c[0]},${c[1]},${c[2]},${alpha === undefined ? 1 : alpha / 255})`;
  const contrast = (c) => (light(c) ? BLACK : WHITE);
  const readable = (text, background) => (visible(text) && distance(text, background) > 200 ? text.slice(0, 3)
    : (light(background) ? [20, 20, 24] : [245, 245, 247]));
  Renderer.prototype.cardColours = function () {
    const menu = this.ctx.colors, look = R.tileLook(menu);
    const first = (list, test) => { const found = list.find(c => visible(c) && (!test || test(c))); return found ? found.slice(0, 3) : null; };
    let text = visible(look['tile-text']) ? look['tile-text'] : (menu['menu-text-black'] || BLACK);
    const card = first([look['tile-bg'], menu['menu-buttons']]) || (light(text) ? [38, 38, 44] : [235, 235, 238]);
    const selected = first([look['tile-selected'], menu['menu-selected']], c => distance(c, card) > 60) || mix(card, contrast(card), 0.3);
    text = readable(text, card);
    const textSelected = readable(look['tile-text-selected'] || menu['menu-text-white'], selected);
    const accent = first([look['tile-border'], menu['menu-border'], menu['menu-selected']], c => distance(c, selected) > 150) || textSelected;
    return { card: card, selected: selected, text: text, textSelected: textSelected, muted: mix(text, card, 0.3),
             mutedSelected: mix(textSelected, selected, 0.25), accent: accent, done: (menu['menu-ok'] || [40, 170, 90]).slice(0, 3), look: look };
  };
  Renderer.prototype.cardRadius = function (value) {
    // Screen.get_radius
    const own = this.ctx.colors['border-radius'];
    return own === 'max' ? int(value) : Math.min(int(value), int(Number(own) || 0));
  };

  // ------------------------------------------------------------------ places et reglages (cgamechoice, cchoiceeditor)
  Renderer.prototype.cardSetting = function (name, key, portrait, usual) {
    // key_portrait sur un ecran debout, sinon key
    const menu = this.menu(name), own = portrait ? menu[key + '_portrait'] : undefined;
    const value = own === undefined || own === null ? menu[key] : own;
    return value === undefined || value === null ? usual : value;
  };
  Renderer.prototype.cardDetails = function (name, portrait) {
    return name !== 'categories' && this.cardSetting(name, 'details', portrait, true) !== false &&
      !(Array.isArray(this.menu(name).hidden) && this.menu(name).hidden.includes('details'));
  };
  Renderer.prototype.cardHidden = function (name, portrait) {
    const own = this.menu(name).hidden, spec = DATA().screens[name];
    const hidden = (Array.isArray(own) ? own : []).filter(id => spec.removable.includes(id));
    if (spec.details && !this.cardDetails(name, portrait)) hidden.push('details');
    return hidden;
  };
  Renderer.prototype.cardPlaces = function (name) {
    const width = this.ctx.width, height = this.ctx.height, portrait = height > width, kind = portrait ? 'portrait' : 'landscape';
    const data = DATA().places[name];
    const parts = Object.assign({}, data.usual[kind], this.cardDetails(name, portrait) || name === 'categories' ? {} : data.wide[kind]);
    const defaults = {};
    for (const id of Object.keys(DATA().screens[name].elements)) {
      if (!parts[id]) continue;
      const [x, y, w, h] = parts[id];
      defaults[id] = [int(x * width), int(y * height), int(w * width), int(h * height)];
    }
    const places = J.placed(this.menu(name), defaults, { width: width, height: height, portrait: portrait });
    // Retour de Type de jeu : le bouton du bas du menu, sa place est dans ses boutons
    const back = name === 'categories' ? this.cardFooter() : null;
    if (back) {
      const units = new root.MenusLayout.Units([width, height], this.menus.resolution);
      defaults.back = this.ctx.footerRect(R.FOOTERS[back.footer]).map(int);
      places.back = root.MenusLayout.isDict(back.place) ? root.MenusLayout.placeRect(back.place, units).map(int) : defaults.back.slice();
    }
    return { portrait: portrait, defaults: defaults, places: places };
  };
  // cchoiceeditor.ChoiceEditor.footer : le bouton Retour de Type de jeu (null : le menu n'en a pas)
  Renderer.prototype.cardFooter = function () { return this.items('categories').find(b => R.FOOTERS[b.footer]) || null; };
  Renderer.prototype.cardColumns = function (name, portrait) {
    const [low, high] = DATA().limits[name], usual = DATA().columns[name][portrait ? 'portrait' : 'landscape'];
    const value = parseInt(this.cardSetting(name, 'columns', portrait, usual), 10);
    return Math.max(low, Math.min(high, Number.isNaN(value) ? usual : value));
  };

  // ------------------------------------------------------------------ formes
  Renderer.prototype.cBox = function (rect, colour, radius, alpha, width) {
    if (!visible(colour)) return;
    if (width) this.jBox(rect, Math.max(0, int(radius)), null, css(colour), width);
    else this.jBox(rect, Math.max(0, int(radius)), css(colour, alpha));
  };
  Renderer.prototype.cImage = function (url, x, y, side, grey) {
    const img = url ? D.image(url) : null;
    if (!img) return;
    const share = side / Math.max(img.naturalWidth, img.naturalHeight), c = this.ctx.ctx;
    c.save();
    if (grey) c.filter = 'grayscale(1)';
    c.drawImage(img, x, y, int(img.naturalWidth * share), int(img.naturalHeight * share));
    c.restore();
  };
  Renderer.prototype.cPolygon = function (points, colour) {
    const c = this.ctx.ctx;
    c.beginPath();
    points.forEach(([x, y]) => c.lineTo(x, y));
    c.closePath(); c.fillStyle = css(colour); c.fill();
  };
  const centred = (label, rect) => [rect[0] + int(rect[2] / 2) - int(label.w / 2), rect[1] + int(rect[3] / 2) - int(label.h / 2)];
  Renderer.prototype.cClip = function (rect, draw) {
    const c = this.ctx.ctx;
    c.save(); c.beginPath(); c.rect(...rect); c.clip();
    try { draw(); } finally { c.restore(); }
  };
  // cgamechoice.look_button : le nom et l'aspect choisis (looks du menu : {back: {shape...}}), sinon une pastille
  // (la principale n'est plus coloree en permanence : elle paraissait choisie)
  Renderer.prototype.cButton = function (name, place, rect, text, look, star, selected) {
    const own = (this.menu(name).looks || {})[place], background = selected ? look.selected : look.card;
    if (own && typeof own === 'object') {
      const button = Object.assign({ text: text }, own, { id: place }), ctx = this.ctx;
      text = this.buttonText(button);
      if (Object.keys(own).some(k => k !== 'id' && k !== 'text')) {
        if (R.STYLE_KEYS.some(k => k in button) || button.icon || button.style) {
          const units = new root.MenusLayout.Units([ctx.width, ctx.height], this.menus.resolution);
          ctx.styledButton(rect, this.footerStyle(this.menu(name), button), ctx.translate(text), R.buttonIcon(button), selected ? 'selected' : 'normal', units, null, {});
        } else ctx.footerButton(Boolean(selected), text, 'return', rect);
        return;
      }
    }
    this.cBox(rect, background, Math.floor(rect[3] / 2));
    if (selected) {
      // Le cadre autour (comme les tuiles choisies)
      const ring = Math.max(3, Math.floor(rect[3] / 14)), frame = [rect[0] - ring, rect[1] - ring, rect[2] + 2 * ring, rect[3] + 2 * ring];
      this.cBox(frame, readable(look.accent, background), Math.floor(frame[3] / 2), 255, ring);
    }
    const label = this.jText(this.ctx.translate(text), rect[3] * 0.6, rect[2] - rect[3] - (star ? int(rect[3] * 0.36) * 2 : 0));
    let x = rect[0] + int(rect[2] / 2) - Math.floor(label.w / 2);
    const middle = rect[1] + int(rect[3] / 2);
    if (star) {
      const size = int(rect[3] * 0.36);
      x += size;
      this.jStar([x - int(size * 1.4), middle], size, this.ctx.colors['menu-favorite'] || [245, 170, 20]);
    }
    this.jPut(label, x, middle - Math.floor(label.h / 2), readable(selected ? look.textSelected : look.text, background));
  };
  Renderer.prototype.cMore = function (area, key, count, look) {
    // « ▼ encore … plus bas »
    if (!count) return;
    const height = Math.max(24, int(this.ctx.height * 0.042));
    const label = this.jText(this.ctx.translate(count === 1 ? key + '-one' : key).replace('{count}', String(count)), height * 0.62);
    const width = label.w + int(height * 1.9);
    const box = [area[0] + int(area[2] / 2) - int(width / 2), area[1] + area[3] - int(height * 0.25) - height, width, height];
    this.cBox(box, mix(look.card, contrast(look.card), 0.12), Math.floor(height / 2));
    const x = box[0] + int(height * 0.6), y = box[1] + int(height / 2), size = height * 0.26;
    this.cPolygon([[x - size, y - size * 0.6], [x + size, y - size * 0.6], [x, y + size * 0.6]], look.accent);
    this.jPut(label, box[0] + int(height * 1.1), y - Math.floor(label.h / 2), look.text);
  };
  Renderer.prototype.cScrollbar = function (area, total, look) {
    if (total <= area[3]) return;
    const width = Math.max(4, int(this.ctx.width * 0.004));
    const track = [area[0] + area[2] - 2 * width, area[1] + width * 3, width, area[3] - width * 6];
    this.cBox(track, look.muted, Math.floor(width / 2));
    this.cBox([track[0] - 1, track[1], width + 2, Math.max(width * 4, int(track[3] * area[3] / total))], look.accent, width);
  };

  // ------------------------------------------------------------------ les etapes et l'aide (cchoice.header)
  Renderer.prototype.cHeader = function (name, look) {
    const W = this.ctx.width, side = Math.min(W, this.ctx.height), current = STEP_OF_MENU[name];
    const height = int(side * BAR_HEIGHT), middle = int(height / 2), labels = STEPS.map(step => this.ctx.translate(step));
    this.cBox([0, 0, W, height], look.card, 0, 235);
    let radius = int(height * 0.26), size = height * 0.36, joint = int(height * 0.4), space = int(height * 0.14), left = int(W * 0.035);
    const room = W - 2 * left;
    const needed = (all) => labels.reduce((sum, label, i) => sum + (all || i + 1 === current ? this.jText(label, size * (i + 1 === current ? 1.12 : 1)).w : 0), 0) +
      labels.length * (2 * radius + space) + (labels.length - 1) * (joint + 2 * space);
    while (needed(true) > room && size >= height * 0.22) size *= 0.92;
    const short = needed(true) > room;
    while (short && needed(false) > room && radius > height * 0.12) {
      radius = int(radius * 0.9); joint = int(joint * 0.85); space = Math.max(2, int(space * 0.85));
    }
    if (short) left = Math.max(left, Math.floor((W - needed(false)) / 2));
    let x = left;
    labels.forEach((label, i) => {
      const done = i + 1 < current, now = i + 1 === current, circle = done ? look.done : now ? look.accent : look.muted;
      this.ctx.circle([x + radius, middle], radius, circle);
      if (done) this.jTick([x + radius, middle], radius * 1.1, WHITE);
      else {
        const number = this.jText(String(i + 1), radius * 1.4);
        this.jPut(number, x + radius - int(number.w / 2), middle - int(number.h / 2), readable(WHITE, circle));
      }
      x += 2 * radius + space;
      if (!short || now) {
        const text = this.jText(label, size * (now ? 1.12 : 1));
        this.jPut(text, x, middle - Math.floor(text.h / 2), done || now ? look.text : look.muted);
        x += text.w;
      }
      if (i < labels.length - 1) {
        x += space;
        this.jLines([[x, middle], [x + joint, middle]], look.muted, Math.max(2, Math.floor(height / 40)));
        x += joint + space;
      }
    });
    const help = this.textLook(name, 'subtitle')[0];
    if (!help) return;
    const high = int(side * HELP_HEIGHT), text = this.jText(this.ctx.translate(help), high * 0.62, int(W * 0.94) - 2 * high);
    const rect = [Math.floor(W / 2) - int((text.w + 2 * high) / 2), int(side * HELP_TOP), text.w + 2 * high, high];
    this.cBox(rect, look.card, Math.floor(high / 2), 235);
    this.jPut(text, ...centred(text, rect), look.text);
  };

  // ------------------------------------------------------------------ Type de jeu : une carte par type
  // cchoice.cards_places : en rangee, deux par rangee sur un ecran debout
  function cardsRects(count, area, portrait, W) {
    const columns = portrait ? 2 : Math.max(1, count), rows = Math.max(1, Math.ceil(count / columns)), gap = int(W * 0.023);
    let w = Math.floor((area[2] - (columns - 1) * gap) / columns), h = Math.floor((area[3] - (rows - 1) * gap) / rows);
    if (portrait) h = Math.min(h, int(w * 1.35)); else w = Math.min(w, int(h / 1.45));
    const x0 = area[0] + Math.floor((area[2] - columns * w - (columns - 1) * gap) / 2);
    const y0 = area[1] + Math.floor((area[3] - rows * h - (rows - 1) * gap) / 2);
    return Array.from({ length: count }, (_, i) => {
      const row = Math.floor(i / columns), column = i % columns, inRow = Math.min(columns, count - row * columns);
      return [x0 + Math.floor((columns - inRow) * (w + gap) / 2) + column * (w + gap), y0 + row * (h + gap), w, h];
    });
  }
  Renderer.prototype.typeCard = function (button, rect, selected, look) {
    const [x, y, w, h] = rect, centre = x + int(w / 2), own = look.look['tile-radius'];
    const radius = own === null || own === undefined || own === 'round' ? this.cardRadius(w * 0.08) : int(h * Math.min(50, own) / 100);
    const background = selected ? look.selected : look.card, text = selected ? look.textSelected : look.text, muted = selected ? look.mutedSelected : look.muted;
    this.cBox(rect, background, radius);
    if (selected) this.cBox(rect, look.accent, radius, 255, Math.max(3, int(w * 0.012)));
    const pad = int(w * 0.05), shortcut = this.buttonLabel(button, {});
    if (shortcut) {
      const label = this.jText(shortcut.toUpperCase(), h * 0.04), box = [x + pad, y + pad, label.w + pad, label.h + Math.floor(pad / 3)];
      this.cBox(box, mix(background, BLACK, 0.15), Math.floor(box[3] / 4));
      this.jPut(label, ...centred(label, box), muted);
    }
    const side = int(Math.min(w * 0.62, h * 0.36)), top = y + int(h * 0.08);
    this.cImage(this.journeyLogo(button.logo), centre - Math.floor(side / 2), top, side);
    let at = top + side + int(h * 0.04);
    const name = this.jText(this.ctx.translate(this.buttonText(button)), h * 0.085, w - 2 * pad);
    this.jPut(name, centre - int(name.w / 2), at, text);
    at += name.h + int(h * 0.02);
    const description = this.typeDescription(button);
    if (description) for (const line of this.jWrapped(description, h * 0.045, w - 2 * pad, 3)) { this.jPut(line, centre - int(line.w / 2), at, muted); at += line.h; }
    const result = this.typeResult(button), games = result === 'favorites' || result === 'favoris' ? this.favoriteList || [] : this.data.games[result];
    if (games) {
      const label = this.jText(this.ctx.translate(games.length === 1 ? 'games-count-one' : 'games-count').replace('{count}', String(games.length)), h * 0.042);
      const box = [0, 0, label.w + 2 * pad, label.h + Math.floor(pad / 2)];
      box[0] = centre - int(box[2] / 2); box[1] = y + h - pad - box[3];
      this.cBox(box, mix(background, BLACK, 0.18), Math.floor(box[3] / 2));
      this.jPut(label, ...centred(label, box), text);
    }
  };

  // ------------------------------------------------------------------ Choix du jeu (GameChoice)
  Renderer.prototype.cGame = function (game) {
    const key = game.replace(/ /g, '_') + '-name', name = this.ctx.translate(key);
    return name === key ? game.replace(/_/g, ' ') : name;
  };
  const playersOf = (game) => SHARED().players[game] || [0, 0, false];
  const playable = (game) => { const [low, high, pairs] = playersOf(game); return low <= PLAYERS && PLAYERS <= high && !(pairs && PLAYERS % 2); };
  Renderer.prototype.cGameTiles = function (area, columns, look) {
    const W = this.ctx.width, games = this.data.games.classic || [], gap = Math.max(4, int(W * GAP));
    const w = Math.max(40, Math.floor((area[2] - 2 * gap - int(W * 0.012) - (columns - 1) * gap) / columns)), h = int(w * 1.09);
    const total = Math.ceil(games.length / columns) * (h + gap) + gap, chosen = Math.max(0, games.indexOf(SHARED().game));
    const rects = games.map((g, i) => [area[0] + gap + (i % columns) * (w + gap), area[1] + gap + Math.floor(i / columns) * (h + gap), w, h]);
    const tile = (i) => {
      const [x, y] = rects[i], selected = i === chosen, ok = playable(games[i]), radius = int(w * 0.11);
      this.cBox(rects[i], selected ? look.selected : mix(look.card, contrast(look.card), 0.07), radius);
      if (selected) this.cBox(rects[i], look.accent, radius, 255, Math.max(3, Math.floor(w / 34)));
      const side = int(w * 0.69), centre = x + int(w / 2);
      this.cImage(this.journeyLogo(games[i]), centre - Math.floor(side / 2), y + int(h * 0.39) - Math.floor(side / 2), side, !ok);
      const name = this.jText(this.cGame(games[i]), h * 0.15, w - Math.floor(w / 10));
      this.jPut(name, centre - int(name.w / 2), y + int(h * 0.75) - Math.floor(name.h / 4), !ok ? look.muted : selected ? look.textSelected : look.text);
      if ((this.favoriteList || []).includes(games[i])) this.jStar([x + int(w * 0.12), y + int(w * 0.12)], int(w * 0.07), this.ctx.colors['menu-favorite'] || [245, 170, 20]);
    };
    this.cClip([area[0] + 2, area[1] + 2, area[2] - 4, area[3] - 4], () => rects.forEach((r, i) => { if (r[1] <= area[1] + area[3]) tile(i); }));
    this.cScrollbar(area, total, look);
    this.cMore(area, 'more-games-below', rects.filter(r => r[1] + r[3] > area[1] + area[3]).length, look);
  };
  // La regle d'un jeu dite en une fois (game_texts : sa description jusqu'aux options)
  Renderer.prototype.cRule = function () {
    return this.journeyTexts().description.split('-----\n')[0].split('\n').map(line => line.trim()).filter(Boolean).join(' ');
  };
  Renderer.prototype.cGameCard = function (box, look) {
    const tr = (key) => this.ctx.translate(key), [bx, by, bw, bh] = box, game = SHARED().game;
    const pad = int(bw * 0.06), half = Math.floor(pad / 2), side = int(Math.min(bw * 0.3, bh * 0.24)), smaller = Math.min(this.ctx.width, this.ctx.height);
    this.cImage(this.journeyLogo(game), bx + pad, by + half, side);
    const x = bx + pad + side + half, title = this.jText(this.cGame(game), side * 0.5, bx + bw - pad - x);
    this.jPut(title, x, by + half, look.text);
    const chipH = int(smaller * 0.046), label = this.jText(tr('game-playable').replace('{count}', String(PLAYERS)), chipH * 0.62);
    const chip = [x, by + half + title.h + Math.floor(chipH / 3), label.w + chipH, chipH];
    this.cBox(chip, this.ctx.colors['menu-ok'] || [40, 160, 70], Math.floor(chipH / 2));
    this.jPut(label, ...centred(label, chip), WHITE);
    let y = by + half + side + half;
    const width = bw - 2 * pad, size = Math.max(14, int(smaller * 0.031)), room = by + bh - pad - size * 2;
    const head = this.jText(tr('game-rule').toUpperCase(), size * 0.85);
    this.jPut(head, bx + pad, y, look.accent);
    y += head.h;
    for (const line of this.jWrapped(this.cRule(), size, width, Math.max(1, Math.floor((room - y) / (size * 1.1))))) { this.jPut(line, bx + pad, y, look.text); y += int(line.h * 0.98); }
    const [low, high, pairs] = playersOf(game);
    const players = this.jText(tr('game-players-range').replace('{low}', low).replace('{high}', high) + (pairs ? ' ' + tr('game-players-pairs') : ''), size, width);
    this.jPut(players, bx + pad, by + bh - pad - players.h, look.text);
  };
  Renderer.prototype.cNote = function (box, look) {
    // Pourquoi des jeux sont pales, avec le premier en exemple
    const game = (this.data.games.classic || []).find(g => !playable(g));
    if (!game) return;
    const tr = (key) => this.ctx.translate(key), [low, high] = playersOf(game), [x, y, w, h] = box;
    this.cBox(box, look.card, Math.floor(h / 2), 235);
    const example = low === high ? tr('game-players-only').replace('{count}', low) : tr('game-players-short').replace('{low}', low).replace('{high}', high);
    const text = tr('pale-games').replace('{count}', String(PLAYERS)).replace('{game}', this.cGame(game)).replace('{players}', example);
    const side = int(h * 0.7), middle = y + int(h / 2);
    this.cImage(this.journeyLogo(game), x + Math.floor(h / 3), middle - Math.floor(side / 2), side, true);
    const label = this.jText(text, h * 0.5, w - side - h);
    this.jPut(label, x + Math.floor(h / 3) + side + Math.floor(h / 4), middle - Math.floor(label.h / 2), look.muted);
  };

  // ------------------------------------------------------------------ Options du jeu (OptionsChoice)
  Renderer.prototype.cOptionTitle = function (box, look) {
    const tr = (key) => this.ctx.translate(key), [bx, by, bw, bh] = box, side = int(bh * 0.82), middle = by + int(bh / 2), game = SHARED().game;
    this.cBox(box, look.card, Math.floor(bh / 3), 245);
    this.cImage(this.journeyLogo(game), bx + Math.floor(bh / 5), middle - Math.floor(side / 2), side);
    let x = bx + Math.floor(bh / 5) + side + Math.floor(bh / 4);
    const title = this.jText(this.cGame(game), bh * 0.7, bw * 0.45), chipH = int(bh * 0.46);
    this.jPut(title, x, middle - Math.floor(title.h / 2), look.text);
    x += title.w + Math.floor(bh / 2);
    for (const text of [tr('players-chip').replace('{count}', String(PLAYERS)), tr('options-count').replace('{count}', String(this.journeyTexts().options.length))]) {
      const label = this.jText(text, chipH * 0.62), chip = [x, middle - Math.floor(chipH / 2), label.w + chipH, chipH];
      if (chip[0] + chip[2] > bx + bw - Math.floor(bh / 4)) break;
      this.cBox(chip, mix(look.card, contrast(look.card), 0.12), Math.floor(chipH / 2));
      this.jPut(label, ...centred(label, chip), look.text);
      x = chip[0] + chip[2] + Math.floor(chipH / 3);
    }
  };
  Renderer.prototype.cOptionRow = function (option, rect, selected, look) {
    const [x, y, w, h] = rect, middle = y + int(h / 2), pad = int(h * 0.28), radius = Math.floor(h / 4);
    const background = selected ? look.selected : look.card, text = selected ? look.textSelected : look.text, muted = selected ? look.mutedSelected : look.muted;
    this.cBox(rect, background, radius);
    if (selected) this.cBox(rect, look.accent, radius, 255, Math.max(3, Math.floor(h / 18)));
    const cw = int(Math.min(w * 0.42, h * 2.9)), seventh = Math.floor(h / 7);
    const control = [x + w - Math.floor(pad / 2) - cw, y + seventh, cw, h - 2 * seventh];
    let room;
    if (option.kind === 'switch') {
      const sh = control[3], sw = int(sh * 1.85), sx = control[0] + cw - sw, sy = control[1];
      this.cBox([sx, sy, sw, sh], option.on ? (this.ctx.colors['menu-ok'] || [40, 170, 90]) : mix(background, contrast(background), 0.2), Math.floor(sh / 2));
      this.ctx.circle([option.on ? sx + sw - Math.floor(sh / 2) : sx + Math.floor(sh / 2), sy + int(sh / 2)], Math.floor(sh / 2) - Math.max(2, Math.floor(sh / 10)), [250, 250, 250]);
      const value = this.jText(option.value, h * 0.42);
      this.jPut(value, sx - pad - value.w, middle - Math.floor(value.h / 2), option.on ? text : muted);
      room = sx - pad * 2 - value.w - (x + pad);
    } else {
      const [cx, cy, , ch] = control, size = ch * 0.22, arrows = option.kind !== 'text', cm = cy + int(ch / 2);
      this.cBox(control, mix(background, contrast(background), 0.1), Math.floor(ch / 2));
      if (arrows) for (const side of [-1, 1]) {
        const at = side < 0 ? cx + ch * 0.5 : cx + cw - ch * 0.5;
        this.cPolygon([[at - size * side, cm - size], [at + size * side, cm], [at - size * side, cm + size]], text);
      }
      const value = this.jText(option.value, h * 0.46, cw - (arrows ? 2 * ch : Math.floor(ch / 2)));
      this.jPut(value, ...centred(value, control), text);
      room = cx - pad - (x + pad);
    }
    const label = this.jText(option.label, h * 0.46, Math.max(40, room));
    this.jPut(label, x + pad, middle - Math.floor(label.h / 2), text);
  };
  Renderer.prototype.cOptionRows = function (area, columns, look) {
    const options = this.journeyTexts().options, W = this.ctx.width, smaller = Math.min(W, this.ctx.height);
    const gap = Math.max(4, int(smaller * 0.0093)), h = Math.max(34, int(smaller * 0.074)), rows = Math.max(1, Math.ceil(options.length / columns));
    const w = Math.floor((area[2] - (columns - 1) * gap - int(W * 0.01)) / columns), bottom = area[1] + area[3];
    const rects = options.map((o, i) => [area[0] + Math.floor(i / rows) * (w + gap), area[1] + (i % rows) * (h + gap), w, h]);
    this.cClip(area, () => options.forEach((o, i) => { if (rects[i][1] <= bottom) this.cOptionRow(o, rects[i], i === OPTION, look); }));
    this.cScrollbar(area, rows * (h + gap), look);
    this.cMore(area, 'more-options-below', rects.filter(r => r[1] + r[3] > bottom).length, look);
  };
  // Un code QR d'exemple (celui de la regle, sur la borne)
  Renderer.prototype.cQr = function (x, y, side) {
    const cells = 29, cell = side / cells, finder = (a, b) => [[2, 2], [cells - 9, 2], [2, cells - 9]].map(([c, r]) => [a - c, b - r]).find(([c, r]) => c >= -1 && r >= -1 && c <= 7 && r <= 7);
    this.ctx.fillRect([x, y, side, side], WHITE);
    let seed = 7;
    for (let b = 2; b < cells - 2; b++) for (let a = 2; a < cells - 2; a++) {
      seed = (seed * 1103515245 + 12345) % 2147483648;
      const near = finder(a, b);
      const black = near ? near.every(v => v >= 0 && v <= 6) && (near.some(v => v === 0 || v === 6) || near.every(v => v >= 2 && v <= 4)) : seed > 1073741824;
      if (black) { this.ctx.ctx.fillStyle = '#000'; this.ctx.ctx.fillRect(x + a * cell, y + b * cell, cell + 0.5, cell + 0.5); }
    }
  };
  Renderer.prototype.cExplanation = function (box, look) {
    const tr = (key) => this.ctx.translate(key), [bx, by, bw, bh] = box, smaller = Math.min(this.ctx.width, this.ctx.height), bottom = by + bh;
    const option = this.journeyTexts().options[OPTION], pad = int(Math.min(bw, bh) * 0.07), half = Math.floor(pad / 2), width = bw - 2 * pad;
    const size = Math.max(14, int(Math.min(smaller * 0.029, bw * 0.075))), qr = int(Math.min(width * 0.32, bh * 0.2));
    let y = by + half, ruleTop = bottom - half - Math.max(qr, int(size * 4.5));
    if (option) {
      const head = this.jText(tr('option-heading').toUpperCase(), size * 0.85);
      this.jPut(head, bx + pad, y, look.accent);
      y += head.h;
      const title = this.jText(option.label, size * 2.1, width);
      this.jPut(title, bx + pad, y, look.text);
      y += title.h + Math.floor(size / 3);
      for (const line of this.jWrapped(option.help || tr('option-no-help'), size * 1.15, width, Math.max(1, Math.floor((ruleTop - y - size * 6) / (size * 1.25))))) { this.jPut(line, bx + pad, y, look.text); y += int(line.h * 0.98); }
      y += Math.floor(size / 2);
      const rows = [];
      if (option.values) rows.push([tr('option-values').replace('{values}', option.values), look.text]);
      if (option.advice) rows.push([tr('option-advice').replace('{advice}', option.advice), (this.ctx.colors['menu-ok'] || [40, 170, 90])]);
      if (rows.length && y + rows.length * size * 1.3 + pad < ruleTop) {
        const lines = [].concat(...rows.map(([text, colour]) => this.jWrapped(text, size, width - pad, 2).map(line => [line, colour])));
        const frame = [bx + pad, y, width, lines.reduce((sum, [line]) => sum + line.h, 0) + half];
        this.cBox(frame, mix(look.card, contrast(look.card), 0.08), Math.floor(frame[3] / 4));
        let yy = frame[1] + Math.floor(pad / 4);
        for (const [line, colour] of lines) { this.jPut(line, frame[0] + half, yy, colour); yy += line.h; }
      }
    }
    ruleTop = Math.max(ruleTop, y + size);
    const top = ruleTop - int(size * 1.6);
    this.jLines([[bx + pad, top], [bx + bw - pad, top]], look.muted, Math.max(1, Math.floor(size / 12)));
    const head = this.jText(tr('game-rule-full').toUpperCase(), size * 0.85);
    this.jPut(head, bx + pad, top + Math.floor(size / 3), look.accent);
    y = top + Math.floor(size / 3) + head.h;
    const phone = this.jText(tr('rule-on-phone'), size * 0.8), last = bottom - half - phone.h - Math.floor(size / 3);
    for (const line of this.jWrapped(this.cRule(), size * 0.9, width - qr - half, Math.max(1, Math.floor((last - y) / (size * 0.95))))) { this.jPut(line, bx + pad, y, look.muted); y += line.h; }
    this.cQr(bx + bw - pad - qr, bottom - half - qr, qr);
    this.jPut(phone, bx + pad, bottom - half - phone.h, look.text);
  };

  // ------------------------------------------------------------------ un ecran en cartes
  // name : categories, games ou options ; focus : le bouton du bas montre choisi (null : aucun)
  Renderer.prototype.drawCards = function (name, focus) {
    const draw = () => {
      const ctx = this.ctx, menu = this.menu(name), look = this.cardColours(), { portrait, places, defaults } = this.cardPlaces(name), hidden = this.cardHidden(name, portrait);
      const shown = (id) => id in places && !hidden.includes(id);
      if (menu.background !== undefined && menu.background !== null) ctx.background(menu.background); else ctx.background();
      this.cHeader(name, look);
      if (name === 'categories') {
        const buttons = this.typeButtons(), rects = cardsRects(buttons.length, places.cards, portrait, ctx.width);
        buttons.forEach((button, i) => this.typeCard(button, rects[i], i === 0, look));
        const units = new root.MenusLayout.Units([ctx.width, ctx.height], this.menus.resolution);
        this.items(name).filter(b => R.FOOTERS[b.footer]).forEach(b => this.footer(menu, b, focus === 'back', units));
      } else if (name === 'games') {
        this.cBox(places.list, look.card, this.cardRadius(places.list[2] * 0.03), 235);
        if (shown('details')) this.cBox(places.details, look.card, this.cardRadius(places.details[2] * 0.05), 245);
        this.cGameTiles(places.list, this.cardColumns(name, portrait), look);
        if (shown('details')) this.cGameCard(places.details, look);
        if (shown('note')) this.cNote(places.note, look);
        this.cButton(name, 'back', places.back, 'back', look, false, focus === 'back');
        this.cButton(name, 'choose', places.choose, 'choose-game', look, false, focus === 'choose');
      } else {
        if (shown('title')) this.cOptionTitle(places.title, look);
        if (shown('details')) this.cBox(places.details, look.card, this.cardRadius(places.details[2] * 0.05), 245);
        this.cOptionRows(places.list, this.cardColumns(name, portrait), look);
        if (shown('details')) this.cExplanation(places.details, look);
        for (const [id, text] of [['back', 'back'], ['keep', 'keep-settings'], ['favorite', 'add-favorite'], ['launch', 'launch-game']]) this.cButton(name, id, places[id], text, look, id === 'favorite', focus === id);
      }
      return { zones: places, count: Object.keys(places).length, players: true, places: places, hidden: hidden, defaults: defaults, portrait: portrait };
    };
    return this.withSkin(name, draw);
  };
})(typeof window !== 'undefined' ? window : globalThis);
