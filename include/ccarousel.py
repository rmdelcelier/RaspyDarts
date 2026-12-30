"""Opt-in carousel for the menus loaded by cmenus. No changes to button actions."""

import time
from pathlib import Path

import pygame as pg

# Image indices in the original horizontal theme. New themes use background.image.
ACTIONS = """local_game network menu:miscellaneous trophies gallery favorite_players favorite_games online_settings customization animations backups exhibition raspy2dmd edit_screens autodarts voice setup_buttons usb_pads coins setup_pins_leds setup_leds setup_segment_colors setup_camera button_leds test_buttons test_target test_toys setup_card setup_target_leds granboard chtimiss favorite_servers""".split()
LABELS = dict(
    zip(
        ACTIONS,
        """Partie simple|Partie en réseau|Divers|Trophées|Galerie|Mes joueurs|Jeux favoris|Réglages en ligne|Personnalisation|Animations|Sauvegardes|Mode exposition|Raspy2DMD|Modifier les écrans|Autodarts|Commande vocale|Boutons|Manettes USB|Monnayeur|Broches LED|Réglage LED|Couleurs des segments|Caméra|LED des boutons|Test des boutons|Test de la cible|Test des accessoires|Carte électronique|LED de la cible|GranBoard|ChtiMISS|Serveurs favoris""".split(
            "|"
        ),
    )
)
FOOT = {
    "back": "Retour",
    "menu:settings": "Paramètres",
    "update": "Vérifier les mises à jour",
    "reset": "Réinitialiser",
    "restart": "Redémarrer",
    "desktop": "Bureau",
    "shutdown": "Éteindre",
    "activity": "Activité",
    "infos": "Infos",
}


def orientation(menu):
    if menu.get("layout") != "carousel" and menu.get("neon_carrousel") is not True:
        return None
    axis = menu.get("carousel_orientation", "horizontal")
    return axis if axis in ("horizontal", "vertical") else None


def split(items, vertical):
    cards, bar = [], []
    fixed = set(FOOT)
    if vertical:
        fixed.add("menu:miscellaneous")
    for button in items:
        target = bar if button.get("footer") or button["action"] in fixed else cards
        target.append(button)
    order = {
        "back": -2,
        "menu:settings": -1,
        "menu:miscellaneous": -1,
        "reset": 2,
        "update": 2,
        "shutdown": 3,
    }
    bar.sort(key=lambda button: order.get(button["action"], 0))
    return cards, bar


def asset(root, relative):
    """Only local theme files, including for a theme loaded through a symlink."""
    if not root or not isinstance(relative, str) or not relative:
        return None
    try:
        path = (root / relative).resolve()
        if root in path.parents and path.is_file():
            return pg.image.load(str(path)).convert_alpha()
    except (OSError, ValueError, RuntimeError, pg.error):
        pass
    return None


def fit(pic, w, h):
    scale = min(w / pic.get_width(), h / pic.get_height())
    return pg.transform.smoothscale(
        pic, (max(1, round(pic.get_width() * scale)), max(1, round(pic.get_height() * scale)))
    )


def tilt(pic, vertical, distance):
    """Narrow the edge farthest from the selected card."""
    w, h = pic.get_size()
    out = pg.Surface((w, h), pg.SRCALPHA)
    length, span = (h, w) if vertical else (w, h)
    for start in range(0, length, 5):
        thick = min(5, length - start)
        fraction = start / length if distance > 0 else 1 - start / length
        gap = int(0.065 * span * fraction * min(1, abs(distance)))
        src = (0, start, w, thick) if vertical else (start, 0, thick, h)
        dst = pg.Rect(src).inflate(-2 * gap, 0) if vertical else pg.Rect(src).inflate(0, -2 * gap)
        out.blit(pg.transform.scale(pic.subsurface(src), dst.size), dst)
    return out


class View:
    def __init__(self, host, name, menu, cards, bar, vertical):
        self.host = host
        self.screen = host.screen
        self.w, self.h = w, h = self.screen.get_size()
        self.cards, self.bar, self.n = cards, bar, len(cards)
        self.vertical = vertical
        self.index = self.last = 0
        self.bottom = None
        self.zones = {}
        self.cache = {}
        root = host.file_class.theme_dir
        self.root = Path(root).resolve() if root else None
        self.legacy = menu.get("neon_carrousel") is True
        self.numbered = self.legacy and not vertical
        background = menu.get("background")
        path = background.get("image") if isinstance(background, dict) else background
        bg = asset(self.root, "carrousel/fond.jpg") if self.numbered else None
        bg = bg or asset(self.root, path) or asset(self.root, "images/background.jpg")
        self.bg = pg.Surface((w, h)).convert()
        self.bg.fill((5, 12, 27))
        if bg:
            self.bg.blit(pg.transform.smoothscale(bg, (w, h)), (0, 0))
        self.size = (
            (int(min(0.65 * w, 0.752 * h)), int(0.235 * h))
            if vertical
            else (int(min(0.30 * w, 0.52 * h)), int(0.60 * h))
        )
        self.duration = 0.20 if menu.get("carousel_animation", True) else 0
        self.font = None
        if self.numbered and self.root:
            font = (self.root / "carrousel/BarlowCondensed_700Bold_Italic.ttf").resolve()
            if self.root in font.parents and font.is_file():
                self.font = str(font)

    def label(self, b):
        if b.get("text"):
            return self.host.styled_text(b)
        a = b["action"]
        if self.legacy:
            if self.vertical and a == "menu:miscellaneous":
                return "Paramètres"
            if a in FOOT or a in LABELS:
                return FOOT.get(a) or LABELS[a]
        return self.host.lang.translate(str(b.get("id") or a))

    def tile(self, b, lit, footer=False):
        key = (id(b), lit, footer)
        if key in self.cache:
            return self.cache[key]
        w, h = self.size
        if footer:
            w = int(min(0.96 * self.w / len(self.bar), self.h * 0.49) * 0.962)
            h = int(0.082 * self.h)
        w, h = max(2, w), max(2, h)
        regular = b.get("background")
        normal = regular.get("image") if isinstance(regular, dict) else None
        state = b.get("selected" if lit else "normal")
        look = state.get("background") if isinstance(state, dict) else None
        selected = look.get("image") if isinstance(look, dict) else None
        pic = None
        highlighted = False
        if self.vertical and footer and isinstance(normal, str):
            folder = "survol" if lit else "normal"
            pic = asset(self.root, "bandeaux/" + folder + "/" + Path(normal).name)
        if not self.numbered:
            pic = pic or asset(self.root, selected)
            highlighted = pic is not None
            pic = pic or asset(self.root, normal)
        if pic:
            result = fit(pic, w, h)
            if lit and not highlighted:
                pg.draw.rect(result, (103, 242, 255), result.get_rect(), max(2, h // 60))
        else:
            result = self.fallback(b, w, h, lit, footer)
        if len(self.cache) >= 32:
            self.cache.pop(next(iter(self.cache)))
        self.cache[key] = result
        return result

    def fallback(self, b, w, h, lit, footer):
        surface = pg.Surface((w, h), pg.SRCALPHA)
        edge = max(1, min(w, h) // 54)
        radius = max(2, min(w, h) // 12)
        rect = surface.get_rect()
        pg.draw.rect(surface, (5, 19, 32, 248), rect, 0, radius)
        pg.draw.rect(
            surface, (96, 248, 255) if lit else (70, 131, 164), rect, edge * 2 if lit else edge, radius
        )
        a = b["action"]
        y = h // 2
        if self.numbered and not footer and a in ACTIONS:
            index = 7 if a == "favorite_servers" else ACTIONS.index(a)
            icon = asset(self.root, f"carrousel/{index}.jpg")
            if icon:
                icon = fit(icon, w - 6 * edge, int(0.78 * h))
                surface.blit(icon, icon.get_rect(center=(w // 2, int(h * 0.407))))
                y = int(0.884 * h)
        size = max(12, int(min(h * 0.55, w * 0.18)))
        try:
            font = pg.font.Font(self.font, size)
        except (OSError, pg.error):
            font = pg.font.Font(None, size)
        title = font.render(self.label(b), True, (249, 253, 255))
        title = fit(title, 0.91 * w, min(title.get_height(), 1.7 * min(y, h - y)))
        surface.blit(title, title.get_rect(center=(w // 2, y)))
        return surface

    def draw(self, pos=None):
        w, h = self.w, self.h
        self.screen.blit(self.bg, (0, 0))
        self.zones.clear()
        pos = self.index if pos is None else pos
        old = self.screen.get_clip()
        if self.vertical:
            self.screen.set_clip((0, round(0.195 * h), w, round(0.67 * h)))
        try:
            distances = [((i - pos + self.n / 2) % self.n - self.n / 2, i) for i in range(self.n)]
            for d, i in sorted(distances, key=lambda pair: -abs(pair[0])):
                self.draw_card(i, d)
        finally:
            self.screen.set_clip(old)
        if self.n > 1:
            self.controls()
        for j, b in enumerate(self.bar):
            space = min(0.96 * w / len(self.bar), h * 0.49)
            center = (round(w * 0.5 + (j - (len(self.bar) - 1) / 2) * space), round(0.932 * h))
            pic = self.tile(b, self.bottom == j, True)
            self.blit(pic, center, ("bar", j), 0.5 if b.get("unavailable") else 1)

    def blit(self, pic, center, key, alpha):
        if alpha < 1:
            pic = pic.copy()
            pic.set_alpha(max(0, round(255 * alpha)))
        rect = pic.get_rect(center=center)
        self.screen.blit(pic, rect)
        self.zones[key] = rect

    def draw_card(self, i, d):
        v = abs(d)
        if v >= (1.37 if self.vertical else 2.45):
            return
        b = self.cards[i]
        lit = v < 0.5 and self.bottom is None and not b.get("unavailable")
        pic = self.tile(b, lit)
        k = min(v, 1)
        if self.vertical:
            center = (self.w // 2, round(self.h * (0.515 + d * 0.222)))
            scale = 1 - 0.33 * k
            alpha = (1 - 0.24 * k) * min(1, (1.37 - v) / 0.37)
        else:
            far = max(0, v - 1)
            offset = (0.257 * k + 0.181 * far) * (1 if d > 0 else -1)
            center = (round(self.w * (0.5 + offset)), round(self.h * 0.49))
            scale = 1 - 0.37 * k - 0.22 * far
            alpha = 1 - 0.48 * k - 0.35 * far
        if v > 0.001:
            pic = tilt(fit(pic, pic.get_width() * scale, pic.get_height() * scale), self.vertical, d)
        if b.get("unavailable"):
            alpha *= 0.5
        self.blit(pic, center, ("card", i), alpha)

    def controls(self):
        w, h = self.w, self.h
        color = (255, 220, 133) if self.vertical else (67, 246, 255)
        for sign in (-1, 1):
            u = max(4, round(h * 0.014))
            if self.vertical:
                x, y = w // 2, round(h * (0.515 + sign * 0.132))
                points = [(x - u, y - sign * u // 3), (x, y + sign * u // 3), (x + u, y - sign * u // 3)]
            else:
                x, y = round(w * 0.5 + sign * (self.size[0] * 0.5 + w * 0.016)), round(h * 0.49)
                points = [(x - sign * u, y - u), (x, y), (x - sign * u, y + u)]
            pg.draw.lines(self.screen, color, False, points, max(2, u // 3))
            self.zones["step", sign] = pg.Rect(x - u, y - u, 2 * u, 2 * u)
        for i in range(self.n):
            offset = (i - (self.n - 1) / 2) * min(0.035, 0.45 / self.n)
            center = (
                (w // 2 + self.size[0] // 2 + round(0.043 * h), round((0.515 + offset) * h))
                if self.vertical
                else (round(0.5 * w + offset * h), round(0.837 * h))
            )
            pg.draw.circle(
                self.screen,
                color if i == self.index else (94, 116, 124),
                center,
                max(2, round(h * (0.009 if i == self.index else 0.005))),
            )

    def move(self, delta, refresh):
        old = self.index
        self.index = (old + delta) % self.n
        if not self.duration or self.n == 1 or delta == 0:
            return
        start = time.monotonic()
        while True:
            t = (time.monotonic() - start) / self.duration
            if t >= 1:
                break
            self.draw(old + delta * t * t * (3 - 2 * t))
            refresh()
            pg.time.wait(9)

    def focus(self):
        return self.cards[self.index] if self.bottom is None else self.bar[self.bottom]

    def navigate(self, d, refresh):
        step = 1 if d in ("right", "down", "next") else -1
        if d in ("next", "previous"):
            cursor = self.index if self.bottom is None else self.n + self.bottom
            cursor = (cursor + step) % (self.n + len(self.bar))
            if cursor < self.n:
                self.bottom = None
                self.move((cursor - self.index + self.n // 2) % self.n - self.n // 2, refresh)
            else:
                self.last = self.bottom = cursor - self.n
        elif self.bottom is not None:
            if d in ("up", "down"):
                self.bottom = None
            else:
                self.last = self.bottom = (self.bottom + step) % len(self.bar)
        elif (d in ("up", "down")) == self.vertical:
            self.move(step, refresh)
        elif self.bar:
            self.bottom = self.last

    def click(self, point, refresh):
        for (kind, i), rect in reversed(list(self.zones.items())):
            if not rect.collidepoint(point):
                continue
            if kind == "bar":
                self.last = self.bottom = i
                return self.focus()
            self.bottom = None
            if kind == "card" and self.index == i:
                return self.focus()
            delta = i if kind == "step" else (i - self.index + self.n // 2) % self.n - self.n // 2
            self.move(delta, refresh)
            break


def run(screen, name, items, everything, hook, initial):
    from include import cmenus, cvoice

    menus = screen.menus()
    menu = menus.menu(name)
    vertical = orientation(menu) == "vertical"
    cards, bar = split(items, vertical)
    if not cards:
        return None
    directions = ("up", "down", "left", "right", "next", "previous")
    keys = {d: menus.keys(d) for d in directions + ("back", "validate")}
    remember = menu.get("remember", True)

    def make_view(first):
        view = View(screen, name, menu, cards, bar, vertical)
        for i, b in enumerate(cards + bar):
            if menus.button_id(b) == first:
                if i < len(cards):
                    view.index = i
                else:
                    view.last = view.bottom = i - len(cards)
        return view

    saved = getattr(screen, "carousel_last", {}) if remember else {}
    view = make_view(initial or saved.get(name))
    refresh = screen.update_screen
    previous = None
    while True:
        command = cvoice.menu_command(screen, name) or (hook() if hook else None)
        if isinstance(command, dict):
            return command
        leaving = screen.menu_exit(name, everything)
        if leaving is not None:
            return leaving
        view.draw()
        refresh()
        screen.main_menu_drawn(name)
        if previous is not view.focus():
            previous = view.focus()
            screen.dmd.send_text(view.label(previous))
        key = screen.rpi.listen_inputs(
            ["arrows", "fx", "alpha", "math"],
            [
                "escape",
                "PLAYERBUTTON",
                "BACKUPBUTTON",
                "TOGGLEFULLSCREEN",
                "GAMEBUTTON",
                "single-click",
                "double-click",
                "resize",
                "VOLUME-UP",
                "VOLUME-DOWN",
                "enter",
                "space",
            ],
            events=[(screen.wait_event_time, "EVENT", "wait")],
        )
        if (
            key == "resize"
            or view.screen is not screen.screen
            or screen.screen.get_size() != (view.w, view.h)
        ):
            view = make_view(menus.button_id(view.focus()))
            continue
        if isinstance(key, tuple):
            b = view.click(key[:2], refresh)
        else:
            direction = next((d for d in directions if key in keys[d]), None)
            if direction:
                view.navigate(direction, refresh)
                continue
            if key in keys["validate"]:
                b = view.focus()
            else:
                pressed = "escape" if key in keys["back"] else key
                b = (
                    next(
                        (
                            x
                            for x in everything
                            if pressed in [cmenus.key_name(k) for k in cmenus.as_list(x.get("shortcut"))]
                        ),
                        None,
                    )
                    if pressed
                    else None
                )
                if b is None and pressed == "escape":
                    b = next((x for x in everything if x["action"] == "back"), None)
                if b is None:
                    if key:
                        screen.volume_key(key)
                    continue
        if not b or b.get("unavailable"):
            continue
        if b.get("confirm") and not screen.wait_validation(screen.lang.translate(str(b["confirm"]))):
            continue
        if remember:
            if not hasattr(screen, "carousel_last"):
                screen.carousel_last = {}
            screen.carousel_last[name] = menus.button_id(cards[view.index])
        return b
