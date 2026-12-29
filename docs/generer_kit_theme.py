"""
Kit « thème par IA » (docs/kit-theme-ia) : tout ce qu'il faut à une IA pour créer un thème, dans un zip
par langue (raspydarts-kit-theme-ia-fr.zip, -en, -de, -es, -it, -nl).

Usage : python docs/generer_kit_theme.py [dossier des zips]     (à relancer à chaque version)

Fabriqués ici depuis le code du jeu, donc toujours à jour : outils/moteur.py (placement des boutons et des
tuiles), outils/donnees.json, REFERENCE.md. Écrits à la main : PROMPT.md, LISEZMOI.md, outils/verifier.py,
outils/icones.py, theme-depart/, dispositions/, captures/. Mis dans le zip seulement (pas dans le dépôt) :
images-de-depart/, prises du thème « sombre ». Le thème de départ et les trois dispositions sont contrôlés
avant de faire le zip ; une couleur ajoutée au jeu et pas décrite ici arrête la fabrication.

Traduit : ce que lit le joueur, langues/<langue>/ (README.md à la place de LISEZMOI.md, envies.md au début de
PROMPT.md). Le reste, lu par l'IA, est en français dans tous les zips.
"""
import ast
import gettext
import json
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
import zipfile

import numpy
import yaml
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIT = os.path.join(ROOT, 'docs', 'kit-theme-ia')
SOMBRE = os.path.join(ROOT, '.raspydarts_example', 'themes', 'sombre')
POLICE = 'NotoSansDisplay_SemiCondensed-BoldItalic.ttf'
VERSION_MINIMALE = '4.6.14'
# Langue : (traduction du jeu, « réponds en … ») ; LIBELLES : ceux du jeu écrits dans le README
LANGUES = {'fr': ('fr_FR', 'français'), 'en': ('en_GB', 'anglais'), 'de': ('de_DE', 'allemand'), 'es': ('es_ES', 'espagnol'),
           'it': ('it_IT', 'italien'), 'nl': ('nl_NL', 'néerlandais')}
LIBELLES = ('parameters', 'edit-screens', 'theme-import', 'editor-import-home', 'journey-type')
sys.path.insert(0, ROOT)
from include import ceffects, cmenus  # noqa: E402
from include.ColorSets import ColorSet  # noqa: E402

# Ce que colore chaque réglage. (groupe, [(réglage, rôle)])
COULEURS = (
    ('Menus et réglages', (
        ('menu-header', 'bandeau du titre, en haut des écrans'), ('menu-text', 'texte du bandeau de titre'),
        ('menu-buttons', 'fond des boutons'), ('menu-text-black', 'texte des boutons (malgré son nom, toute couleur convient)'),
        ('menu-selected', 'fond du bouton choisi : la couleur d\'accent'), ('menu-text-white', 'texte du bouton choisi'),
        ('menu-border', 'bordure du bouton choisi'), ('menu-shortcut', 'case des raccourcis (F1, F2…)'),
        ('menu-alternate', 'en-têtes des listes de réglages'), ('menu-item-black', 'fond des lignes de réglages'),
        ('menu-item-white', 'fond des valeurs de réglages'), ('menu-ok', 'message : tout va bien ; fond sous menu-text-black, et couleur de TEXTE sur le bandeau et le fond : teinte moyenne'),
        ('menu-warning', 'message : attention ; aussi une couleur de TEXTE sur le fond : claire sur un thème sombre'), ('menu-ko', 'message : erreur ; mêmes usages que menu-ok : teinte moyenne'), ('menu-favorite', 'étoile et marque des favoris'),
        ('menu-inactive', 'élément indisponible'), ('info-version', 'numéro de version dans Paramètres (None : comme les textes)'),
        ('info-model', 'modèle du Raspberry Pi (None : idem)'), ('info-ips', 'adresses réseau (None : idem)'))),
    ('Messages et description', (
        ('message-bg', 'fond des messages'), ('message-text', 'texte des messages'), ('description-bg', 'fond de la description d\'un jeu'),
        ('description-game', 'nom du jeu dans sa description'), ('description-text', 'texte de la description'))),
    ('Choix d\'une partie (Qui joue ?, Type de jeu, Choix du jeu, Options)', (
        ('journey-accent', 'étape en cours et bouton principal ; ni trop claire (un petit texte blanc est écrit dessus) ni trop foncée (elle écrit de petits titres sur journey-veil)'), ('journey-title', 'grands titres'), ('journey-text', 'textes'),
        ('journey-muted', 'textes secondaires'), ('journey-veil', 'voile posé sur l\'image du jeu ; sombre ou clair, il décide du reste'),
        ('journey-column', 'colonne des étapes, à gauche'), ('journey-done', 'étape terminée'), ('journey-todo', 'étape à venir'),
        ('journey-tile', 'case sous l\'icône d\'un jeu ; (0, 0, 0, 0) : aucune, l\'icône est plus grande et son cadre suffit'), ('journey-tile-selected', 'case du jeu choisi'),
        ('journey-tile-text-selected', 'texte de la case choisie'), ('journey-glass', 'panneau des options'),
        ('journey-button', 'boutons du bas'), ('journey-button-text', 'texte des boutons du bas'), ('journey-favorite', 'étoile'),
        ('journey-ok', 'pastille « jouable »'), ('journey-ko', 'pastille « pas jouable »'))),
    ('Tuiles des joueurs (None : couleurs des menus)', (
        ('tile-bg', 'fond d\'une tuile'), ('tile-selected', 'tuile choisie'), ('tile-text', 'nom du joueur'),
        ('tile-text-selected', 'nom sur la tuile choisie'), ('tile-border', 'bordure'), ('tile-ring', 'anneau autour de l\'avatar'))),
    ('Joueurs (écran et LED de la cible)', tuple((f'player{n}', f'joueur {n}') for n in range(1, 13))),
    ('Écran de jeu', (
        ('game-bg', 'fond des cases'), ('game-score', 'scores'), ('game-headers', 'en-têtes des colonnes'), ('game-alt-headers', 'autres en-têtes'),
        ('game-player', 'ligne du joueur'), ('game-player-name', 'nom du joueur'), ('game-round', 'numéro du tour'), ('game-title1', 'titre, première couleur'),
        ('game-title2', 'titre, seconde couleur'), ('game-type', 'type de partie'), ('game-table', 'traits des tableaux'), ('game-text', 'textes'),
        ('game-option', 'options de la partie'), ('game-darts', 'nombre de fléchettes'), ('game-inactive', 'joueur en attente'), ('game-dead', 'joueur éliminé'),
        ('bg-global', 'True : pas d\'image de fond ; garder False'), ('bg-round-nb', 'fond du numéro de tour'), ('bg-round-nb-header', 'son en-tête'),
        ('bg-LOGO', 'fond du logo'), ('bg-darts-nb', 'fond du nombre de fléchettes'), ('bg-darts-nb-header', 'son en-tête'),
        ('bg-optionslist', 'fond de la liste des options'), ('bg-optionslist-header', 'son en-tête'), ('color-black', 'noir ; ne pas changer'))),
    ('Couleurs de certains jeux (garder la teinte que dit le nom)', tuple(
        (f'game-{nom}', texte) for nom, texte in (('red', 'rouge'), ('green', 'vert'), ('blue', 'bleu'), ('purple', 'violet'), ('grey', 'gris clair'),
                                                  ('grey2', 'gris foncé'), ('gold', 'or, 1er'), ('silver', 'argent, 2e'), ('bronze', 'bronze, 3e')))
     + (('suggestion-color-allplayer', 'couleur des suggestions sur la cible ; garder None'),)),
    ('Bob\'s 27', (('bob27-bg', 'fond'), ('bob27-blue', 'case bleue'), ('bob27-green', 'case verte'), ('bob27-red', 'case rouge'),
                   ('bob27-hit', 'touché'), ('bob27-miss', 'raté'), ('bob27-text', 'textes'))),
    ('Fighters', (('fighters-medic', 'soin'), ('fighters-actual-player', 'joueur en cours'), ('fighters-alive-player', 'joueur en vie'),
                  ('fighters-dead-player', 'joueur éliminé'), ('fighters-targets', 'cibles'), ('fighters-scores', 'scores'),
                  ('fighters-round', 'tour'), ('fighters-darts', 'fléchettes'))),
    ('LED de la vraie cible : ne pas changer', tuple((nom, 'segments de la cible') for nom in (
        'target-sb', 'target-db', 'target-double1', 'target-double2', 'target-triple1', 'target-triple2', 'target-simple1', 'target-simple2',
        'target-bgcolor1', 'target-bgcolor2', 'target-bgcolor3'))),
)
FORMES = (
    ('border-radius', "arrondi des cases, en pixels (0 à 40), ou 'max'"), ('button-radius', "arrondi des boutons du bas, en pixels (0 à 40), ou 'max'"),
    ('border-size', 'épaisseur de la bordure de l\'élément choisi (0 à 15)'), ('padding', 'marge entre cette bordure et le fond (0 à 15)'),
    ('font', 'police de tout le jeu, voir la liste plus bas'),
    ('journey-column-alpha', 'opacité de la colonne des étapes, en % (0 à 100)'), ('journey-glass-alpha', 'opacité du panneau des options, en % (0 à 100)'),
    ('tile-radius', "arrondi des tuiles, en % de leur hauteur (0 à 50), 'round' : un rond parfait, None : comme les menus"),
    ('tile-round-x', "tuile ronde : le rond déplacé, en % de la largeur"), ('tile-round-y', 'idem, en % de la hauteur'),
    ('tile-border-size', 'bordure des tuiles (0 à 30 ; 0 : aucune)'),
    ('tile-avatar', 'taille de l\'avatar, en % de la largeur (30 à 95)'),
    ('tile-ring-size', 'épaisseur de l\'anneau autour de l\'avatar, en % (0 à 30 ; 0 : aucun)'),
    ('tile-name', "place du nom : 'Bottom', 'Top', 'Hidden'"),
    ('tile-name-size', 'hauteur du nom, en % de la tuile (5 à 60)'),
    ('tile-name-width', 'largeur du nom, en % de la tuile (30 à 300 ; plus de 100 : il peut dépasser)'),
    ('tile-name-x', 'nom déplacé, en % de la largeur (-100 à 100)'), ('tile-name-y', 'nom déplacé, en % de la hauteur (-100 à 100)'),
    ('tile-remove', "coin du bouton qui retire le joueur : 'TopRight', 'TopLeft', 'BottomRight', 'BottomLeft'"),
    ('tile-remove-x', 'ce bouton déplacé, en % de la largeur (-100 à 100)'), ('tile-remove-y', 'idem, en % de la hauteur'),
    ('tile-remove-size', 'sa taille, en % de la largeur de la tuile (5 à 60)'))
RAPPELS = tuple(cle for cle in ColorSet['clear'] if cle.startswith(('main-sub-menu', 'parametrage-menu', 'players-menu', 'game-options-menu'))) \
    + tuple(cle for cle in ColorSet['clear'] if cle.startswith('tile-') and cle not in dict(FORMES) and cle not in dict(COULEURS[3][1]))


RECT = '''class pygame:
    """ Le peu de pygame.Rect dont les tuiles ont besoin """
    class Rect:
        def __init__(self, x, y=None, width=None, height=None):
            self.x, self.y, self.width, self.height = [int(part) for part in ((x, y, width, height) if y is not None else x)]

        def __iter__(self):
            return iter((self.x, self.y, self.width, self.height))

        right = property(lambda self: self.x + self.width)
        bottom = property(lambda self: self.y + self.height)
        centerx = property(lambda self: self.x + self.width // 2)
        centery = property(lambda self: self.y + self.height // 2)

        @property
        def center(self):
            return self.centerx, self.centery

        @center.setter
        def center(self, place):
            self.x, self.y = place[0] - self.width // 2, place[1] - self.height // 2

        def move(self, x, y=None):
            x, y = (x, y) if y is not None else x
            return pygame.Rect(self.x + x, self.y + y, self.width, self.height)'''


def moteur():
    """ Les fonctions de placement du jeu, copiées telles quelles (ni pygame, ni include) """
    def morceaux(fichier, noms):
        source = open(os.path.join(ROOT, 'include', fichier), encoding='utf-8').read()
        trouves = {}
        for noeud in ast.parse(source).body:
            nom = getattr(noeud, 'name', None) or (noeud.targets[0].id if isinstance(noeud, ast.Assign) and isinstance(noeud.targets[0], ast.Name) else
                                                   noeud.targets[0].elts[0].id if isinstance(noeud, ast.Assign) and isinstance(noeud.targets[0], ast.Tuple) else None)
            if nom in noms:
                trouves[nom] = ast.get_source_segment(source, noeud)
        manque = set(noms) - set(trouves)
        if manque:
            sys.exit(f'{fichier} : introuvable, {manque}')
        return [trouves[nom] for nom in noms]
    parts = morceaux('cmenustyle.py', ['STYLE_DEFAULTS', 'LAYOUT_DEFAULTS', 'GAP_DEFAULT', 'ANCHORS', 'SUBCELLS', 'merge', 'Units', 'round_half_up',
                                       'zones_of', 'layout', 'place_rect', 'layout_zone'])
    parts += morceaux('cmenus.py', ['as_list', 'SETTINGS_TABS', 'SETTINGS_ALWAYS', 'TAB_MARGIN', 'TAB_SHOWN', 'settings_tab'])
    # Les tuiles de « Qui joue ? » : le même code, avec un petit remplaçant de pygame.Rect
    parts += [RECT] + morceaux('cplayersscreen.py', ['TILE_COLOURS', 'TILE_SHAPES', 'TILE_NAMES', 'TILE_CORNERS', 'TILE_REFERENCE', 'TILE_RATIO',
                                                     'colour_of', 'tile_look', 'tile_layout'])
    source = open(os.path.join(ROOT, 'include', 'cplayersscreen.py'), encoding='utf-8').read()
    ecran = next(noeud for noeud in ast.parse(source).body if getattr(noeud, 'name', None) == 'PlayersScreen')
    grille = next(noeud for noeud in ecran.body if getattr(noeud, 'name', None) == 'layout')
    parts.append(textwrap.dedent('    ' + ast.get_source_segment(source, grille)).replace('def layout(self, ', 'def tiles_grid('))
    return ('"""\nPlacement des boutons : code de RaspyDarts (include/cmenustyle.py, include/cmenus.py), copié par\n'
            'docs/generer_kit_theme.py. Ne pas modifier.\n"""\nimport math\n\n\n' + '\n\n\n'.join(parts) + '\n')


def jeux():
    trouves = {}
    for categorie in ('classic', 'fun', 'sport'):
        noms = sorted(nom[:-3] for nom in os.listdir(os.path.join(ROOT, 'games', categorie)) if nom.endswith('.py') and not nom.startswith('_'))
        trouves[categorie] = [nom for nom in noms if cmenus.game_category(nom)]
    return trouves


def donnees(liste_jeux):
    decrits = {cle for _, lignes in COULEURS for cle, _ in lignes}
    connus = decrits | set(dict(FORMES)) | set(RAPPELS)
    oublies = set(ColorSet['clear']) - connus
    if oublies:
        sys.exit(f'Réglages du jeu à décrire dans COULEURS ou FORMES : {sorted(oublies)}')
    defauts = yaml.safe_load(open(os.path.join(ROOT, 'menus', 'defaults.yaml'), encoding='utf-8'))
    francais = gettext.translation('pydarts', os.path.join(ROOT, 'locales'), languages=['fr_FR'])
    menus = {nom: defauts['menus'][nom] for nom in ('main', 'miscellaneous', 'settings')}
    cles = {str(b.get('text') or b['id']) for menu in menus.values() for b in menu['buttons']} | {onglet for onglet, _ in cmenus.SETTINGS_TABS}
    images = [os.path.relpath(os.path.join(racine, nom), SOMBRE).replace(os.sep, '/')
              for racine, _, noms in os.walk(os.path.join(SOMBRE, 'images')) for nom in noms]
    return {
        'reglages': {cle: {'type': 'couleur' if cle in decrits and cle != 'bg-global' else 'autre'} for cle in sorted(connus)},
        'couleurs_par_defaut': ColorSet['clear'], 'menus': menus, 'styles': defauts['styles'],
        'actions': sorted(cmenus.ACTIONS), 'jeux': sorted(nom for noms in liste_jeux.values() for nom in noms),
        'textes': {cle: francais.gettext(cle) for cle in sorted(cles)}, 'police_apercu': POLICE,
        'polices': sorted(nom for nom in os.listdir(os.path.join(ROOT, 'fonts')) if nom.lower().endswith(('.ttf', '.otf'))) + [POLICE],
        'animations': {'scenes': list(ceffects.SCENES), 'effets': list(ceffects.EFFECTS), 'couleurs': {**ceffects.COLORS, 'auto': ceffects.SCENE_COLOR},
                       'quantites': list(ceffects.AMOUNTS), 'vitesses': list(ceffects.SPEEDS)},
        'images_de_sombre': sorted(images)}


def reference(infos, liste_jeux):
    lignes = ['# Référence des réglages d\'un thème RaspyDarts', '',
              'Fabriquée depuis le code du jeu : un réglage absent d\'ici n\'existe pas.', '',
              '## 1. Couleurs : `other/Colorset.cfg`', '',
              'Première ligne : `[Colorset]`. Une couleur s\'écrit `nom: (rouge, vert, bleu)`, de 0 à 255. `(0, 0, 0, 0)` : transparent. '
              '`None` : valeur calculée par le jeu, là où c\'est indiqué. Un texte est entre apostrophes. `#` commence un commentaire.', '',
              'Les captures `captures/reperes-…` montrent où servent les principales couleurs. Pour le contraste, voir le contrôle de '
              '`outils/verifier.py`, qui connaît les couples texte / fond du jeu.', '']
    for groupe, couleurs in COULEURS:
        lignes += [f'### {groupe}', '', '| Réglage | Rôle |', '|---|---|'] + [f'| `{cle}` | {role} |' for cle, role in couleurs] + ['']
    lignes += ['Une ligne `journey-…` ou `tile-…` absente : le jeu calcule la couleur d\'après celles des menus. C\'est souvent très bien.', '',
               '### Formes et police', '', '| Réglage | Rôle |', '|---|---|'] + [f'| `{cle}` | {role} |' for cle, role in FORMES]
    lignes += ['', 'Polices : ' + ', '.join(f'`{nom}`' for nom in infos['polices']) + '.', '',
               f'Seule `{POLICE}` est fournie dans le kit ; avec une autre, l\'aperçu garde celle-ci. Éviter les polices fantaisie : '
               'elles n\'ont pas toujours les accents.', '',
               'Les autres réglages présents dans `Colorset.cfg` (raccourcis, alignements des textes) : les laisser comme ils sont.', '']
    animations = '\n'.join(f'- `{cle}` : ' + ', '.join(f'`{nom}`' for nom in infos['animations'][liste] if nom != 'none') + suite for cle, liste, suite in (
        ('scene', 'scenes', '.'), ('effect', 'effets', '.'), ('scene-color`, `effect-color', 'couleurs', ", ou `'30,120,200'`."),
        ('effect-amount', 'quantites', '.'), ('effect-speed', 'vitesses', '.')))
    lignes += [open(os.path.join(KIT, 'outils', 'reference-menus.md'), encoding='utf-8').read().strip().replace('@ANIMATIONS@', animations),
               '', '## 6. Listes', '', '### Boutons du menu principal', '',
               'Tous doivent être dans `buttons:` (caché : `visible: false`). Garder leur `id`.', '',
               '| id | action | Texte français | Remarque |', '|---|---|---|---|']
    notes = {'local': 'indispensable', 'miscellaneous': 'indispensable : ouvre Paramètres', 'shutdown': 'indispensable ; garder `confirm: realy-stop`',
             'infos': 'caché par défaut', 'restart': 'caché par défaut'}
    for bouton in infos['menus']['main']['buttons']:
        texte = infos['textes'].get(str(bouton.get('text')), '')
        lignes.append(f"| `{bouton['id']}` | `{bouton['action']}` | {texte} | {notes.get(bouton['id'], '')} |")
    lignes += ['', '### Jeux (`action: \'game:Nom\'`)', '']
    lignes += [f"- {nom} : " + ', '.join(f'`{jeu}`' for jeu in liste_jeux[cle])
               for cle, nom in (('classic', 'Classiques'), ('fun', 'Fun'), ('sport', 'Sports'))]
    lignes += ['', 'Le nom affiché s\'écrit dans `text` : `text: High Score`. Un bouton de jeu a un `id` à lui (`jeu1`, `jeu2`…).', '',
               '### Boutons fournis par le jeu', '',
               '- Paramètres (`miscellaneous`) : ' + ', '.join(infos['textes'][str(b['text'])] for b in infos['menus']['miscellaneous']['buttons']) + '.',
               '- Paramétrage matériel (`settings`) : ' + ', '.join(infos['textes'][str(b['text'])] for b in infos['menus']['settings']['buttons']) + '.', '']
    return '\n'.join(lignes)


def pictogramme(chemin, repere):
    """
    Le dessin d'une icône de « sombre » sans son cadre : blanc et rouge sur du transparent (les gris : du
    blanc transparent). repere : les pixels du petit trait rouge que le cadre ajoute à certaines icônes
    """
    pixels = lire_icone(chemin)
    if repere is not None and rouges(pixels)[repere].mean() > 0.95:
        # Le trait retiré : chaque colonne reprend ce qui est juste au-dessus et juste au-dessous
        large = numpy.asarray(Image.fromarray((repere * 255).astype('uint8')).filter(ImageFilter.MaxFilter(7))) > 0
        for x in numpy.where(large.any(axis=0))[0]:
            lignes = numpy.where(large[:, x])[0]
            haut, bas = lignes[0], lignes[-1]
            milieu = (haut + bas) // 2
            pixels[haut:milieu + 1, x] = pixels[haut - 1, x]
            pixels[milieu + 1:bas + 1, x] = pixels[bas + 1, x]
    alpha = numpy.clip(((pixels - (29, 30, 34)).max(axis=2) - 6) / 202, 0, 1)
    alpha[alpha < 0.09] = 0
    rouge = numpy.clip((pixels[..., 0] - pixels[..., 1:].mean(axis=2)) / numpy.maximum(1, alpha * 220), 0, 1)
    sortie = numpy.zeros(pixels.shape[:2] + (4,))
    for canal, valeur in enumerate((230, 20, 45)):
        sortie[..., canal] = 255 * (1 - rouge) + valeur * rouge
    sortie[..., 3] = alpha * 255
    return Image.fromarray(sortie.round().astype('uint8'))


def lire_icone(chemin):
    image = Image.open(chemin).convert('RGBA')
    if image.size != (858, 798):
        image = image.resize((858, 798), Image.LANCZOS)
    return numpy.asarray(image).astype(float)[95:555, 203:663, :3]


def rouges(pixels):
    return (pixels[..., 0] > 180) & (pixels[..., 1] < 80) & (pixels[..., 2] < 90)


def images_de_depart(kit):
    """ Les images de « Quel type de jeu ? », les icônes des jeux, leurs pictogrammes, et une planche """
    images, depart = os.path.join(SOMBRE, 'images'), os.path.join(kit, 'images-de-depart')
    os.makedirs(os.path.join(depart, 'pictogrammes'))
    shutil.copytree(os.path.join(images, 'logos_menu'), os.path.join(depart, 'images', 'logos_menu'))
    for nom in ('classic', 'fun', 'sport', 'favoris'):
        shutil.copy(os.path.join(images, f'type_{nom}.jpg'), os.path.join(depart, 'images'))
    icones = [os.path.join(racine, nom) for racine, _, noms in os.walk(os.path.join(images, 'logos_menu')) for nom in noms if nom.endswith('.png')]
    icones.sort(key=lambda chemin: (os.path.basename(os.path.dirname(chemin)) != 'logos_menu', os.path.basename(chemin)))
    repere = rouges(lire_icone(os.path.join(images, 'logos_menu', 'menu_fun', 'fun.png')))
    lignes, colonnes = numpy.indices(repere.shape)
    repere &= (lignes > 380) & (colonnes > 315)
    planche = Image.new('RGB', (12 * 160 + 10, -(-len(icones) // 12) * 200 + 10), (70, 74, 84))
    crayon = ImageDraw.Draw(planche)
    police = ImageFont.truetype(os.path.join(SOMBRE, 'font', POLICE), 17)
    for rang, chemin in enumerate(icones):
        nom = os.path.basename(chemin)
        pictogramme(chemin, repere).save(os.path.join(depart, 'pictogrammes', nom), optimize=True)
        vignette = Image.open(chemin).convert('RGBA')
        vignette.thumbnail((150, 150))
        x, y = 10 + rang % 12 * 160, 10 + rang // 12 * 200
        planche.paste(vignette, (x, y), vignette)
        crayon.text((x + 72, y + 160), nom, font=police, fill=(255, 255, 255), anchor='mm')
    planche.save(os.path.join(kit, 'captures', '11-icones-des-jeux.jpg'), quality=88)


def ecrire(chemin, texte):
    with open(os.path.join(KIT, chemin), 'w', encoding='utf-8', newline='\n') as fichier:
        fichier.write(texte)


def controler(kit):
    """ Le thème de départ avec chacune des trois dispositions, sans erreur ni point à regarder """
    depart = os.path.join(kit, 'theme-depart', 'mon_theme')
    texte = open(os.path.join(depart, 'menu', 'menus.yaml'), encoding='utf-8').read()
    debut, fin = texte.index('  # Disposition A'), texte.index('  # Paramètres : le jeu')
    taches = []
    with tempfile.TemporaryDirectory() as travail:
        for nom in sorted(os.listdir(os.path.join(kit, 'dispositions'))):
            dossier = os.path.join(travail, nom[0], 'essai')
            shutil.copytree(depart, dossier)
            menu = open(os.path.join(kit, 'dispositions', nom), encoding='utf-8').read()
            with open(os.path.join(dossier, 'menu', 'menus.yaml'), 'w', encoding='utf-8') as fichier:
                fichier.write(texte[:debut] + menu + '\n' + texte[fin:])
            taches.append((nom, subprocess.Popen([sys.executable, '-X', 'utf8', '-B', os.path.join(kit, 'outils', 'verifier.py'), dossier],
                                                 cwd=os.path.dirname(dossier), stdout=subprocess.PIPE, text=True, encoding='utf-8')))
        rates = []
        for nom, tache in taches:
            sortie = tache.communicate()[0]
            print(nom, ':', sortie.strip().splitlines()[-1] if sortie.strip() else 'rien')
            if tache.returncode or 'ATTENTION' in sortie:
                rates.append(sortie)
    if rates:
        sys.exit('\n'.join(rates))


def traduire(kit, langue):
    """ LISEZMOI.md et PROMPT.md du kit dans cette langue ; les libellés du jeu y sont ceux de ses traductions """
    locale, nom = LANGUES[langue]
    jeu = gettext.translation('pydarts', os.path.join(ROOT, 'locales'), languages=[locale]).gettext
    lire = lambda *chemin: open(os.path.join(KIT, *chemin), encoding='utf-8').read()  # noqa: E731
    prompt, lisezmoi, fichier = lire('PROMPT.md'), lire('LISEZMOI.md'), 'LISEZMOI.md'
    envies, consignes = prompt.split('\n---\n')
    lignes = envies.count('\n- ')
    if langue != 'fr':
        envies, lisezmoi, fichier = lire('langues', langue, 'envies.md'), lire('langues', langue, 'README.md'), 'README.md'
        titre = envies.split('\n## ')[1].split(' (')[0]
        debut = "réponds en français."
        if consignes.count(debut) != 1:
            sys.exit(f'PROMPT.md : « {debut} » introuvable')
        consignes = consignes.replace(debut, f'réponds en {nom}. « {jeu("journey-who")} » y est l\'écran « Qui joue ? », '
                                             f'« {jeu("journey-type")} » l\'écran « Quel type de jeu ? ».').replace('Mes envies', titre)
        if titre not in lisezmoi:
            sys.exit(f'{langue} : « {titre} » absent du README')
    manque = [cle for cle in LIBELLES if jeu(cle) not in lisezmoi] + [cle for cle in ('journey-who', 'journey-type') if jeu(cle) not in envies]
    if manque or envies.count('\n- ') != lignes:
        sys.exit(f'{langue} : libellés du jeu absents {manque}, ou « Mes envies » sans ses {lignes} lignes')
    for nom_fichier, texte in ((fichier, lisezmoi.replace('@VERSION@', VERSION_MINIMALE)), ('PROMPT.md', envies + '\n---\n' + consignes)):
        with open(os.path.join(kit, nom_fichier), 'w', encoding='utf-8', newline='\n') as sortie:
            sortie.write(texte)
    return fichier


def main():
    liste_jeux = jeux()
    infos = donnees(liste_jeux)
    ecrire('outils/moteur.py', moteur())
    ecrire('outils/donnees.json', json.dumps(infos, ensure_ascii=False, indent=1) + '\n')
    ecrire('REFERENCE.md', reference(infos, liste_jeux))
    shutil.copyfile(os.path.join(SOMBRE, 'font', POLICE), os.path.join(KIT, 'outils', POLICE))
    sorties = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
    os.makedirs(sorties, exist_ok=True)
    with tempfile.TemporaryDirectory() as travail:
        kit = os.path.join(travail, 'raspydarts-kit-theme-ia')
        shutil.copytree(KIT, kit, ignore=shutil.ignore_patterns('__pycache__', 'apercu', 'reference-menus.md', 'langues', 'LISEZMOI.md'))
        images_de_depart(kit)
        controler(kit)
        for langue in LANGUES:
            lisezmoi = traduire(kit, langue)
            sortie = os.path.join(sorties, f'raspydarts-kit-theme-ia-{langue}.zip')
            with zipfile.ZipFile(sortie, 'w', zipfile.ZIP_DEFLATED) as archive:
                for racine, dossiers, noms in os.walk(kit):
                    dossiers[:] = sorted(nom for nom in dossiers if nom != '__pycache__')
                    for nom in sorted(noms):
                        chemin = os.path.join(racine, nom)
                        archive.write(chemin, os.path.relpath(chemin, travail))
            os.remove(os.path.join(kit, lisezmoi))
            print(f'{sortie} : {os.path.getsize(sortie) / 1e6:.1f} Mo')


if __name__ == '__main__':
    main()
