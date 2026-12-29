"""
Donnees et images du configurateur de menus (docs/configurateur-menus.html), tirees du jeu :
- docs/menus-data.js : menus par defaut (menus/defaults.yaml), actions, jeux par categorie,
  textes traduits, couleurs et polices des themes clear, sombre et clair ;
- docs/assets/ : vignettes des fonds et des logos (images allegees), polices.
A relancer quand defaults.yaml, un theme, un logo ou les traductions changent.
Usage : python docs/generer_menus.py   (depuis la racine du depot ; les themes sombre et clair sont lus
dans .raspydarts_example/themes, ceux de l'archive exemple de la release « exemple »)
"""
import ast
import configparser
import json
import os
import re
import shutil
import sys
import unicodedata
from types import SimpleNamespace

import yaml
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from include import cmenus  # noqa: E402
from include import cmenustyle  # noqa: E402

DOCS = os.path.join(ROOT, 'docs')
ASSETS = os.path.join(DOCS, 'assets')
EXAMPLE_THEMES = os.path.join(ROOT, '.raspydarts_example', 'themes')
LANGUAGES = {'fr': 'fr_FR', 'en': 'en_GB', 'de': 'de_DE', 'es': 'es_ES', 'it': 'it_IT', 'nl': 'nl_NL'}
# Personnaliser le theme (include/cthemeeditor.py) : ce que le configurateur en reprend
THEME_EDITOR = ('PLATES', 'GROUPS', 'NONE_ALLOWED', 'TRANSPARENT_ALLOWED', 'SHORTCUT_TAGS', 'SHORTCUT_CHOICES', 'ALIGN_TAGS', 'ALIGN_CHOICES',
                'VALIGN_TAGS', 'VALIGN_CHOICES', 'POSITION_TAGS', 'SHAPE_TAGS', 'RADIUS_TAGS', 'SHAPE_LIMITS', 'PALETTE',
                'PERSO_NAME', 'TILE_COLOUR_TAGS', 'TILE_AUTO', 'TILE_NAME_TAG', 'TILE_NAME_CHOICES', 'SHAPE_MINIMA',
                'PERCENT_TAGS', 'TILE_REMOVE_TAG', 'TILE_REMOVE_CHOICES', 'TILE_REMOVE_OFFSETS', 'TILE_NAME_OFFSETS',
                'TILE_ROUND_OFFSETS', 'TILE_RADIUS_TAG', 'TILE_RADIUS_CHOICES', 'TILE_ROUND_TAG')
# Choix des joueurs (include/cplayersscreen.py) : les images de l'apercu
PLAYERS_PREVIEW = ('images/icons/player_remove.png', 'images/avatars/robots_espace/robot_steampunk.png',
                   'images/avatars/humains/femme_01.png', 'images/avatars/animaux/aigle.png')
# Parcours d'une partie (include/cparcours*.py) : les images des volets de Type de jeu, la partie montree
JOURNEY_PREVIEW = ('images/type_classic.jpg', 'images/type_fun.jpg', 'images/type_sport.jpg', 'images/type_favoris.jpg')
JOURNEY_GAME = 'Cricket'
# Taille des vignettes (le plus grand cote) : fonds, logos
BACKGROUND_SIZE = 1280
LOGO_SIZE = 256
BUTTON_SIZE = 720
JOURNEY_SIZE = 1000
# Les themes du configurateur ; clair est fait sur sombre (« base » de son theme.json, include/cthemebase.py) :
# il n'a que ses propres fichiers, le reste est pris dans sombre
THEMES = ('clear', 'sombre', 'clair')


def theme_base(theme):
    ''' Le theme sur lequel un theme est fait (« base » de son theme.json), None : aucun '''
    try:
        base = json.load(open(os.path.join(EXAMPLE_THEMES, theme, 'theme.json'), encoding='utf-8')).get('base')
    except (OSError, ValueError, AttributeError):
        return None
    return base if base and base != theme and os.path.isdir(os.path.join(EXAMPLE_THEMES, base)) else None


def theme_folder(theme, sub):
    ''' Un dossier d'un theme, le sien ou celui de sa base '''
    for name in (theme, theme_base(theme)):
        if name and os.path.isdir(os.path.join(EXAMPLE_THEMES, name, sub)):
            return os.path.join(EXAMPLE_THEMES, name, sub)
    return None


def colorset_clear():
    ''' ColorSet['clear'] de include/ColorSets.py (lu sans pygame) '''
    tree = ast.parse(open(os.path.join(ROOT, 'include', 'ColorSets.py'), encoding='utf-8').read())
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Subscript):
            target = node.targets[0]
            if getattr(target.value, 'id', '') == 'ColorSet' and ast.literal_eval(target.slice) == 'clear':
                return ast.literal_eval(node.value)
    raise SystemExit('ColorSet clear introuvable')


def constants(module, names):
    """ Des constantes d'un module du jeu, lues sans l'importer (sans pygame) """
    tree = ast.parse(open(os.path.join(ROOT, 'include', module), encoding='utf-8').read())
    values = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and node.targets[0].id in names:
            values[node.targets[0].id] = eval(compile(ast.Expression(node.value), module, 'eval'), {'tuple': tuple})  # noqa: S307
    return values


def animated_backgrounds():
    """ Les fonds animes (include/cbgchooser.py, ceffects.py) : types, lignes de chaque type, choix ;
    images fixes dans docs/assets/animated (docs/generer_fonds_animes.py) """
    effects = constants('ceffects.py', ('EFFECTS', 'COLORS', 'AMOUNTS', 'SPEEDS', 'SCENES'))
    chooser = constants('cbgchooser.py', ('TYPES', 'TYPE_ROWS'))
    folder = os.path.join(ASSETS, 'animated')
    stills = sorted(name for name in os.listdir(folder)) if os.path.isdir(folder) else []
    return {'types': list(chooser['TYPES']), 'rows': {k: list(v) for k, v in chooser['TYPE_ROWS'].items()},
            'scenes': [n for n in effects['SCENES'] if n != 'none'], 'effects': [n for n in effects['EFFECTS'] if n != 'none'],
            'colors': list(effects['COLORS']), 'amounts': list(effects['AMOUNTS']), 'speeds': list(effects['SPEEDS']),
            'rates': ['auto', '30', '20', '10', 'still'],
            'defaults': {'scene-color': 'auto', 'effect-color': 'auto', 'effect-amount': 'normal', 'effect-speed': 'normal', 'rate': 'auto'},
            'stills': {os.path.splitext(n)[0]: 'assets/animated/' + n for n in stills}}


def theme_editor():
    ''' Les planches de Personnaliser le theme (include/cthemeeditor.py, lu sans pygame) '''
    tree = ast.parse(open(os.path.join(ROOT, 'include', 'cthemeeditor.py'), encoding='utf-8').read())
    values = {}
    # Les constantes dans l'ordre, chacune avec celles d'avant (NONE_ALLOWED reprend JOURNEY_COLOUR_TAGS)
    known = {'range': range}
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            try:
                known[node.targets[0].id] = eval(compile(ast.Expression(node.value), 'cthemeeditor', 'eval'), known)  # noqa: S307
            except Exception:  # pylint: disable=broad-except
                continue
            if node.targets[0].id in THEME_EDITOR:
                values[node.targets[0].id] = known[node.targets[0].id]
    missing = set(THEME_EDITOR) - set(values)
    if missing:
        raise SystemExit(f'cthemeeditor : {missing} introuvable(s)')
    # Une planche : son nom, ses etiquettes (gauche puis droite, sans doublon), leurs points et sa maquette
    drawings = mockup_drawings()
    plates = []
    for name, _drawer, left, right in values['PLATES']:
        tags = []
        for tag, _x, _y in list(left) + list(right):
            if tag not in tags:
                tags.append(tag)
        plates.append({'name': name, 'tags': tags, 'points': [[tag, x, y] for tag, x, y in list(left) + list(right)],
                       'drawing': drawings[_drawer]})
    return {'plates': plates, 'mockup': MOCKUP_FORMAT, 'groups': [[name, list(names)] for name, names in values['GROUPS']],
            'noneAllowed': list(values['NONE_ALLOWED']),
            # Transparente : (r, g, b, 0) dans Colorset_perso.cfg, la case non dessinee
            'transparentAllowed': list(values['TRANSPARENT_ALLOWED']),
            # Transparente proposee pour toutes les couleurs (transparentAllowed : les fonds non dessines)
            'transparentEverywhere': True, 'shortcutTags': list(values['SHORTCUT_TAGS']),
            'shortcutChoices': [list(item) for item in values['SHORTCUT_CHOICES']],
            'alignTags': list(values['ALIGN_TAGS']), 'alignChoices': [list(item) for item in values['ALIGN_CHOICES']],
            'valignTags': list(values['VALIGN_TAGS']), 'valignChoices': [list(item) for item in values['VALIGN_CHOICES']],
            'positionTags': list(values['POSITION_TAGS']), 'shapeTags': list(values['SHAPE_TAGS']),
            'radiusTags': list(values['RADIUS_TAGS']), 'shapeLimits': values['SHAPE_LIMITS'],
            'palette': [list(color) for color in values['PALETTE']], 'file': values['PERSO_NAME'],
            # Tuiles des joueurs : couleurs a Auto (None : celle des menus de TILE_AUTO ; tile-border : la
            # couleur du joueur), place du nom, minima et formes en % (les autres : en pixels)
            'tileColourTags': list(values['TILE_COLOUR_TAGS']), 'tileAuto': values['TILE_AUTO'],
            'tileNameTag': values['TILE_NAME_TAG'], 'tileNameChoices': [list(item) for item in values['TILE_NAME_CHOICES']],
            'shapeMinima': values['SHAPE_MINIMA'], 'percentTags': list(values['PERCENT_TAGS']),
            'tileRemoveTag': values['TILE_REMOVE_TAG'], 'tileRemoveChoices': [list(item) for item in values['TILE_REMOVE_CHOICES']],
            # Free (Position libre) : tile-remove-x et tile-remove-y (curseurs, % ; bornes dans shapeLimits et shapeMinima),
            # un coin choisi les remet a 0
            'tileRemoveOffsets': list(values['TILE_REMOVE_OFFSETS']),
            # tile-name : Free = tile-name-x / tile-name-y ; tile-radius : value (%) ou round (cercle parfait, 'round') ;
            # tileRoundTag (tile-round-position) : etiquette sans valeur propre, ses curseurs tile-round-x / tile-round-y
            # (la tuile mise en rond) ; un choix de coin ou de place remet les decalages a 0.
            # Les fleches de la planche Tuiles suivent ce qu'elles montrent (le bouton, le nom, la forme)
            'tileNameOffsets': list(values['TILE_NAME_OFFSETS']), 'tileRoundOffsets': list(values['TILE_ROUND_OFFSETS']),
            'tileRadiusTag': values['TILE_RADIUS_TAG'], 'tileRadiusChoices': [list(item) for item in values['TILE_RADIUS_CHOICES']],
            'tileRoundTag': values['TILE_ROUND_TAG']}


# Maquettes de Personnaliser le theme : chaque draw_* de cthemeeditor joue sur un enregistreur
# (un faux pygame, sans fenetre). Coordonnees : parts de la maquette (x, w par sa largeur ; y, h
# par sa hauteur) ; les longueurs en pixels du jeu (arrondis, epaisseurs) : parts de sa hauteur.
# La maquette de reference : celle d'un ecran 1920 x 1080 (912 x 668 pixels)
REF_SCREEN = (1920, 1080)
REF_MOCKUP = (int(REF_SCREEN[0] * 7.6 / 16), int(REF_SCREEN[1] * 9.9 / 16))
ZOOM = 100  # maquette enregistree 100 fois plus grande : les int() du jeu ne decalent rien
MOCKUP_FORMAT = {
    'reference': {'screen': list(REF_SCREEN), 'mockup': list(REF_MOCKUP)},
    'units': "x, w, cx, x1, x2, r : parts de la largeur de la maquette ; y, h, cy, y1, y2 : parts de sa hauteur ; "
             "radius, width, borderWidth, outlineWidth : parts de sa hauteur (pixels du jeu / 668)",
    'frame': {'color': [90, 90, 90], 'width': round(2 / REF_MOCKUP[1], 4)},
    'background': [40, 40, 44],
    'rules': {
        'tag': "une couleur nommee (etiquette du Colorset) ; une etiquette a Aucune (None) : rien n'est dessine",
        'fill': "fond de toute la maquette : couleur de tag ; background sans tag, ou si tag est a Aucune",
        'box': "rectangle plein de tag (arrondi radius), puis, si border, son contour de border (epaisseur borderWidth)",
        'swatch': "si tag est a Aucune : contour outline (epaisseur outlineWidth, arrondi radius) ; sinon box de tag",
        'rect': "rectangle de couleur (tag ou color fixe) ; width 0 : plein, sinon contour de cette epaisseur",
        'text': "police du jeu, taille = max(8 px, (height si donne, sinon h) x size) ; un texte plus large que "
                "w - textSqueeze est ecrase en largeur a w - textSqueeze ; centre dans le rectangle, ou align left : "
                "a x + textMargin, right : a droite - textMargin ; valign top : colle en haut, bottom : en bas",
        'circle': "disque de couleur fixe color, centre (cx, cy), rayon r",
        'line': "trait de tag (ou color), de (x1, y1) a (x2, y2), epaisseur width",
        'shapedRow': "item de menu avec les formes du moment, s = referenceHeight (1080). Arrondi R : border-radius "
                     "'max' -> h / 2, sinon min(h / 2, border-radius / s) (une valeur illisible : 0). chosen : contour menu-border d'epaisseur "
                     "B = 2 x border-size / s (si B > 0, arrondi R), puis l'interieur = le rectangle reduit de B + P de "
                     "chaque cote (P = 2 x padding / s), plein de menu-selected, arrondi max(0, R - B - P), texte label "
                     "(size 0.6) en menu-text-white dans l'interieur. Sinon : plein de menu-buttons arrondi R, texte "
                     "label en menu-text-black",
        'shapedTile': "tuile de l'ecran des joueurs (include/cplayersscreen.py tile_look et tile_layout) ; kind : "
                      "chosen (tile-selected, texte tile-text-selected, joueur player1), player (tile-bg, tile-text, "
                      "joueur player2), add (tile-bg, un rond et un + au lieu de l'avatar). Couleurs a Auto (None) : "
                      "tile-bg = menu-buttons, tile-selected = menu-selected, tile-text = menu-text-black, "
                      "tile-text-selected = menu-text-white ; Transparente (r, g, b, 0) : fond non dessine. Arrondi : "
                      "tile-radius % de h (None : min(0,12 h, border-radius x h / (0,41 x 1080))). Bordure : epaisseur "
                      "tile-border-size x w / 340 (+ max(2, un quart) pour chosen), couleur tile-border, sinon celle du "
                      "joueur (add : menu-border). Avatar : carre de cote min(w x tile-avatar / 100, h x 0,6 x "
                      "tile-avatar / 74 ; 0,8 si le nom est masque), centre en largeur, jamais hors de la tuile ; un "
                      "anneau derriere (voir plus loin). Nom (hauteur 0,2 h, texte 0,6 de "
                      "cette hauteur) : tile-name Bottom sous l'avatar (avatar a 0,07 h du haut, nom 0,04 h dessous), "
                      "Top au-dessus (nom a 0,06 h du haut, avatar 0,03 h dessous), Hidden : pas de nom, avatar centre. "
                      "Hauteur du nom : tile-name-size % de h (x 0,75 avec le niveau d'un robot), largeur tile-name-width % "
                      "de w moins 2 bordures, centree sur la tuile (au-dela de 100 : le nom deborde) ; puis deplace de "
                      "tile-name-x % de w et tile-name-y % de h. Couleur de texte ou de bordure Transparente : non "
                      "dessinee. Bouton de retrait (kind chosen et player) : rectangle rouge (210, 30, 30) de cote "
                      "0,2 w (hauteur x 116 / 145), a 0,2 x cote du coin tile-remove (TopRight, TopLeft, BottomRight, "
                      "BottomLeft), puis deplace de tile-remove-x % de w et tile-remove-y % de h, un trait blanc au milieu ; son cote : "
                      "tile-remove-size % de w. tile-radius 'round' : fond et bordure en cercle parfait de diametre "
                      "min(w, h), centre deplace de tile-round-x % de w et tile-round-y % de h. Anneau autour de l'avatar : "
                      "disque de couleur tile-ring (None : la couleur du joueur ; Transparente : rien) de rayon "
                      "cote x (0,5 + tile-ring-size / 100) ; tile-ring-size 0 : pas d'anneau",
        'shapedButton': "bouton du bas : plein de menu-buttons, arrondi button-radius 'max' -> h / 2, sinon "
                        "min(h / 2, 2 x button-radius / s) (une valeur illisible : 0) ; texte label (size 0.6) en menu-text-black",
        'exampleRow': "item de menu dessine comme le theme : box menu-buttons (arrondi radius). Raccourci = valeur de "
                      "<prefix>-shortcuts : '' -> 'F1', None -> pas de raccourci, sinon ce texte. Avec raccourci : a "
                      "gauche un rectangle de hauteur h et de largeur shortcutRatio x h (en pixels), box menu-shortcut "
                      "(arrondi radius) et le raccourci en menu-text-white (size 0.6). Le texte : le reste de l'item, "
                      "moins les marges <prefix>-text-position (gauche, droite, haut, bas, en % de cette boite, "
                      "chacune ramenee entre 0 et 90 ; si deux marges opposees depassent 90 a elles deux, la seconde "
                      "(droite, bas) est reduite d'autant ; une valeur illisible : pas de marge) ; label en "
                      "menu-text-black, size 0.55, height = la hauteur de l'item (avant les marges), align = "
                      "<prefix>-text-align, valign = <prefix>-text-valign (en minuscules ; center sinon)",
    },
    'constants': {'textSqueeze': round(4 / REF_MOCKUP[0], 4), 'textMargin': round(6 / REF_MOCKUP[0], 4),
                  'shortcutRatio': 1.1, 'referenceHeight': REF_SCREEN[1]},
    'texts': "les textes des maquettes sont ceux du jeu, en francais (le jeu ne les traduit pas)",
}


class _Rect:
    ''' pygame.Rect : ce que les maquettes en utilisent '''
    def __init__(self, *args):
        if len(args) == 1:
            args = tuple(args[0])
        self.x, self.y, self.width, self.height = (int(value) for value in args)

    def __iter__(self):
        return iter((self.x, self.y, self.width, self.height))

    w = property(lambda self: self.width)
    h = property(lambda self: self.height)
    right = property(lambda self: self.x + self.width)
    bottom = property(lambda self: self.y + self.height)
    centerx = property(lambda self: self.x + self.width // 2)
    centery = property(lambda self: self.y + self.height // 2)
    center = property(lambda self: (self.centerx, self.centery))
    topleft = property(lambda self: (self.x, self.y))
    bottomright = property(lambda self: (self.right, self.bottom))

    def inflate(self, dx, dy):
        return _Rect(self.x - dx // 2, self.y - dy // 2, self.width + dx, self.height + dy)


class _Tag(tuple):
    ''' La couleur d'une etiquette : son nom, pas sa valeur '''
    def __new__(cls, name):
        made = super().__new__(cls, (0, 0, 0))
        made.name = name
        return made


def _x(value):
    return round(value / (REF_MOCKUP[0] * ZOOM), 4)


def _y(value):
    return round(value / (REF_MOCKUP[1] * ZOOM), 4)


def _area(rect):
    rect = _Rect(rect)
    return {'x': _x(rect.x), 'y': _y(rect.y), 'w': _x(rect.width), 'h': _y(rect.height)}


def _length(pixels):
    ''' Une longueur en pixels du jeu (maquette de reference) : part de sa hauteur '''
    return round(pixels / REF_MOCKUP[1], 4)


def _color(color):
    return {'tag': color.name} if isinstance(color, _Tag) else {'color': [int(part) for part in color[:3]]}


def mockup_drawings():
    ''' {draw_* : ses operations dans l'ordre du dessin} pour les planches de cthemeeditor '''
    import importlib.util
    import types
    ops = []

    def rect(_surface, color, area, width=0, border_radius=0):
        ops.append({'op': 'rect', **_area(area), **_color(color), 'width': _length(width),
                    'radius': _length(border_radius)})

    def line(_surface, color, start, end, width=1):
        ops.append({'op': 'line', 'x1': _x(start[0]), 'y1': _y(start[1]), 'x2': _x(end[0]), 'y2': _y(end[1]),
                    **_color(color), 'width': _length(width)})

    def circle(_surface, color, center, radius, width=0):
        ops.append({'op': 'circle', 'cx': _x(center[0]), 'cy': _y(center[1]), 'r': _x(radius), **_color(color)})

    fake = types.ModuleType('pygame')
    fake.Rect = _Rect
    fake.draw = types.SimpleNamespace(rect=rect, line=line, circle=circle)
    # cshapes (Bords lisses) importe gfxdraw : rien a enregistrer, les maquettes passent par draw
    fake.gfxdraw = types.ModuleType('pygame.gfxdraw')
    saved = sys.modules.get('pygame')
    saved_gfxdraw = sys.modules.get('pygame.gfxdraw')
    sys.modules['pygame'] = fake
    sys.modules['pygame.gfxdraw'] = fake.gfxdraw
    # Les formes de l'editeur passent par cshapes (Bords lisses) : une copie de cshapes faite sur le faux
    # pygame, sans lissage (ses formes tracees par draw, donc enregistrees), la vraie remise ensuite
    import include    # pylint: disable=import-outside-toplevel
    real_cshapes = sys.modules.pop('include.cshapes', None)
    try:
        spec = importlib.util.spec_from_file_location('cthemeeditor_maquettes',
                                                      os.path.join(ROOT, 'include', 'cthemeeditor.py'))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.cshapes.ACTIVE[0] = False
    finally:
        if real_cshapes is None:
            sys.modules.pop('include.cshapes', None)
            if hasattr(include, 'cshapes'):
                delattr(include, 'cshapes')
        else:
            sys.modules['include.cshapes'] = real_cshapes
            include.cshapes = real_cshapes
        if saved is None:
            del sys.modules['pygame']
        else:
            sys.modules['pygame'] = saved
        if saved_gfxdraw is None:
            sys.modules.pop('pygame.gfxdraw', None)
        else:
            sys.modules['pygame.gfxdraw'] = saved_gfxdraw

    class Recorder(module.ThemeEditor):
        ''' Les appels des maquettes enregistres ; ce qui depend des valeurs du moment : en parametres '''
        def color(self, tag):
            return _Tag(tag)

        def fill(self, mockup, tag=None):
            ops.append({'op': 'fill', **({'tag': tag} if tag else {})})

        def box(self, area, tag, radius=6, border=None):
            op = {'op': 'box', **_area(area), 'tag': tag, 'radius': _length(radius)}
            if border is not None:
                op.update(border=border, borderWidth=_length(3))
            ops.append(op)

        def glass(self, area, tag, alpha_tag, radius=6):
            # (le parcours : la colonne et le panneau, leur transparence dans alpha_tag, en %)
            ops.append({'op': 'box', **_area(area), 'tag': tag, 'radius': _length(radius), 'alphaTag': alpha_tag})

        def swatch(self, area, tag):
            ops.append({'op': 'swatch', **_area(area), 'tag': tag, 'radius': _length(8),
                        'outline': [90, 90, 90], 'outlineWidth': _length(2)})

        def text(self, text, area, tag, size=0.6, align='center', valign='center', height=None):
            op = {'op': 'text', 'text': text, **_area(area), 'tag': tag, 'size': size, 'align': align, 'valign': valign}
            if height is not None:
                op['height'] = _y(height)
            ops.append(op)

        def shaped_row(self, row, label, chosen, scale):
            ops.append({'op': 'shapedRow', **_area(row), 'label': label, 'chosen': chosen})

        def shaped_button(self, button, label, scale):
            ops.append({'op': 'shapedButton', **_area(button), 'label': label})

        def shaped_tile(self, area, label, kind):
            ops.append({'op': 'shapedTile', **_area(area), 'label': label, 'kind': kind})

        def example_row(self, prefix, label, row, values=None):
            ops.append({'op': 'exampleRow', **_area(row), 'prefix': prefix, 'label': label, 'radius': _length(6)})

    recorder = Recorder.__new__(Recorder)
    recorder.screen = types.SimpleNamespace(screen=None)
    recorder.size = (REF_SCREEN[0] * ZOOM, REF_SCREEN[1] * ZOOM)
    recorder.work = {}
    drawings = {}
    for _name, drawer, _left, _right in module.PLATES:
        ops.clear()
        getattr(recorder, drawer)(_Rect(0, 0, REF_MOCKUP[0] * ZOOM, REF_MOCKUP[1] * ZOOM))
        drawings[drawer] = list(ops)
    return drawings


def colorset_file(path):
    ''' Un Colorset.cfg de theme (comme cconfig.read_colorset) '''
    parser = configparser.ConfigParser(inline_comment_prefixes='#')
    parser.optionxform = str
    parser.read(path, encoding='utf-8')
    values = {}
    for option in parser.options('Colorset'):
        try:
            values[option] = ast.literal_eval(parser.get('Colorset', option))
        except (ValueError, SyntaxError):
            values[option] = parser.get('Colorset', option)
    return values


def json_value(value):
    ''' Valeurs du colorset en JSON : tuples -> listes '''
    if isinstance(value, tuple):
        return list(value)
    return value


def thumbnail(source, target, size, opaque):
    ''' Vignette : jpg pour une image opaque, webp (avec transparence) sinon '''
    os.makedirs(os.path.dirname(target), exist_ok=True)
    image = Image.open(source)
    image.thumbnail((size, size))
    if opaque:
        image.convert('RGB').save(target, 'JPEG', quality=82)
    else:
        image.convert('RGBA').save(target, 'WEBP', quality=82)


def images_of(folder, prefix):
    ''' Images d'un dossier (fonds, logos de menu, boutons faits d'images) : {chemin relatif : fichier} '''
    found = {}
    for sub in ('background', 'logos_menu', 'menus'):
        base = os.path.join(folder, 'images')
        for root, _, files in os.walk(os.path.join(base, sub)):
            for name in files:
                if name.lower().endswith(('.png', '.jpg', '.jpeg')):
                    full = os.path.join(root, name)
                    found[os.path.relpath(full, folder).replace('\\', '/')] = full
    if prefix == 'official':
        # Choix des joueurs : le bouton de retrait et quelques avatars pour l'apercu
        for relative in PLAYERS_PREVIEW + JOURNEY_PREVIEW:
            found[relative] = os.path.join(folder, relative)
    else:
        # Les images des volets de Type de jeu d'un theme, quand il a les siennes
        for relative in JOURNEY_PREVIEW:
            if os.path.isfile(os.path.join(folder, relative)):
                found[relative] = os.path.join(folder, relative)
    return found


def po_texts(lang_dir):
    ''' Traductions d'un .po : {msgid : msgstr} (chaines sur une ou plusieurs lignes) '''
    texts, msgid, msgstr, current = {}, None, None, None
    path = os.path.join(ROOT, 'locales', lang_dir, 'LC_MESSAGES', 'pydarts.po')
    for line in open(path, encoding='utf-8'):
        line = line.strip()
        if line.startswith('msgid '):
            if msgid is not None and msgstr is not None:
                texts[msgid] = msgstr
            msgid, msgstr, current = ast.literal_eval(line[6:]), None, 'id'
        elif line.startswith('msgstr '):
            msgstr, current = ast.literal_eval(line[7:]), 'str'
        elif line.startswith('"') and current == 'id':
            msgid += ast.literal_eval(line)
        elif line.startswith('"') and current == 'str':
            msgstr += ast.literal_eval(line)
    if msgid is not None and msgstr is not None:
        texts[msgid] = msgstr
    return texts


def functions(module, names):
    ''' Des fonctions d'un module du jeu qui ne demandent rien d'autre, lues sans l'importer (sans pygame) '''
    tree = ast.parse(open(os.path.join(ROOT, 'include', module), encoding='utf-8').read())
    found = {'re': re, 'unicodedata': unicodedata}
    body = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
    exec(compile(ast.Module(body=body, type_ignores=[]), module, 'exec'), found)  # noqa: S102
    return found


def journey():
    '''
    Le parcours d'une partie (include/cparcours.py et les 4 ecrans) : les places et tailles de la colonne, et
    la partie montree (les joueurs de chaque jeu ; la regle et les options du Cricket dans chaque langue, comme
    include/coptionschoice.py les dit)
    '''
    path = os.path.join(ROOT, 'games', 'classic', f'{JOURNEY_GAME}.py')
    shared = constants('cgame.py', ('DISPLAY_CHOICES', 'SENS_CHOICES'))
    game = {}
    for node in ast.parse(open(path, encoding='utf-8').read()).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], 'id', '') in ('OPTIONS', 'OPTION_CHOICES', 'OPTION_WHEN'):
            game[node.targets[0].id] = eval(compile(ast.Expression(node.value), path, 'eval'),  # noqa: S307
                                            {'cgame': SimpleNamespace(**shared)})
    limits = constants('coptionschoice.py', ('NUMBER_LIMITS',))['NUMBER_LIMITS']
    helpers = functions('coptionschoice.py', ('plain', 'described_options'))
    plain = helpers['plain']
    shown = [name for name in game['OPTIONS'] if not name.endswith(('Teaming', 'optionteamscore', 'optionhandicap'))
             and not any(str(game['OPTIONS'].get(other)) != str(value)
                         for other, value in (game.get('OPTION_WHEN', {}).get(name) or {}).items())]
    result = {}
    for lang, lang_dir in LANGUAGES.items():
        texts = po_texts(lang_dir)

        def translate(key, texts=texts):
            return texts.get(key) or key
        description = translate(f'Description-{JOURNEY_GAME}')
        helps = helpers['described_options'](description)
        options = []
        for name in shown:
            value = game['OPTIONS'][name]
            label = translate('colorset') if name == 'theme' else translate(f'{JOURNEY_GAME}-{name}')
            if label == f'{JOURNEY_GAME}-{name}':
                label = translate(f'AllGame-{name}')
            choices = game.get('OPTION_CHOICES', {}).get(name)
            if isinstance(value, bool):
                text, values = translate('yes' if value else 'no'), translate('option-values-yesno')
            elif choices or name == 'theme':
                names = ['default', 'sombre', 'clair'] if name == 'theme' else [translate(item) for _, item in choices]
                text = str(value) if name == 'theme' else translate(dict(choices).get(value, value))
                values = ', '.join(names[:-1]) + translate('option-values-or') + names[-1]
            else:
                low, high = limits.get(name, (0, 500))
                text = str(value)
                values = translate('option-values-range').replace('{low}', str(low)).replace('{high}', str(high))
            explained = next((translate(key) for key in (f'Help-{JOURNEY_GAME}-{name}', f'Help-{name}') if key in texts), None)
            if explained is None:
                wanted = plain(label)
                for described, line in helps:
                    own = plain(re.sub(r'\(.*?\)', '', described))
                    if own and wanted and (own in wanted or wanted in own):
                        explained = line
                        break
            kind = 'switch' if isinstance(value, bool) else 'list' if choices or name == 'theme' else \
                'number' if re.fullmatch(r'-?\d+', str(value)) else 'text'
            options.append({'label': label, 'kind': kind, 'on': value is True, 'value': text, 'help': explained, 'values': values,
                            'advice': next((translate(key) for key in (f'Advice-{JOURNEY_GAME}-{name}', f'Advice-{name}')
                                            if key in texts), None)})
        result[lang] = {'description': description, 'options': options}
    players = {}
    tree = ast.parse(open(os.path.join(ROOT, 'include', 'cconfig.py'), encoding='utf-8').read())
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) == "DefaultConfig['NbOfPlayersPerGame']":
            players = ast.literal_eval(node.value)
    return {'game': JOURNEY_GAME, 'players': players, 'texts': result,
            **{key.lower(): value for key, value in constants('cparcoursediteur.py', ('VEILS', 'SCREENS')).items()},
            'decors': constants('cparcours.py', ('DECORS',))['DECORS'],
            'columnSizes': {'portrait' if portrait else 'landscape': list(sizes) for portrait, sizes in
                            constants('cparcours.py', ('COLUMN_SIZES',))['COLUMN_SIZES'].items()},
            'layouts': constants('cparcoursreglages.py', ('LAYOUTS',))['LAYOUTS']}


def cards():
    ''' Type de jeu, Choix du jeu et Options en cartes (include/cchoiceeditor.py et les ecrans) : elements, places, limites '''
    editor = constants('cchoiceeditor.py', ('SCREENS', 'COLUMN_LIMITS'))
    games = constants('cgamechoice.py', ('GAME_PLACES', 'WIDE_LIST', 'COLUMNS'))
    options = constants('coptionschoice.py', ('OPTION_PLACES', 'WIDE', 'COLUMNS'))
    zone = constants('cchoice.py', ('CARDS_ZONE',))['CARDS_ZONE']
    return {'screens': editor['SCREENS'], 'limits': editor['COLUMN_LIMITS'],
            'columns': {'games': games['COLUMNS'], 'options': options['COLUMNS']},
            # wide : la liste (et le titre) sans la fiche du jeu ou le descriptif de l'option
            'places': {'categories': {'usual': {kind: {'cards': place} for kind, place in zone.items()}},
                       'games': {'usual': games['GAME_PLACES'], 'wide': {kind: {'list': place} for kind, place in games['WIDE_LIST'].items()}},
                       'options': {'usual': options['OPTION_PLACES'], 'wide': options['WIDE']}}}


def main():
    defaults = yaml.safe_load(open(os.path.join(ROOT, 'menus', 'defaults.yaml'), encoding='utf-8'))

    # Jeux par categorie (comme Screen.get_games_list)
    games = {}
    for category in ('classic', 'fun', 'sport'):
        names = []
        for root, _, files in os.walk(os.path.join(ROOT, 'games', category)):
            for name in files:
                base, extension = os.path.splitext(name)
                if extension == '.py' and base != '__init__':
                    names.append(base)
        games[category] = sorted(names)

    # Images : officielles (images/) et themes ; vignettes dans docs/assets
    if os.path.isdir(os.path.join(ASSETS, 'img')):
        shutil.rmtree(os.path.join(ASSETS, 'img'))
    sources = {'official': (ROOT, images_of(ROOT, 'official'))}
    for theme in THEMES:
        folder = os.path.join(EXAMPLE_THEMES, theme)
        sources[theme] = (folder, images_of(folder, theme) if os.path.isdir(folder) else {})
    images = {}
    for owner, (folder, found) in sources.items():
        images[owner] = {}
        for relative, full in sorted(found.items()):
            opaque = 'background' in relative and not relative.lower().endswith('.png') or relative.endswith('background.png') \
                or relative in JOURNEY_PREVIEW
            extension = '.jpg' if opaque else '.webp'
            target = os.path.join(ASSETS, 'img', owner, os.path.splitext(relative)[0] + extension)
            size = BACKGROUND_SIZE if 'background' in relative else JOURNEY_SIZE if relative in JOURNEY_PREVIEW \
                else BUTTON_SIZE if relative.startswith('images/menus/') else LOGO_SIZE
            thumbnail(full, target, size, opaque)
            images[owner][relative] = os.path.relpath(target, DOCS).replace('\\', '/')
    # Un theme fait sur un autre : les images de sa base, les siennes par-dessus
    for theme in THEMES:
        base = theme_base(theme)
        if base in images:
            images[theme] = {**images[base], **images[theme]}
    # Fonds officiels d'un theme (background.png, background_<theme>) : images/ a la racine
    for name in ('background.png', 'background_clear.png'):
        full = os.path.join(ROOT, 'images', name)
        target = os.path.join(ASSETS, 'img', 'official', 'images', os.path.splitext(name)[0] + '.jpg')
        thumbnail(full, target, BACKGROUND_SIZE, True)
        images['official'][f'images/{name}'] = os.path.relpath(target, DOCS).replace('\\', '/')

    # Polices : celles du jeu et celle du theme sombre
    fonts_dir = os.path.join(ASSETS, 'fonts')
    os.makedirs(fonts_dir, exist_ok=True)
    fonts = {}
    for name in sorted(os.listdir(os.path.join(ROOT, 'fonts'))):
        if name.lower().endswith(('.ttf', '.otf')):
            shutil.copyfile(os.path.join(ROOT, 'fonts', name), os.path.join(fonts_dir, name))
            fonts[name] = f'assets/fonts/{name}'

    # Themes : couleurs (clear, puis le Colorset.cfg du theme), police, fond
    clear = colorset_clear()
    themes = {}
    for theme in THEMES:
        colors = dict(clear)
        font = 'MaPolice.ttf'
        cfg = os.path.join(EXAMPLE_THEMES, theme, 'other', 'Colorset.cfg')
        if theme != 'clear' and os.path.isfile(cfg):
            colors.update(colorset_file(cfg))
            # Ce qui a ete choisi dans Personnaliser le theme (other/Colorset_perso.cfg), par-dessus,
            # comme le jeu le lit : le theme du site est celui de la borne
            perso = os.path.join(EXAMPLE_THEMES, theme, 'other', 'Colorset_perso.cfg')
            if os.path.isfile(perso):
                colors.update(colorset_file(perso))
            if colors.get('font'):
                font_file = os.path.basename(str(colors['font']))
                source = os.path.join(theme_folder(theme, 'font') or '', font_file)
                if os.path.isfile(source):
                    shutil.copyfile(source, os.path.join(fonts_dir, font_file))
                    fonts[font_file] = f'assets/fonts/{font_file}'
                    font = font_file
            # Les autres polices de son dossier (celle d'avant, gardee pour ceux qui l'avaient choisie)
            font_dir = theme_folder(theme, 'font')
            for name in sorted(os.listdir(font_dir)) if font_dir else ():
                if name.lower().endswith(('.ttf', '.otf')) and name not in fonts:
                    shutil.copyfile(os.path.join(font_dir, name), os.path.join(fonts_dir, name))
                    fonts[name] = f'assets/fonts/{name}'
        colors.pop('font', None)
        background = 'images/background/background.png' if 'images/background/background.png' in images.get(theme, {}) \
            else 'images/background.png'
        # Ses menus, comme le jeu les lit (themes/<theme>/menus.yaml, puis menu/menus.yaml) : le
        # configurateur part d'eux pour ce theme
        # (un theme fait sur un autre sans menus a lui : ceux de sa base)
        theme_menus = {}
        for owner in (theme, theme_base(theme)):
            for path in (os.path.join(EXAMPLE_THEMES, owner or '', cmenus.FILE_NAME),
                         os.path.join(EXAMPLE_THEMES, owner or '', cmenus.THEME_FILE)):
                if owner and os.path.isfile(path):
                    theme_menus = cmenus.merge(theme_menus, yaml.safe_load(open(path, encoding='utf-8')) or {})
            if theme_menus:
                break
        themes[theme] = {'colors': {key: json_value(value) for key, value in colors.items()},
                         'font': font, 'background': background, 'menus': theme_menus}

    # Textes : les cles des menus par defaut, des boutons et des ecrans du jeu
    keys = set()

    def collect(value):
        if isinstance(value, dict):
            for item in value.values():
                collect(item)
        elif isinstance(value, list):
            for item in value:
                collect(item)
        elif isinstance(value, str) and re.fullmatch(r'[A-Za-z0-9_.-]+', value):
            keys.add(value)
    collect(defaults)
    keys.update(['sets', 'mode', 'leisure', 'competition', 'shake', 'players-tiles-subtitle', 'players-add-player',
                 'players-add-robot', 'robot-name', 'robot-level-3', 'editor-screen-players', 'players-editor-tiles',
                 'players-editor-image-remove', 'players-editor-image-add-player', 'players-editor-image-add-robot',
                 'players-editor-reset-one', 'editor-delete-shown', 'editor-delete-button', 'players-editor-reset'])
    keys.update(['back', 'save', 'continue', 'yes', 'no', 'game-list', 'players-names', 'players-names-subtitle',
                 'game-options', 'game-type-menu', 'categories', 'exit', 'realy-stop'])
    # Le parcours d'une partie et son editeur (include/cparcours*.py)
    keys.update(['step-players', 'step-type', 'step-game', 'step-options', 'games-count', 'games-count-one', 'game-rule',
                 'game-playable', 'game-not-playable', 'game-players-range', 'game-players-pairs', 'choose-game', 'launch-game',
                 'keep-settings', 'option-values', 'option-advice', 'option-no-help', 'choice-editor-options',
                 'choice-editor-option-card', 'choice-editor-reset-one', 'choice-editor-reset-all', 'editor-screen-categories',
                 'editor-screen-games', 'editor-screen-options', 'editor-name', 'editor-image-default'])
    # Les memes ecrans en cartes (include/cchoice.py, cgamechoice.py, coptionschoice.py)
    keys.update(['step-play', 'more-games-below', 'more-games-below-one', 'more-options-below', 'more-options-below-one',
                 'game-rule-full', 'game-players-short', 'game-players-only', 'pale-games', 'players-chip', 'options-count',
                 'option-heading', 'rule-on-phone', 'add-favorite', 'remove-favorite'])
    # Les onglets de Parametrage
    keys.update(label for label, _ in cmenus.SETTINGS_TABS)
    keys.update(f'{game}-name' for game in games['classic'])
    texts = {}
    for lang, lang_dir in LANGUAGES.items():
        all_texts = po_texts(lang_dir)
        prefixed = {key for key in all_texts if key.startswith(('choice-editor-', 'game-type', 'favorite', 'dmd-', 'theme-', 'animated-', 'editor-background', 'screens-background', 'journey-'))}
        texts[lang] = {key: all_texts[key] for key in sorted(keys | prefixed) if key in all_texts and all_texts[key]}

    data = {
        'defaults': defaults,
        # (players_bank : dans Mes joueurs, garde pour les anciens themes seulement)
        'actions': sorted(action for action in cmenus.ACTIONS if action != 'players_bank'),
        'prefixes': list(cmenus.ACTION_PREFIXES),
        'games': games,
        'themes': themes,
        'images': images,
        'fonts': fonts,
        'texts': texts,
        'styleDefaults': cmenustyle.STYLE_DEFAULTS,
        'layoutDefaults': cmenustyle.LAYOUT_DEFAULTS,
        'gapDefault': cmenustyle.GAP_DEFAULT,
        'themeEditor': theme_editor(),
        'animated': animated_backgrounds(),
        'journey': journey(),
        'cards': cards(),
    }
    with open(os.path.join(DOCS, 'menus-data.js'), 'w', encoding='utf-8', newline='\n') as file:
        file.write('// Genere par docs/generer_menus.py : ne pas modifier a la main\n')
        file.write('const MENUS_DATA = ' + json.dumps(data, ensure_ascii=False, indent=1) + ';\n')

    total = sum(os.path.getsize(os.path.join(root, name)) for root, _, files in os.walk(ASSETS) for name in files)
    print(f"menus-data.js : {os.path.getsize(os.path.join(DOCS, 'menus-data.js')) // 1024} ko ; "
          f"assets : {total // 1024} ko ; images {sum(len(v) for v in images.values())}, polices {len(fonts)}")


if __name__ == '__main__':
    main()
