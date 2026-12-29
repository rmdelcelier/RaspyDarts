// Un menu entier dans l'apercu, comme le jeu le compose (include/cscreen.py : run_menu,
// run_styled_menu, menu_styled, button_style, menu_text_look, game_menu, options_menu) et les
// fichiers de menus fusionnes comme include/cmenus.py (merge, button_changes).
(function (root) {
  'use strict';
  const L = root.MenusLayout;
  const D = root.MenusDraw;
  const LANGUAGES = ['fr', 'en', 'de', 'es', 'it', 'nl'];
  const STYLE_KEYS = ['shape', 'radius', 'background', 'border', 'shadow', 'selected', 'disabled', 'pressed'];
  const FOOTERS = { left: 'escape', center: 'refresh', right: 'return' };

  // cmenus.merge : dictionnaires cle par cle, listes remplacees, null supprime
  function merge(base, top) {
    if (!L.isDict(base) || !L.isDict(top)) return top;
    const result = Object.assign({}, base);
    for (const key of Object.keys(top)) {
      const value = top[key];
      if (value === null) delete result[key];
      else if (L.isDict(value) && L.isDict(result[key])) result[key] = merge(result[key], value);
      else result[key] = value;
    }
    return result;
  }
  function buttonId(button) { return String(button.id || button.action); }
  // cmenus.Menus.add_file : le fichier de l'utilisateur sur les menus par defaut
  function combine(defaults, user) {
    const content = JSON.parse(JSON.stringify(user || {}));
    for (const [name, menu] of Object.entries(content.menus || {})) {
      if (!L.isDict(menu)) continue;
      replaceButtons(menu);
      const changes = menu.button_changes;
      delete menu.button_changes;
      if (changes && !('buttons' in menu)) {
        const given = (((defaults.menus || {})[name]) || {}).buttons;
        const buttons = (Array.isArray(given) ? given : []).filter(L.isDict).map(b => Object.assign({}, b));
        for (const button of buttons) {
          const change = changes[buttonId(button)];
          if (L.isDict(change)) Object.assign(button, change);
        }
        menu.buttons = buttons;
      }
      // Une liste de boutons : ceux du jeu qu'elle ne nomme pas (un bouton d'une version plus
      // recente) s'ajoutent apres celui qui les precede dans le jeu (sinon apres les siens,
      // avant ceux du bas), sauf ceux retires (removed) ou remplaces (REPLACES)
      const removed = asList(menu.removed).map(String);
      delete menu.removed;
      if (!Array.isArray(menu.buttons)) continue;
      const named = new Set(menu.buttons.filter(b => L.isDict(b)).map(buttonId));
      const before = ((((defaults.menus || {})[name]) || {}).buttons || []);
      let extra = before.filter(b => L.isDict(b) && !named.has(buttonId(b)) && !removed.includes(buttonId(b)) &&
        !(REPLACES[buttonId(b)] || []).some(other => named.has(other))).map(b => Object.assign({}, b));
      const order = before.map(b => (L.isDict(b) ? buttonId(b) : null));
      // Tous les boutons places a la main (place : l'editeur des ecrans) : un nouveau qui le
      // demande (place_free) prend une place libre de sa taille ; les autres restent a
      // « Ajouter un bouton »
      const shown = menu.buttons.filter(b => L.isDict(b) && !b.footer && b.visible !== false);
      if (extra.length && shown.length && shown.every(b => L.isDict(b.place))) {
        const kept = [];
        // Parametres et Parametrage (cmenus.IMPORTANT_MENUS) : tous les nouveaux boutons montres, dans une place
        // libre, sinon les rangees se resserrent, sinon la page se range toute seule
        const important = IMPORTANT_MENUS.includes(name);
        let crowded = false;
        for (const [position, button] of extra.entries()) {
          if (shown.includes(button) || (important && (button.footer || button.visible === false))) { kept.push(button); continue; }
          const wanted = button.place_free;
          delete button.place_free;
          if (!wanted && !important) continue;
          const previous = order.slice(0, order.indexOf(buttonId(button)));
          let beside = null;
          for (const otherId of previous.slice().reverse()) {
            beside = shown.find(other => buttonId(other) === otherId) || null;
            if (beside) break;
          }
          const place = crowded ? null : freePlace(shown, menu.gap, beside);
          if (!place && important && !crowded) {
            const rest = extra.slice(position).filter(b => !b.footer && b.visible !== false);
            if (tighten(shown, rest)) { shown.push(...rest); kept.push(button); continue; }
          }
          if (!place && important) { crowded = true; kept.push(button); continue; }
          if (!place) continue;
          button.place = place;
          shown.push(button);
          kept.push(button);
        }
        if (crowded) for (const button of menu.buttons.concat(kept)) if (L.isDict(button) && !button.footer) delete button.place;
        extra = kept;
      }
      for (const button of extra) {
        delete button.place_free;
        takeLook(button, menu.buttons);
        const ids = menu.buttons.map(b => (L.isDict(b) ? buttonId(b) : null));
        // Son raccourci deja pris par un bouton du fichier : aucun
        if (button.shortcut && menu.buttons.some(b => L.isDict(b) && b.shortcut === button.shortcut)) delete button.shortcut;
        const previous = order.slice(0, order.indexOf(buttonId(button)));
        let at = null;
        for (const other of previous.slice().reverse()) { if (ids.includes(other)) { at = ids.indexOf(other) + 1; break; } }
        if (at === null) {
          at = menu.buttons.findIndex(b => L.isDict(b) && b.footer);
          if (at < 0) at = menu.buttons.length;
        }
        menu.buttons.splice(at, 0, button);
      }
    }
    return merge(defaults, content);
  }
  const IMPORTANT_MENUS = ['miscellaneous', 'settings'];
  // cmenus.tighten : une page placee a la main et pleine, ses rangees se resserrent pour les nouveaux boutons, mis
  // apres les autres. false : pas une grille de boutons de la meme taille, ou trop de rangees
  function tighten(shown, added) {
    const boxes = shown.map(b => ['x', 'y', 'width', 'height'].map(k => parseFloat((b.place || {})[k])));
    if (boxes.some(box => box.some(Number.isNaN))) return false;
    const [width, height] = [boxes[0][2], boxes[0][3]];
    if (boxes.some(box => Math.abs(box[2] - width) > 1e-3 || Math.abs(box[3] - height) > 1e-3)) return false;
    const round = (value, digits) => Number(value.toFixed(digits));
    const rows = new Map();
    shown.forEach((button, index) => {
      const top = round(boxes[index][1], 3);
      if (!rows.has(top)) rows.set(top, []);
      rows.get(top).push([boxes[index][0], button]);
    });
    const tops = [...rows.keys()].sort((a, b) => a - b);
    const byX = (a, b) => a[0] - b[0];
    let longest = [];
    for (const row of rows.values()) if (row.length > longest.length) longest = row;
    const columns = longest.map(item => item[0]).sort((a, b) => a - b);
    if (tops.length < 2 || columns.length < 2) return false;
    const buttons = tops.flatMap(top => rows.get(top).slice().sort(byX).map(item => item[1])).concat(added);
    const count = Math.ceil(buttons.length / columns.length);
    // La meme part d'une rangee pour le bouton et pour l'espace dessous
    const part = height / (tops[1] - tops[0]);
    const pitch = (tops[tops.length - 1] + height - tops[0]) / (count - 1 + part);
    if (part > 1 || pitch * part < 0.06) return false;
    buttons.forEach((button, index) => {
      const row = Math.floor(index / columns.length), column = index % columns.length;
      const missing = (row + 1) * columns.length - buttons.length;
      const x = columns[column] + Math.max(0, missing) * (columns[1] - columns[0]) / 2;
      button.place = Object.assign({}, button.place, { x: round(x, 5), y: round(tops[0] + row * pitch, 5), width: width, height: round(pitch * part, 5) });
      // Son image, faite pour la hauteur qu'il avait : aussi large qu'avant
      for (const look of [button, button.selected, button.pressed, button.disabled]) {
        const block = L.isDict(look) ? look.background : null;
        if (L.isDict(block) && block.fit === 'contain') block.fit = 'stretch';
      }
    });
    return true;
  }
  // cmenus.take_look : un nouveau bouton dessine comme un autre de la liste (look_of : son id) : son image, ses
  // couleurs, son texte. Pas quand le nom est dessine dans l'image (texte non montre)
  const LOOK_KEYS = ['background', 'border', 'shape', 'selected', 'pressed', 'disabled'];
  function takeLook(button, buttons) {
    const id = button.look_of;
    delete button.look_of;
    const model = id ? buttons.find(b => L.isDict(b) && buttonId(b) === id) : null;
    if (!model || (L.isDict(model.text) && model.text.show === false)) return;
    const copy = (value) => JSON.parse(JSON.stringify(value));
    for (const key of LOOK_KEYS) if (key in model && !(key in button)) button[key] = copy(model[key]);
    if (L.isDict(model.text) && !L.isDict(button.text)) button.text = Object.assign(copy(model.text), { text: button.text });
  }
  // cmenus.REPLACED : un bouton dont l'ecran fait maintenant partie d'un autre devient ce nouveau bouton, a sa
  // place et avec son apparence
  const REPLACED = { favorite_servers: ['online-settings', 'online_settings', 'favorites-servers', 'online-settings'] };
  function replaceButtons(menu) {
    if (!Array.isArray(menu.buttons)) return;
    for (const button of menu.buttons.filter(b => L.isDict(b) && REPLACED[b.action])) {
      const [id, action, oldText, text] = REPLACED[button.action];
      if (menu.buttons.some(b => L.isDict(b) && b.action === action)) {
        menu.buttons.splice(menu.buttons.indexOf(button), 1);
        continue;
      }
      Object.assign(button, { id: id, action: action });
      if (button.text == null || button.text === oldText) button.text = text;
      else if (L.isDict(button.text) && (button.text.text == null || button.text.text === oldText)) button.text.text = text;
    }
  }
  // cmenus.migrate_miscellaneous_page : « Banque de prenoms » est dans Mes joueurs ; son bouton est retire de
  // Parametres, ceux d'apres prennent chacun la place de celui d'avant, « Joueurs favoris » devient « Mes joueurs »
  function takeBankOff(content) {
    const menu = L.isDict(content) && L.isDict(content.menus) ? content.menus.miscellaneous : null;
    if (!L.isDict(menu) || !Array.isArray(menu.buttons)) return false;
    const buttons = menu.buttons, bank = buttons.find(b => L.isDict(b) && b.action === 'players_bank');
    if (!bank) return false;
    const placed = buttons.filter(b => L.isDict(b) && !b.footer);
    if (placed.includes(bank) && placed.every(b => L.isDict(b.place))) {
      const row = b => Number((parseFloat(b.place.y) || 0).toFixed(2)), left = b => parseFloat(b.place.x) || 0;
      placed.sort((a, b) => row(a) - row(b) || left(a) - left(b));
      const slots = placed.map(b => Object.assign({}, b.place)), start = placed.indexOf(bank);
      placed.filter(b => b !== bank).forEach((b, n) => { if (n >= start) b.place = slots[n]; });
    }
    buttons.splice(buttons.indexOf(bank), 1);
    for (const b of buttons) if (L.isDict(b) && b.action === 'favorite_players' && (b.text == null || b.text === 'favorites-players')) b.text = 'my-players';
    return true;
  }
  // Parametrage (cmenus.SETTINGS_TABS, settings_tab) : ses onglets et leurs boutons, un onglet a la fois
  const SETTINGS_TABS = [
    ['tab-devices', ['setup-buttons', 'usb-pads', 'coins']],
    ['tab-target', ['setup-card']],
    ['tab-leds', ['setup-target-leds', 'setup-pinleds', 'setup-leds', 'button-leds', 'setup-couleurs-segments']],
    ['tab-camera', ['setup-cam']],
    ['tab-tests', ['test-buttons', 'test-target', 'test-toys']],
  ];
  const SETTINGS_ALWAYS = ['reset'];
  const TAB_MARGIN = 1 / 32, TAB_GAP = 0.01, TAB_TOP = 0.128, TAB_HEIGHT = 1 / 16;
  const TAB_SHOWN = { background: { color: 'menu-selected' }, border: { width: 3, color: 'menu-border' } };
  // L'onglet d'un bouton ; null : sur tous (Reinitialiser, ceux du bas)
  function tabOf(button) {
    if (button.footer || SETTINGS_ALWAYS.includes(button.id)) return null;
    return Math.max(0, SETTINGS_TABS.findIndex(([, names]) => names.includes(button.id)));
  }
  function settingsTab(buttons, tab, resolution) {
    const reference = Array.isArray(resolution) && resolution.length === 2 ? resolution : null;
    const part = (value, axis, def) => {
      if (typeof value === 'string' && value.trim().endsWith('%')) { const v = parseFloat(value); return Number.isFinite(v) ? v / 100 : def; }
      const v = value === null || value === undefined || value === '' ? NaN : Number(value);
      if (!Number.isFinite(v)) return def;
      return reference ? v / Number(reference[axis]) : v;
    };
    const place = (x, y, width, height) => ({ x: (x * 100).toFixed(3) + '%', y: (y * 100).toFixed(3) + '%', width: (width * 100).toFixed(3) + '%', height: (height * 100).toFixed(3) + '%' });
    const tidyLines = (rects) => {
      if (rects.some(([x, y, w, h]) => x < -0.001 || x + w > 1.001 || y + h > 1.001)) return false;
      for (let n = 0; n < rects.length; n++) {
        const [x, y, w, h] = rects[n];
        for (const [x2, y2, w2, h2] of rects.slice(n + 1)) if (x < x2 + w2 && x2 < x + w && y < y2 + h2 && y2 < y + h) return false;
      }
      const lines = [];
      for (const rect of rects.slice().sort((a, b) => a[1] - b[1])) {
        if (lines.length && Math.abs(lines[lines.length - 1][0][1] - rect[1]) <= 0.02) lines[lines.length - 1].push(rect); else lines.push([rect]);
      }
      return lines.every(line => line.length > 1 || Math.abs(line[0][0] + line[0][2] / 2 - 0.5) <= 0.03);
    };
    const always = buttons.filter(b => tabOf(b) === null), names = SETTINGS_TABS[tab][1];
    const rank = (b) => (names.includes(b.id) ? names.indexOf(b.id) : 99);
    const tiles = buttons.filter(b => tabOf(b) === tab).sort((a, b) => rank(a) - rank(b));
    const ownPlace = (b) => !L.isDict(b.tab_place) && L.isDict(b.place) && 'x' in b.place && 'y' in b.place;
    const ownPlaces = tiles.filter(ownPlace).map(b => b.place);
    const pageTop = Math.min(1, ...ownPlaces.map(o => part(o.y, 1, 1)));
    const belowTabs = 0.245, bottomFree = 0.87, gap = 0.01;
    const tops = buttons.filter(b => tabOf(b) !== null && ownPlace(b)).map(b => part(b.place.y, 1, 1));
    const themeTop = tops.length ? Math.min(...tops) : 1;
    const squeeze = Math.max(0.3, Math.min(1, ...ownPlaces.filter(o => part(o.y, 1, 0) > pageTop)
      .map(o => (bottomFree - belowTabs - part(o.height, 1, 0.156)) / (part(o.y, 1, 0) - pageTop))));
    const headWidth = (1 - 2 * TAB_MARGIN - TAB_GAP * (SETTINGS_TABS.length - 1)) / SETTINGS_TABS.length;
    const shown = SETTINGS_TABS.map(([label], number) => Object.assign({ id: label, action: 'tab', text: label, tab: number, shape: 'pill',
      place: place(TAB_MARGIN + number * (headWidth + TAB_GAP), TAB_TOP, headWidth, TAB_HEIGHT) }, number === tab ? TAB_SHOWN : { follow: true }));
    const fixed = new Map(), theme = new Map();
    let lowest = 0;
    for (const button of tiles) {
      const own = L.isDict(button.place) ? button.place : {};
      const wide = part(own.width, 0, 0.299), high = part(own.height, 1, 0.156);
      if (L.isDict(button.tab_place)) {
        fixed.set(button, button.tab_place);
        lowest = Math.max(lowest, part(button.tab_place.y, 1, 0) + part(button.tab_place.height, 1, high));
      } else if (ownPlace(button)) {
        let y = part(own.y, 1, 0);
        if (themeTop < belowTabs) y = belowTabs + (y - pageTop) * squeeze;
        theme.set(button, [part(own.x, 0, 0), y, wide, high]);
      }
    }
    if (tidyLines([...theme.values()])) {
      for (const [button, [x, y, wide, high]] of theme) {
        fixed.set(button, Object.assign({}, button.place, place(x, y, wide, high)));
        lowest = Math.max(lowest, y + high);
      }
    }
    const free = tiles.filter(b => !fixed.has(b)), perLine = free.length === 2 || free.length === 4 ? 2 : 3;
    const firstLine = themeTop < 1 ? (themeTop < belowTabs ? belowTabs : themeTop) : 0.29;
    let top = fixed.size ? Math.max(firstLine, lowest + 2 * gap) : firstLine;
    for (let first = 0; first < free.length; first += perLine) {
      const line = free.slice(first, first + perLine);
      const sizes = line.map(b => (L.isDict(b.place) ? b.place : {})).map(s => [part(s.width, 0, 0.299), part(s.height, 1, 0.156)]);
      let x = 0.5 - (sizes.reduce((sum, s) => sum + s[0], 0) + gap * (line.length - 1)) / 2;
      line.forEach((button, n) => { fixed.set(button, place(x, top, ...sizes[n])); x += sizes[n][0] + gap; });
      top += Math.max(...sizes.map(s => s[1])) + 2 * gap;
    }
    return shown.concat(tiles.map(b => Object.assign({}, b, { place: fixed.get(b) })),
      always.map(b => (b.footer || b.place ? b : Object.assign({}, b, { place: place(0.759, 0.892, 0.2, 0.071) }))));
  }
  // cmenus.REPLACES : un bouton du jeu que d'autres remplacent dans un fichier
  const REPLACES = { network: ['netjoin', 'netcreate'] };
  // cmenus.free_place : une place libre (parts de l'ecran) pour un nouveau bouton parmi des
  // boutons places a la main, de la taille de celui d'avant (sinon du dernier), a cote de lui
  // (droite, dessous, gauche, dessus), sinon a cote d'un autre ; dans l'ecran, entre le titre et
  // les boutons du bas, sur aucun. null : pas de place
  function freePlace(shown, gap, beside) {
    const box = (button) => {
      const place = L.isDict(button) ? button.place : null;
      if (!L.isDict(place)) return null;
      const values = ['x', 'y', 'width', 'height'].map(k => parseFloat(place[k]));
      return values.some(v => !isFinite(v)) ? null : values;
    };
    const boxes = shown.map(box);
    if (!boxes.length || boxes.some(b => b === null)) return null;
    const model = beside ? box(beside) : boxes[boxes.length - 1];
    const [width, height] = [model[2], model[3]];
    const g = L.isDict(gap) ? gap : {};
    const gapX = isFinite(parseFloat(g.x)) ? parseFloat(g.x) : 0.005, gapY = isFinite(parseFloat(g.y)) ? parseFloat(g.y) : 0.005;
    const top = 0.12, bottom = 0.88, side = 0.01;
    const apart = (x, y, other) => x + width <= other[0] + 1e-4 || other[0] + other[2] <= x + 1e-4 ||
      y + height <= other[1] + 1e-4 || other[1] + other[3] <= y + 1e-4;
    const free = (x, y) => !(x < side || y < top || x + width > 1 - side || y + height > bottom) && boxes.every(o => apart(x, y, o));
    const r4 = (v) => Math.round(v * 10000) / 10000;
    const anchors = (beside ? [model] : []).concat(boxes.slice().sort((a, b) => a[1] - b[1] || a[0] - b[0]));
    for (const a of anchors) {
      for (const [x, y] of [[a[0] + a[2] + gapX, a[1]], [a[0], a[1] + a[3] + gapY], [a[0] - width - gapX, a[1]], [a[0], a[1] - height - gapY]]) {
        if (free(x, y)) return { x: r4(x), y: r4(y), width: r4(width), height: r4(height) };
      }
    }
    // Une grille dont la derniere rangee n'est pas pleine (un bouton seul, centre) : ses boutons
    // sur les colonnes des rangees du dessus, le nouveau dans la colonne restante
    const same = shown.filter((b, i) => Math.abs(boxes[i][2] - width) < 1e-3 && Math.abs(boxes[i][3] - height) < 1e-3);
    if (same.length) {
      const lastY = Math.max(...same.map(b => box(b)[1]));
      const row = same.filter(b => Math.abs(box(b)[1] - lastY) < 1e-3).sort((a, b) => box(a)[0] - box(b)[0]);
      const columns = [...new Set(same.filter(b => !row.includes(b)).map(b => r4(box(b)[0])))].sort((a, b) => a - b);
      if (columns.length >= 2 && row.length < columns.length) {
        const others = shown.filter(b => !row.includes(b)).map(box);
        const places = columns.map(x => [x, lastY]);
        if (places.every(([x, y]) => others.every(o => apart(x, y, o)))) {
          row.forEach((b, i) => { b.place = Object.assign({}, b.place, { x: places[i][0], y: places[i][1] }); });
          const [x, y] = places[row.length];
          return { x: x, y: r4(y), width: r4(width), height: r4(height) };
        }
      }
    }
    return null;
  }
  const INFO_NAMES = ['version', 'rpi_version', 'ips'];
  function asList(value) { return value === null || value === undefined ? [] : (Array.isArray(value) ? value : [value]); }

  function Renderer(data, merged, setup) {
    // data : MENUS_DATA ; merged : menus fusionnes ; setup : theme, langue, resolution, options
    this.data = data; this.menus = merged; Object.assign(this, setup);
  }
  Renderer.prototype.menu = function (name) {
    return merge(this.menus.defaults || {}, ((this.menus.menus || {})[name]) || {});
  };
  // Screen.menu_text_look
  Renderer.prototype.textLook = function (name, key) {
    let def = (this.menus.defaults || {})[key];
    let own = (((this.menus.menus || {})[name]) || {})[key];
    const isLang = v => L.isDict(v) && Object.keys(v).length && Object.keys(v).every(k => LANGUAGES.includes(k));
    if (isLang(def)) def = { text: def };
    if (isLang(own)) own = { text: own };
    let look = {};
    for (const value of [def, own]) {
      if (L.isDict(value)) { const v = Object.assign({}, value); delete v.text; look = L.merge(look, v); }
    }
    let text;
    if (L.isDict(own)) text = own.text;
    else if (own !== undefined && own !== null) text = own;
    else text = L.isDict(def) ? def.text : def;
    if (L.isDict(text)) text = text[this.language] || text.en || Object.values(text)[0] || '';
    return [text ? String(text) : null, look];
  };
  Renderer.prototype.buttonText = function (button) {
    let text = button.text !== undefined ? button.text : buttonId(button);
    // Aspect du texte (taille, police...) : son texte dans 'text' (comme les titres), sinon le nom du bouton
    if (L.isDict(text) && !Object.keys(text).every(k => LANGUAGES.includes(k))) text = text.text !== undefined ? text.text : buttonId(button);
    if (L.isDict(text)) text = text[this.language] || text.en || Object.values(text)[0] || '';
    return String(text);
  };
  // Screen.look_text : l'aspect d'un bouton du bas, avec le nom du jeu quand il n'en donne pas (il peut ne donner
  // que la taille ou la couleur du texte)
  Renderer.prototype.named = function (look, place, text) {
    const button = Object.assign({}, look, { id: place }), given = button.text;
    if (given === undefined || given === null) button.text = text;
    else if (L.isDict(given) && !Object.keys(given).every(k => LANGUAGES.includes(k)) && (given.text === undefined || given.text === null)) button.text = Object.assign({}, given, { text: text });
    return button;
  };
  Renderer.prototype.buttonLabel = function (button, menu) {
    const settings = (menu || {}).shortcuts || {};
    if (settings.show === false) return null;
    const keys = asList(button.shortcut);
    if (!keys.length || String(keys[0]).toLowerCase() === 'none') return null;
    let key = String(keys[0]);
    key = key === 'escape' ? 'ESC' : key;
    return String(settings.format || '{key}').replace('{key}', key);
  };
  // draw : pour dessiner, avec ce qui est choisi pour le theme d'abord (chosen) ; sans : les valeurs des fichiers (champs)
  Renderer.prototype.buttonStyle = function (menu, button, draw) {
    const styles = this.menus.styles || {};
    let style = Object.assign({}, styles[String(button.style || menu.style || 'classic')] || {});
    if (draw) style = this.chosen(style);
    const inline = {};
    for (const key of STYLE_KEYS) if (key in button) inline[key] = button[key];
    if ('color' in button) inline.background = L.merge(inline.background || {}, { color: button.color });
    const without = (block, key) => { const copy = Object.assign({}, block); delete copy[key]; return copy; };
    if (L.isDict(button.text) && !Object.keys(button.text).every(k => LANGUAGES.includes(k))) {
      inline.text = without(button.text, 'text');
      if (draw && this.fontChosen()) delete inline.text.font;
    }
    if (L.isDict(button.icon)) inline.icon = without(button.icon, 'image');
    const result = L.merge(style, inline);
    return draw ? this.chosenShape(result) : result;
  };
  // Screen.made_of_image : un bouton fait d'une image (dans un etat, ou transparent)
  Renderer.prototype.madeOfImage = function (style) {
    for (const block of [style.background, (style.selected || {}).background, (style.pressed || {}).background]) {
      if (!L.isDict(block)) continue;
      if (block.image || ('color' in block && !this.visibleColor(block.color) && this.ctx.color && this.ctx.color(block.color, null))) return true;
    }
    return String(style.shape || '') === 'none';
  };
  // Screen.chosen_shape : l'arrondi (border-radius : 0 carre, 'max' bouts ronds, sinon pixels) et la
  // bordure du bouton choisi (border-size) de l'onglet Couleurs du theme ; un bouton fait d'une image reste
  Renderer.prototype.chosenShape = function (style) {
    const perso = this.chosenPerso();
    if (!['border-radius', 'border-size', 'padding'].some(tag => tag in perso)) return style;
    if (this.madeOfImage(style)) return style;
    style = JSON.parse(JSON.stringify(style));
    const rounding = perso['border-radius'];
    if (rounding === 'max') style.shape = 'pill';
    else if (typeof rounding === 'number') { style.shape = rounding > 0 ? 'rounded' : 'rectangle'; style.radius_px = Math.trunc(rounding); }
    // La bordure du bouton choisi et sa marge (padding : entre la bordure et le fond, border: gap)
    const border = {};
    if (typeof perso['border-size'] === 'number') border.width = Math.trunc(perso['border-size']);
    if (typeof perso.padding === 'number') border.gap = Math.trunc(perso.padding);
    if (Object.keys(border).length) {
      style.selected = Object.assign({}, style.selected || {});
      style.selected.border = Object.assign({}, style.selected.border || {}, border);
    }
    return style;
  };
  // Screen.chosen_over : ce qui est choisi dans l'onglet Couleurs du theme (Colorset_perso.cfg, comme
  // Personnaliser le theme sur la borne) passe avant ce que fixent les styles : la police (retiree :
  // celle du jeu), les couleurs, l'alignement (align: theme). Une couleur sous une image, ou
  // transparente, reste : l'image est le bouton. Seulement pour dessiner (pas pour les champs)
  const CHOSEN_COLORS = [[['text', 'color'], 'menu-text-black'], [['selected', 'text', 'color'], 'menu-text-white'],
    [['background', 'color'], 'menu-buttons'], [['selected', 'background', 'color'], 'menu-selected'],
    [['border', 'color'], 'menu-border'], [['selected', 'border', 'color'], 'menu-border']];
  const CHOSEN_TEXTS = ['menu-text-black', 'menu-text-white'];
  Renderer.prototype.chosenPerso = function () { return L.isDict(this.perso) ? this.perso : {}; };
  Renderer.prototype.fontChosen = function () { return 'font' in this.chosenPerso(); };
  Renderer.prototype.visibleColor = function (value) {
    const found = this.ctx.color ? this.ctx.color(value, null) : null;
    return !!found && !(found.length === 4 && found[3] === 0);
  };
  Renderer.prototype.chosen = function (style) {
    const perso = this.chosenPerso();
    const font = this.fontChosen();
    if (!L.isDict(style) || (!font && !Object.keys(perso).length)) return Object.assign({}, style || {});
    style = JSON.parse(JSON.stringify(style));
    const blockOf = (path, create) => {
      let block = style;
      for (const key of path) {
        if (!L.isDict(block[key])) { if (!create) return null; block[key] = {}; }
        block = block[key];
      }
      return block;
    };
    for (const [path, tag] of CHOSEN_COLORS) {
      if (!(tag in perso)) continue;
      const text = CHOSEN_TEXTS.includes(tag);
      const block = blockOf(path.slice(0, -1), text);
      if (!block || (!('color' in block) && !text)) continue;
      if (block.image || ('color' in block && !this.visibleColor(block.color))) continue;
      block.color = tag;
    }
    if (['main-sub-menu-text-align', 'main-sub-menu-text-valign'].some(tag => tag in perso)) blockOf(['text'], true).align = 'theme';
    if (font) for (const path of [['text'], ['selected', 'text'], ['disabled', 'text'], ['pressed', 'text']]) {
      const block = blockOf(path, false);
      if (block) delete block.font;
    }
    return style;
  };
  Renderer.prototype.chosenLook = function (look) {
    // Un titre : sa police, sa couleur (menu-text)
    look = Object.assign({}, look);
    if (this.fontChosen()) delete look.font;
    if ('menu-text' in this.chosenPerso() && 'color' in look && this.visibleColor(look.color)) look.color = 'menu-text';
    return look;
  };
  // Screen.menu_info : les informations du bandeau du haut, [[nom, place ou null]] (info : des
  // noms, ou {name, place} une fois deplacees dans l'editeur)
  Renderer.prototype.infoItems = function (menu) {
    const found = [];
    for (const value of asList(menu.info)) {
      const name = L.isDict(value) ? String(value.name) : String(value);
      const place = L.isDict(value) && L.isDict(value.place) ? value.place : null;
      if (INFO_NAMES.includes(name) && !found.some(f => f[0] === name)) found.push([name, place]);
    }
    return found;
  };
  Renderer.prototype.chosenVersion = function (show) {
    // La version (Screen.draw_version) : la police choisie passe avant la sienne
    if (!L.isDict(show) || !this.fontChosen()) return show;
    show = Object.assign({}, show);
    delete show.font;
    return show;
  };
  Renderer.prototype.chosenShortcuts = function (shortcuts) {
    shortcuts = Object.assign({}, shortcuts);
    if (this.fontChosen()) delete shortcuts.font;
    if ('menu-shortcut' in this.chosenPerso() && shortcuts.background && this.visibleColor(shortcuts.background)) shortcuts.background = 'menu-shortcut';
    return shortcuts;
  };
  // Screen.button_icon : l'image de l'icone (chemin, ou icon: {image: ...}), sinon le logo du jeu
  function buttonIcon(button) {
    const icon = L.isDict(button.icon) ? button.icon.image : button.icon;
    return typeof icon === 'string' ? icon : (button.game_logo || null);
  }
  // Screen.menu_styled
  Renderer.prototype.styled = function (name, menu, items) {
    if (String(menu.style || 'classic') !== 'classic' || menu.area || menu.layout === 'grid' || menu.zones ||
        (menu.show_version && typeof menu.show_version === 'object')) return true;
    // Un fond a lui (celui de tous les ecrans, dans defaults, est aussi dessine par les menus
    // classiques sans changer leur allure : Screen.menu_styled)
    const own = (((this.menus.menus || {})[name]) || {}).background;
    if (own !== undefined && own !== null) return true;
    if (Object.keys(this.textLook(name, 'title')[1]).length || Object.keys(this.textLook(name, 'subtitle')[1]).length) return true;
    if (['color', 'position', 'size', 'font', 'background'].some(k => k in (menu.shortcuts || {}))) return true;
    for (const button of items) {
      if (FOOTERS[button.footer]) continue;
      if (button.place || String(button.style || 'classic') !== 'classic' || STYLE_KEYS.concat(['color']).some(k => k in button) ||
          L.isDict(button.icon) || (L.isDict(button.text) && !Object.keys(button.text).every(k => LANGUAGES.includes(k))) || button.icon) {
        return true;
      }
    }
    return false;
  };
  // Boutons affiches : visibles, conditions remplies, favoris (texte du jeu, grise si vide)
  Renderer.prototype.items = function (name) {
    const result = [];
    for (const button of [].concat(Array.isArray(this.menu(name).buttons) ? this.menu(name).buttons : [])) {
      if (!L.isDict(button) || button.visible === false) continue;
      if (button.requires === 'favorite_games' && !this.favoriteGames) continue;
      const action = String(button.action || '');
      if (action.startsWith('favorite:')) {
        const b = Object.assign({}, button);
        const fav = (this.favorites || {})[action.slice(9)];
        if (!fav) {
          b.unavailable = true;
          if (b.text === undefined) b.text = `${this.ctx.translate('favorite')} ${action.slice(12)} : ${this.ctx.translate('favorite-empty')}`;
        } else {
          if (b.text === undefined) b.text = fav.replace(/_/g, ' ');
          if (b.logo === undefined) b.logo = fav;
          b.game_logo = `images/logos_menu/${fav}.png`;
        }
        result.push(b);
      } else {
        result.push(button);
      }
    }
    if (name === 'settings') return settingsTab(result, this.settingsTab || 0, this.menus.resolution);
    return result;
  };
  Renderer.prototype.logoPath = function (logo) {
    // logos_menu/<logo> : une image, ou un dossier de variantes (la premiere)
    const name = String(logo || '');
    const candidates = [`images/logos_menu/${name}.png`, `images/logos_menu/${name}.jpg`];
    for (const c of candidates) if (this.imageUrl(c)) return c;
    const folder = `images/logos_menu/${name}/`;
    for (const owner of [this.theme, 'official']) {
      const keys = Object.keys((this.data.images || {})[owner] || {}).filter(k => k.startsWith(folder)).sort();
      if (keys.length) return keys[0];
    }
    return null;
  };

  // ------------------------------------------------------------------ dessin d'un menu du fichier
  Renderer.prototype.draw = function (name, selected) {
    const ctx = this.ctx;
    const menu = this.menu(name);
    const items = this.items(name);
    const listed = items.filter(b => !FOOTERS[b.footer]);
    const footers = items.filter(b => FOOTERS[b.footer]);
    const shown = listed.concat(footers);
    // 0 : aucun bouton dans l'etat choisi (le configurateur montre l'aspect normal)
    if (!(selected >= 0 && selected <= shown.length)) selected = 1;
    const title = this.textLook(name, 'title')[0];
    const subtitle = this.textLook(name, 'subtitle')[0];
    const info = this.infoItems(menu);
    const zones = {};
    const units0 = new L.Units([ctx.width, ctx.height], this.menus.resolution);
    let version = null;
    if (!this.styled(name, menu, items)) {
      // Le fond de tous les ecrans s'il y en a un (Screen.paint_background), sinon celui du theme
      if (menu.background !== undefined && menu.background !== null) ctx.background(menu.background);
      else ctx.background();
      if (menu.show_version) version = ctx.version(this.chosenVersion(menu.show_version), units0);
      if (title) ctx.classicHeader(title, subtitle);
      const infos = ctx.info(info, units0);
      const layout = String(menu.layout || 'list');
      let space = 0;
      listed.forEach((button, i) => {
        const index = i + 1;
        space += parseFloat(button.space_before || 0) || 0;
        if (layout === 'tiles') {
          zones[index] = ctx.logoItem(index, listed.length, selected, this.imageUrl(this.logoPath(button.logo)), listed.length, 'Center',
                                      { menu: true });
        } else {
          zones[index] = ctx.menuItem(index, listed.length, selected, this.buttonLabel(button, menu), this.buttonText(button),
                                      { space: space, valid: !button.unavailable, tabs: !!subtitle && listed.length > 8 });
        }
      });
      footers.forEach((button, i) => {
        zones[listed.length + i + 1] = this.footer(menu, button, listed.length + i + 1 === selected, units0);
      });
      return { zones: zones, count: shown.length, styled: false, version: version, infos: infos };
    }
    // Menu dessine par les styles (run_styled_menu)
    const units = new L.Units([ctx.width, ctx.height], this.menus.resolution);
    // Raccourcis montres comme sur les boutons classiques du theme, sauf si le menu le dit
    const pict = ctx.colors['main-sub-menu-shortcuts'];
    const shortcuts = this.chosenShortcuts(L.merge({ show: pict !== null && pict !== undefined, format: '{key}',
                                                     position: menu.layout === 'tiles' ? 'top_left' : 'left' }, menu.shortcuts || {}));
    // Le fond, puis la version (aussi sur un fond de menu)
    if (menu.background !== undefined && menu.background !== null) ctx.background(menu.background);
    else ctx.background();
    if (menu.show_version) version = ctx.version(this.chosenVersion(menu.show_version), units);
    this.styledTitle(name, title, subtitle, units);
    const infos = ctx.info(info, units);
    const result = L.layout(menu, listed, [ctx.width, ctx.height], this.menus.resolution, Math.max(1, Math.min(selected, listed.length || 1)));
    const order = Object.keys(result.rects).map(Number).sort((a, b) => (a === selected) - (b === selected));
    for (const index of order) {
      const button = listed[index - 1];
      if (button.action === 'tab') {
        // L'en-tete d'un onglet (Screen.run_styled_menu) : un trait sous celui montre
        const rect = result.rects[index];
        zones[index] = ctx.footerButton(index === selected, this.buttonText(button), null, rect);
        if (!button.follow) {
          ctx.ctx.fillStyle = MenusDraw.rgba(ctx.color('menu-selected'));
          ctx.ctx.fillRect(rect[0], rect[1] + rect[3] + 2, rect[2], Math.max(3, Math.floor(Math.min(ctx.width, ctx.height) / 150)));
        }
        continue;
      }
      const state = index === selected ? 'selected' : (button.unavailable ? 'disabled' : 'normal');
      const style = this.buttonStyle(menu, button, true);
      // Sans icone, son logo (comme les tuiles classiques) ; avec un logo et sans texte, le logo seul
      const text = button.text === null || (button.logo && (button.text === undefined || menu.layout === 'tiles')) ? '' : ctx.translate(this.buttonText(button));
      const icon = buttonIcon(button) || (button.logo ? this.logoPath(button.logo) : null);
      zones[index] = ctx.styledButton(result.rects[index], style, text, icon, state, units,
                                      shortcuts.show ? this.buttonLabel(button, menu) : null, shortcuts);
    }
    if (result.pages > 1) {
      const area = [Math.trunc(ctx.width * 0.9), Math.trunc(ctx.height * 0.9), Math.trunc(ctx.width * 0.08), ctx.res_y_16];
      ctx.blitText(`${result.page + 1} / ${result.pages}`, ...area, ctx.color('menu-text-white'));
      // Fleches des pages d'avant et d'apres (comme run_styled_menu)
      const side = Math.trunc(area[3] * 0.5), middle = area[1] + Math.trunc(area[3] / 2);
      const c = ctx.ctx;
      c.fillStyle = MenusDraw.rgba(ctx.color('menu-text-white'));
      for (const [shown, tip, base] of [[result.page > 0, area[0] - side, area[0]], [result.page < result.pages - 1, area[0] + area[2] + side, area[0] + area[2]]]) {
        if (!shown) continue;
        c.beginPath(); c.moveTo(tip, middle); c.lineTo(base, middle - Math.trunc(side / 2)); c.lineTo(base, middle + Math.trunc(side / 2)); c.closePath(); c.fill();
      }
    }
    footers.forEach((button, i) => {
      zones[listed.length + i + 1] = this.footer(menu, button, listed.length + i + 1 === selected, units);
    });
    return { zones: zones, count: shown.length, styled: true, pages: result.pages, page: result.page, version: version, infos: infos };
  };
  // Screen.draw_menu_footer : un bouton du bas a sa place (la sienne une fois deplace dans
  // l'editeur du jeu, sinon celle de toujours) ; avec un aspect a lui (forme, ombre, couleurs,
  // images, icone), dessine comme les autres boutons, sinon comme toujours
  // (son texte au milieu comme sans aspect : l'alignement du theme est pour les lignes de ses menus)
  Renderer.prototype.footerStyle = function (menu, button) {
    const style = this.buttonStyle(menu, button, true);
    return L.isDict(style.text) && style.text.align === 'theme' ? L.merge(style, { text: { align: 'center' } }) : style;
  };
  Renderer.prototype.footer = function (menu, button, selected, units) {
    const ctx = this.ctx;
    const special = FOOTERS[button.footer];
    const rect = L.isDict(button.place) ? L.placeRect(button.place, units) : ctx.footerRect(special);
    if (STYLE_KEYS.some(k => k in button) || button.icon || button.style) {
      return ctx.styledButton(rect, this.footerStyle(menu, button), ctx.translate(this.buttonText(button)), buttonIcon(button),
                              selected ? 'selected' : 'normal', units, null, {});
    }
    return ctx.footerButton(selected, this.buttonText(button), special, rect);
  };
  // Screen.styled_title
  Renderer.prototype.styledTitle = function (name, title, subtitle, units) {
    const ctx = this.ctx;
    const titleLook = this.chosenLook(this.textLook(name, 'title')[1]);
    const subLook = this.chosenLook(this.textLook(name, 'subtitle')[1]);
    if (!Object.keys(titleLook).length && !Object.keys(subLook).length) {
      if (title) ctx.classicHeader(title, subtitle);
      return;
    }
    const placeOf = (settings, def) => {
      const p = settings.place;
      if (!L.isDict(p)) return def;
      return [Math.trunc(units.length(p.x || 0, 'x')), Math.trunc(units.length(p.y || 0, 'y')),
              Math.trunc(units.length(p.width === undefined ? '100%' : p.width, 'x')), Math.trunc(units.length(p.height === undefined ? '7%' : p.height, 'y'))];
    };
    const band = (text, settings, rect) => {
      if (settings.background !== undefined && settings.background !== null) ctx.paintBackground(settings.background, rect, 0, 'rectangle');
      ctx.styledText(ctx.translate(String(text)), rect, settings, units);
    };
    const rect = placeOf(titleLook, [0, Math.trunc(ctx.height / 30), ctx.width, Math.trunc(ctx.height / 15)]);
    if (title && Object.keys(titleLook).length) band(title, L.merge({ size: '5%', color: 'menu-text' }, titleLook), rect);
    else if (title) ctx.classicHeader(title);
    if (subtitle) {
      const settings = L.merge({ size: '3.5%', color: 'menu-text', position: 'below_title' }, subLook);
      band(subtitle, settings, placeOf(settings, [rect[0], rect[1] + rect[3], rect[2], Math.trunc(ctx.height / 20)]));
    }
  };

  // ------------------------------------------------------------------ ecrans du jeu (7.6)
  // Couleurs du style appliquees au theme le temps de l'ecran (Screen.screen_skin)
  Renderer.prototype.skin = function (name) {
    const menu = this.menu(name);
    // Le style classique est l'aspect du theme lui-meme
    if (String(menu.style || 'classic') === 'classic') return { colors: {}, font: null };
    const style = this.chosen((this.menus.styles || {})[String(menu.style || 'classic')] || {});
    const ctx = this.ctx;
    const skin = {};
    const color = (block, key) => {
      const value = L.isDict(block) ? block.color : block;
      const found = ctx.color(value, null);
      if (found) skin[key] = found.slice(0, 3);
    };
    const selected = style.selected || {}, disabled = style.disabled || {};
    if ('color' in style) color(style.color, 'menu-buttons');
    color(style.background || {}, 'menu-buttons');
    color(selected.background || {}, 'menu-selected');
    color(disabled.background || {}, 'menu-warning');
    color(style.text || {}, 'menu-text-black');
    color(selected.text || {}, 'menu-text-white');
    const border = L.merge(style.border || {}, selected.border || {});
    color(border, 'menu-border');
    if ('width' in border) skin['border-size'] = parseInt(border.width || 0, 10);
    if (!('menu-shortcut' in this.chosenPerso())) color(menu.shortcuts || {}, 'menu-shortcut');
    if (style.shape === 'pill') skin['border-radius'] = skin['button-radius'] = 'max';
    else if (style.shape === 'rectangle') skin['border-radius'] = skin['button-radius'] = 0;
    else if (style.radius !== undefined) {
      const r = parseFloat(style.radius);
      skin['border-radius'] = skin['button-radius'] = r <= 1 ? Math.trunc(r * ctx.height / 15)
        : Math.trunc(new L.Units([ctx.width, ctx.height], this.menus.resolution).length(r, 'y'));
    }
    // Les formes choisies pour le theme passent avant celles du style (chosenShape)
    for (const tag of ['border-size', 'border-radius', 'button-radius']) if (tag in this.chosenPerso()) delete skin[tag];
    return { colors: skin, font: (style.text || {}).font || null };
  };
  Renderer.prototype.withSkin = function (name, draw) {
    const ctx = this.ctx;
    const saved = ctx.colors, savedFont = ctx.font;
    const skin = this.skin(name);
    ctx.colors = Object.assign({}, saved, skin.colors);
    if (skin.font) ctx.font = skin.font;
    try { return draw(); } finally { ctx.colors = saved; ctx.font = savedFont; }
  };
  Renderer.prototype.screenFrame = function (name, title, subtitle) {
    const ctx = this.ctx;
    const menu = this.menu(name);
    if (menu.background !== undefined && menu.background !== null) ctx.background(menu.background);
    else ctx.background();
    const [t, look] = this.textLook(name, 'title');
    const [s, subLook] = this.textLook(name, 'subtitle');
    title = t || title; subtitle = s || subtitle;
    if (Object.keys(look).length || Object.keys(subLook).length) {
      this.styledTitle(name, title, subtitle, new L.Units([ctx.width, ctx.height], this.menus.resolution));
    } else {
      ctx.classicHeader(title, subtitle);
    }
  };
  Renderer.prototype.drawGames = function (selected, nbPlayers) {
    const ctx = this.ctx;
    return this.withSkin('games', () => {
      this.screenFrame('games', 'game-list');
      const games = (this.data.games.classic || []).slice();
      const fav = (this.favoriteList || []).filter(g => games.includes(g));
      const ordered = fav.concat(games.filter(g => !fav.includes(g)));
      const own = ((this.menus.menus || {}).games) || {};
      let columns = ordered.length > 16 ? 5 : 4;
      if (own.columns) columns = Math.max(1, parseInt(own.columns, 10));
      if (!(selected >= 1 && selected <= ordered.length)) selected = 1;
      // Description du jeu choisi (a droite)
      const box = [Math.trunc(ctx.width * 7 / 16), Math.trunc(ctx.height * 2.5 / 16), Math.trunc(ctx.width * 8.7 / 16), Math.trunc(ctx.height * 11.5 / 16)];
      ctx.blitRect2(box, ctx.color('description-bg'), { corners: 'All', radius: 50 });
      ctx.blitText(ordered[selected - 1].replace(/_/g, ' '), box[0], box[1], box[2], Math.trunc(ctx.height / 14), ctx.color('description-game'));
      const zones = {};
      const menu = this.menu('games');
      if (String(menu.style || 'classic') === 'classic') {
        ordered.forEach((game, i) => {
          zones[i + 1] = ctx.logoItem(i + 1, ordered.length, selected, this.imageUrl(this.logoPath(game)), columns, 'Left', { radius: 25 });
        });
      } else {
        const tiles = this.gameTiles(ordered, columns, own);
        const order = ordered.map((g, i) => i + 1).sort((a, b) => (a === selected) - (b === selected));
        for (const index of order) {
          const state = index === selected ? 'selected' : 'normal';
          zones[index] = ctx.styledButton(tiles.rects[index], tiles.style, ordered[index - 1].replace(/_/g, ' '),
                                          this.logoPath(ordered[index - 1]), state, tiles.units);
        }
      }
      zones[ordered.length + 1] = ctx.footerButton(false, 'back', 'escape');
      return { zones: zones, count: ordered.length + 1 };
    });
  };
  // Screen.game_tiles
  Renderer.prototype.gameTiles = function (games, columns, own) {
    const ctx = this.ctx;
    const W = ctx.width, H = ctx.height;
    const units = new L.Units([W, H], this.menus.resolution);
    const area = L.merge({ x: '3.125%', y: '18.75%', width: '40%', height: '62.5%' }, own.area || {});
    const gap = L.merge(L.GAP_DEFAULT, own.gap || {});
    const rows = Math.ceil(games.length / columns);
    const areaW = units.length(area.width, 'x'), areaH = units.length(area.height, 'y');
    const gapX = units.length(gap.x, 'x'), gapY = units.length(gap.y, 'y');
    const columnW = (areaW - (columns - 1) * gapX) / columns;
    const tileH = Math.max(1, Math.min(columnW, (areaH - (rows - 1) * gapY) / rows));
    const square = tileH >= columnW * 0.8;
    const tileW = square ? tileH : columnW;
    const description = {
      layout: 'grid', columns: columns, align: own.align || 'center',
      area: { x: units.length(area.x, 'x') / W, y: units.length(area.y, 'y') / H, width: areaW / W, height: areaH / H },
      gap: { x: gapX / W, y: gapY / H }, button_size: { width: tileW / columnW, height: tileH / H }
    };
    const rects = L.layout(description, games.map(() => ({})), [W, H]).rects;
    const look = square ? { icon: { position: 'top', size: 0.72 }, text: { size: (tileH * 13 / H).toFixed(3) + '%' } }
      : { icon: { position: 'left', size: 0.86 }, text: { size: (tileH * 30 / H).toFixed(3) + '%' } };
    return { rects: rects, style: L.merge(look, this.buttonStyle(this.menu('games'), {}, true)), units: units };
  };
  Renderer.prototype.drawOptions = function (selected) {
    const ctx = this.ctx;
    return this.withSkin('options', () => {
      this.screenFrame('options', `${ctx.translate('game-options')} Cricket (1 - 8)`);
      const rows = [['default', 'colorset'], ['20', 'max_round'], ['Non', 'Crazy !'], ['Non', 'MPR']];
      const zones = {};
      rows.forEach((row, i) => {
        const r = ctx.menuItemRect(i + 1, rows.length, 0, false).rect;
        const rect = [Math.trunc(ctx.width / 16), r[1], Math.trunc(ctx.width * 7 / 16 - ctx.res_x_16 - r[3]), r[3]];
        const sel = i + 1 === selected;
        const bg = sel ? ctx.color('menu-selected') : D.menuColor(ctx.color('menu-buttons'));
        ctx.blitRect2(rect, bg, { corners: 'All' });
        const valueRect = [rect[0], rect[1], Math.trunc(rect[3] + rect[2] * 0.2), rect[3]];
        ctx.blitRect2(valueRect, sel ? ctx.color('menu-selected') : ctx.color('menu-shortcut'), { corners: 'All' });
        ctx.blitText(row[0], ...valueRect, sel ? ctx.color('menu-text-white') : ctx.color('menu-text-black'));
        ctx.blitText(row[1], valueRect[0] + valueRect[2], rect[1], rect[2] - valueRect[2], rect[3], ctx.color('menu-text-black'));
        zones[i + 1] = rect;
      });
      zones[rows.length + 1] = ctx.footerButton(rows.length + 1 === selected, 'back', 'escape');
      zones[rows.length + 2] = ctx.footerButton(rows.length + 2 === selected, 'save', 'refresh');
      zones[rows.length + 3] = ctx.footerButton(rows.length + 3 === selected, 'continue', 'return');
      return { zones: zones, count: rows.length + 3 };
    });
  };
  // ------------------------------------------------------------------ Choix des joueurs
  // include/cplayersscreen.py : les tuiles des joueurs (tile_look, tile_layout, draw_tile), Manches
  // et Mode (side_boxes), les boutons du bas, a leurs places (menus > players > places : parts de
  // l'ecran), sans les elements retires (hidden), avec les images choisies (images)
  const PLAYERS_PLACES = ['sets', 'mode', 'tiles', 'back', 'shake', 'final'];
  const PLAYERS_REMOVABLE = ['sets', 'mode', 'shake'];
  const PLAYERS_IMAGES = ['remove', 'add_player', 'add_robot'];
  const TILE_RATIO = 1.28, TILE_REFERENCE = 340;
  const TILE_COLOURS = { 'tile-bg': 'menu-buttons', 'tile-selected': 'menu-selected', 'tile-text': 'menu-text-black',
                         'tile-text-selected': 'menu-text-white', 'tile-border': null, 'tile-ring': null };
  const TILE_SHAPES = { 'tile-radius': null, 'tile-border-size': 12, 'tile-avatar': 74, 'tile-name': 'Bottom', 'tile-name-size': 20,
                        'tile-name-width': 100, 'tile-name-x': 0, 'tile-name-y': 0, 'tile-remove': 'TopRight', 'tile-remove-x': 0,
                        'tile-remove-y': 0, 'tile-remove-size': 20, 'tile-round-x': 0, 'tile-round-y': 0, 'tile-ring-size': 6 };
  const TILE_NAMES = ['Bottom', 'Top', 'Hidden'], TILE_CORNERS = ['TopRight', 'TopLeft', 'BottomRight', 'BottomLeft'];
  const PLAYER_IMAGES = { remove: 'images/icons/player_remove.png', robot: 'images/avatars/robots_espace/robot_steampunk.png',
                          avatars: ['images/avatars/humains/femme_01.png', 'images/avatars/animaux/aigle.png'] };
  const int = Math.trunc;
  function colourOf(value) { return Array.isArray(value) && value.length >= 3 ? value.map(Number).slice(0, 4) : null; }
  const transparent = (c) => !!c && c.length > 3 && c[3] === 0;
  function tileLook(values) {
    const look = {};
    for (const [tag, fallback] of Object.entries(TILE_COLOURS)) look[tag] = colourOf(values[tag]) || (fallback ? colourOf(values[fallback]) : null);
    for (const [tag, def] of Object.entries(TILE_SHAPES)) {
      const value = values[tag];
      if (tag === 'tile-name') look[tag] = TILE_NAMES.includes(value) ? value : def;
      else if (tag === 'tile-remove') look[tag] = TILE_CORNERS.includes(value) ? value : def;
      else if (tag === 'tile-radius' && value === 'round') look[tag] = 'round';
      else if (value === null || value === undefined) look[tag] = def;
      else { const n = parseInt(value, 10); look[tag] = Number.isNaN(n) ? def : n; }
    }
    return look;
  }
  const clampN = (v, low, high) => Math.max(low, Math.min(high, v));
  function tileLayout(rect, look, selected, detail) {
    const [x, y, w, h] = rect, cx = x + int(w / 2), cy = y + int(h / 2), right = x + w, bottom = y + h;
    let frame, radius;
    if (look['tile-radius'] === 'round') {
      const side = Math.min(w, h);
      const fx = cx + int(w * look['tile-round-x'] / 100), fy = cy + int(h * look['tile-round-y'] / 100);
      frame = [fx - int(side / 2), fy - int(side / 2), side, side];
      radius = int(side / 2);
    } else {
      frame = rect.slice();
      radius = look['tile-radius'] === null ? null : int(h * clampN(look['tile-radius'], 0, 50) / 100);
    }
    let border = Math.max(0, int(look['tile-border-size'] * w / TILE_REFERENCE));
    if (selected && border) border += Math.max(2, int(border / 4));
    const place = look['tile-name'];
    const share = clampN(look['tile-avatar'], 30, 95) / 100;
    let size = int(Math.min(w * share, h * (place !== 'Hidden' ? 0.6 : 0.8) * share / 0.74));
    const nameH = int(h * clampN(look['tile-name-size'], 5, 60) / 100 * (detail ? 0.75 : 1));
    const detailH = detail ? int(h * 0.1) : 0;
    const nameW = Math.max(1, int(w * clampN(look['tile-name-width'], 30, 300) / 100) - 2 * border);
    const innerX = cx - int(nameW / 2);
    const margin = int(h * 0.05) + border;
    let avatar, name = null, detailRect = null;
    if (place === 'Top') {
      name = [innerX, y + int(h * 0.06), nameW, nameH];
      detailRect = [innerX, name[1] + nameH, nameW, detailH];
      const top = (detail ? detailRect[1] + detailH : name[1] + nameH) + int(h * 0.03);
      size = Math.max(1, Math.min(size, bottom - margin - top));
      avatar = [cx - int(size / 2), top, size, size];
    } else if (place === 'Hidden') {
      size = Math.max(1, Math.min(size, h - 2 * margin));
      avatar = [cx - int(size / 2), cy - int(size / 2), size, size];
    } else {
      const top = y + int(h * 0.07);
      size = Math.max(1, Math.min(size, bottom - margin - nameH - detailH - int(h * 0.04) - top));
      avatar = [cx - int(size / 2), top, size, size];
      name = [innerX, top + size + int(h * 0.04), nameW, nameH];
      detailRect = [innerX, name[1] + nameH, nameW, detailH];
    }
    if (name) {
      const sx = int(w * look['tile-name-x'] / 100), sy = int(h * look['tile-name-y'] / 100);
      name = [name[0] + sx, name[1] + sy, name[2], name[3]];
      detailRect = [detailRect[0] + sx, detailRect[1] + sy, detailRect[2], detailRect[3]];
    }
    const side = Math.max(12, int(w * clampN(look['tile-remove-size'], 5, 60) / 100));
    const high = int(side * 116 / 145);
    const corner = look['tile-remove'];
    let rx = corner.endsWith('Right') ? right - side - int(side * 0.2) : x + int(side * 0.2);
    let ry = corner.startsWith('Top') ? y + int(side * 0.2) : bottom - high - int(side * 0.2);
    rx += int(w * look['tile-remove-x'] / 100); ry += int(h * look['tile-remove-y'] / 100);
    return { radius: radius, frame: frame, border: border, avatar: avatar, name: name, detail: detail ? detailRect : null, remove: [rx, ry, side, high] };
  }
  Renderer.prototype.playersPart = function () { return this.menu('players'); };
  Renderer.prototype.playersDefaultPlaces = function () {
    const ctx = this.ctx, side = ctx.res_x_16, ry = ctx.res_y_16;
    return { sets: [int(side / 2), 3 * ry, 2 * side, 2 * side], mode: [int(side / 2), 7 * ry, 2 * side, 2 * side],
             tiles: [3 * side, int(2.9 * ry), 12 * side, int(10.6 * ry)],
             back: ctx.footerRect('escape'), shake: ctx.footerRect('refresh'), final: ctx.footerRect('return') };
  };
  Renderer.prototype.playersPlaces = function (given) {
    const ctx = this.ctx, places = this.playersDefaultPlaces();
    const chosen = given || this.playersPart().places || {};
    for (const [name, place] of Object.entries(L.isDict(chosen) ? chosen : {})) {
      if (!(name in places) || !L.isDict(place)) continue;
      const v = ['x', 'y', 'width', 'height'].map(k => parseFloat(place[k]));
      if (v.some(Number.isNaN)) continue;
      places[name] = [int(v[0] * ctx.width), int(v[1] * ctx.height), Math.max(8, int(v[2] * ctx.width)), Math.max(8, int(v[3] * ctx.height))];
    }
    return places;
  };
  // PlayersScreen.footer_button : Retour, Melanger ou Continuer a sa place, avec son nom et son aspect
  // (menus > players > buttons > back / shake / final) dessine comme les boutons des menus
  // (Screen.draw_menu_footer), sinon comme toujours
  Renderer.prototype.playersButton = function (place, text, special, selected, rect) {
    const ctx = this.ctx;
    const given = this.playersPart().buttons;
    const look = L.isDict(given) && L.isDict(given[place]) ? given[place] : null;
    const style = look ? Object.keys(look).filter(k => k !== 'id' && k !== 'text') : [];
    if (!style.length && !(look && 'text' in look)) return ctx.footerButton(selected, text, special, rect);
    const button = this.named(look, place, text);
    if (STYLE_KEYS.some(k => k in button) || button.icon || button.style) {
      const units = new L.Units([ctx.width, ctx.height], this.menus.resolution);
      return ctx.styledButton(rect, this.footerStyle(this.playersPart(), button), ctx.translate(this.buttonText(button)), buttonIcon(button),
                              selected ? 'selected' : 'normal', units, null, {});
    }
    return ctx.footerButton(selected, this.buttonText(button), special, rect);
  };
  Renderer.prototype.playersHidden = function () {
    const given = this.playersPart().hidden;
    return Array.isArray(given) ? given.filter(n => PLAYERS_REMOVABLE.includes(n)) : [];
  };
  Renderer.prototype.playersImage = function (name) {
    const images = this.playersPart().images;
    const path = L.isDict(images) ? images[name] : null;
    return path ? this.imageUrl(String(path)) : null;
  };
  function tilesLayout(count, area) {
    const [ax, ay, aw, ah] = area;
    const gap = Math.max(6, int(aw * 0.012));
    let best = null;
    for (let columns = 2; columns < 9; columns++) {
      const rows = Math.ceil(count / columns);
      const width = Math.min((aw - (columns - 1) * gap) / columns, ((ah - (rows - 1) * gap) / rows) / TILE_RATIO);
      if (best === null || width > best[0]) best = [width, columns, rows];
    }
    const width = int(best[0]), columns = best[1], rows = best[2], height = int(width * TILE_RATIO);
    const left = ax + Math.floor((aw - (columns * width + (columns - 1) * gap)) / 2);
    const top = ay + Math.floor((ah - (rows * height + (rows - 1) * gap)) / 2);
    const rects = [];
    for (let i = 0; i < count; i++) {
      const row = Math.floor(i / columns), column = i % columns;
      const shift = Math.floor((columns - Math.min(columns, count - row * columns)) * (width + gap) / 2);
      rects.push([left + shift + column * (width + gap), top + row * (height + gap), width, height]);
    }
    return rects;
  }
  Renderer.prototype.drawTile = function (rect, selected, label, avatarUrl, colour, position, detail, adding) {
    const ctx = this.ctx, look = tileLook(ctx.colors), layout = tileLayout(rect, look, selected, !!detail);
    const br = ctx.colors['border-radius'];
    const themeRadius = (v) => (br === 'max' ? int(v) : Math.min(int(v), int(Number(br) || 0)));
    const radius = layout.radius !== null ? layout.radius : themeRadius(rect[3] * 0.12);
    const frame = layout.frame;
    const background = look[selected ? 'tile-selected' : 'tile-bg'];
    if (background && !transparent(background)) ctx.blitRect2(frame, background.slice(0, 3), { corners: 'All', radius: radius });
    const theme = (colourOf(ctx.colors['menu-border']) || [255, 255, 255]).slice(0, 3);
    let border = look['tile-border'] || (colour && !adding ? colour.slice(0, 3) : theme);
    if (layout.border && !transparent(border)) ctx.roundRect(frame, [radius, radius, radius, radius], null, `rgb(${border.slice(0, 3).join(',')})`, layout.border);
    const textColor = (selected ? look['tile-text-selected'] : look['tile-text']) || colourOf(ctx.colors['menu-text-black']) || [0, 0, 0];
    const place = layout.avatar, size = place[2], center = [place[0] + int(size / 2), place[1] + int(size / 2)];
    if (!adding) {
      const ring = look['tile-ring'] || colour || theme;
      const thickness = clampN(look['tile-ring-size'], 0, 30);
      if (thickness && !transparent(ring)) ctx.circle(center, int(size * (0.5 + thickness / 100)), ring.slice(0, 3));
    }
    const own = adding ? this.playersImage(adding === 'player' ? 'add_player' : 'add_robot') : null;
    if (own) ctx.imageAt(own, place);
    if (avatarUrl && !own) ctx.imageAt(avatarUrl, place, adding ? 110 : undefined);
    if (adding && !own) {
      const b = transparent(border) ? theme : border.slice(0, 3);
      ctx.circle(center, Math.max(4, int(size / 2)), b, Math.max(3, int(size / 24)));
      const plus = Math.max(6, int(size / 4)), thick = Math.max(4, int(size / 14));
      ctx.fillRect([center[0] - plus, center[1] - int(thick / 2), 2 * plus, thick], b);
      ctx.fillRect([center[0] - int(thick / 2), center[1] - plus, thick, 2 * plus], b);
    }
    if (layout.name && !transparent(textColor)) ctx.blitText(label, ...layout.name, textColor.slice(0, 3));
    if (detail && layout.detail && !transparent(textColor)) ctx.blitText(detail, ...layout.detail, textColor.slice(0, 3));
    return layout;
  };
  Renderer.prototype.removeButton = function (tileRect, selected) {
    const ctx = this.ctx, rect = tileLayout(tileRect, tileLook(ctx.colors), false, false).remove;
    if (selected) ctx.roundRect([rect[0] - 5, rect[1] - 5, rect[2] + 10, rect[3] + 10], Array(4).fill(int(rect[2] / 4)), null,
                                `rgb(${(colourOf(ctx.colors['menu-border']) || [255, 255, 255]).slice(0, 3).join(',')})`, 3);
    const own = this.playersImage('remove');
    if (!ctx.imageAt(own || this.imageUrl(PLAYER_IMAGES.remove), rect)) {
      ctx.blitRect2(rect, [200, 30, 30], { corners: 'All', radius: int(rect[2] / 4), alpha: 255 });
      ctx.blitText('-', ...rect, [255, 255, 255]);
    }
    return rect;
  };
  Renderer.prototype.sideBoxes = function (places, hidden, selected) {
    const ctx = this.ctx, zones = {};
    for (const [name, title, value] of [['sets', 'sets', '1'], ['mode', 'mode', 'leisure']]) {
      if (hidden.includes(name)) continue;
      const p = places[name];
      const rect = [p[0], p[1], p[2], int(p[3] / 2)];
      ctx.blitRect2(rect, ctx.color('menu-alternate'), { corners: 'Top' });
      ctx.blitText(title, ...rect, ctx.color('menu-text'));
      const rect2 = [rect[0], rect[1] + rect[3], rect[2], p[3] - rect[3]];
      if (selected === name) {
        ctx.blitRect2(rect2, ctx.color('menu-selected'), { padding: Number(ctx.colors.padding) || 0, borderSize: Number(ctx.colors['border-size']) || 0,
                                                          borderColor: ctx.color('menu-border'), corners: 'Bottom' });
      } else ctx.blitRect2(rect2, ctx.color('menu-header'), { alpha: 166, corners: 'Bottom' });
      ctx.blitText(value, ...rect2, ctx.color('menu-text'));
      zones[name] = p;
    }
    return zones;
  };
  // Les tuiles des joueurs dans leur zone (chosen : la premiere montree choisie) ; aussi dans le parcours (menus-journey.js)
  Renderer.prototype.playersTiles = function (area, chosen) {
    const ctx = this.ctx;
    const players = this.players && this.players.length ? this.players : ['Rémi', 'Julie'];
    const items = players.map((n, i) => ['player', n, i]).concat([['add', 'player'], ['add', 'robot']]);
    const rects = tilesLayout(items.length + 1, area);
    // (un robot de niveau 3 apres les joueurs, comme sur la borne)
    const robot = [['robot', ctx.translate('robot-name') + ' 1', players.length]];
    const shown = items.slice(0, players.length).concat(robot, items.slice(players.length));
    shown.forEach((item, i) => {
      const rect = rects[i];
      if (item[0] === 'add') {
        this.drawTile(rect, false, item[1] === 'robot' ? 'players-add-robot' : 'players-add-player',
                      item[1] === 'robot' ? this.imageUrl(PLAYER_IMAGES.robot) : null, null, 1, null, item[1]);
        return;
      }
      const position = i + 1;
      const colour = colourOf(ctx.colors['player' + position]);
      const avatar = item[0] === 'robot' ? PLAYER_IMAGES.robot : PLAYER_IMAGES.avatars[i % PLAYER_IMAGES.avatars.length];
      this.drawTile(rect, chosen && i === 0, item[1], this.imageUrl(avatar), colour, position,
                    item[0] === 'robot' ? 'robot-level-3' : null, null);
      this.removeButton(rect, false);
    });
  };
  // selected : un element (sets, mode, tiles, back, shake, final) montre dans l'etat choisi ; la
  // tuile choisie : la premiere
  Renderer.prototype.drawPlayers = function (selected) {
    const ctx = this.ctx;
    return this.withSkin('players', () => {
      this.screenFrame('players', 'players-names', 'players-tiles-subtitle');
      const places = this.playersPlaces(), hidden = this.playersHidden();
      this.playersTiles(places.tiles, selected === 'tiles');
      const zones = this.sideBoxes(places, hidden, selected);
      zones.tiles = places.tiles;
      zones.back = this.playersButton('back', 'back', 'escape', selected === 'back', places.back);
      if (!hidden.includes('shake')) zones.shake = this.playersButton('shake', 'shake', 'refresh', selected === 'shake', places.shake);
      zones.final = this.playersButton('final', 'continue', 'return', selected === 'final', places.final);
      return { zones: zones, count: Object.keys(zones).length, players: true, places: places, hidden: hidden, defaults: this.playersDefaultPlaces() };
    });
  };

  root.MenusRender = { SETTINGS_TABS: SETTINGS_TABS, tabOf: tabOf, settingsTab: settingsTab, takeBankOff: takeBankOff, Renderer: Renderer, combine: combine, merge: merge, buttonId: buttonId, buttonIcon: buttonIcon, FOOTERS: FOOTERS, INFO_NAMES: INFO_NAMES,
                       PLAYERS_PLACES: PLAYERS_PLACES, PLAYERS_REMOVABLE: PLAYERS_REMOVABLE, PLAYERS_IMAGES: PLAYERS_IMAGES,
                       LANGUAGES: LANGUAGES, STYLE_KEYS: STYLE_KEYS, tileLook: tileLook,
                       // (les joueurs montres : deux joueurs et un robot)
                       JOURNEY_AVATARS: PLAYER_IMAGES.avatars.concat([PLAYER_IMAGES.robot]) };
})(typeof window !== 'undefined' ? window : globalThis);
