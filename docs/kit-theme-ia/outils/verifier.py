"""
Contrôle d'un thème RaspyDarts, aperçu de ses menus, et zip prêt à importer sur la borne.

    python outils/verifier.py <dossier du thème>            contrôle et aperçus (dossier apercu/)
    python outils/verifier.py <dossier du thème> --zip      en plus : <nom du thème>.zip (si aucune erreur)

Python 3.8 ou plus, avec PyYAML et Pillow. Les places des boutons sont calculées par le code du jeu
(moteur.py) : elles sont exactes. Le dessin (polices, arrondis) est une approximation.
Sortie : ERREUR (à corriger), ATTENTION (à regarder). Code de retour 1 s'il reste une erreur.
"""
import ast
import configparser
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile

import yaml

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import moteur  # noqa: E402

# Les images d'origine (celles que le thème ne refait pas) : fournies avec le kit
DEPART = os.path.join(os.path.dirname(ICI), 'images-de-depart')
DONNEES = json.load(open(os.path.join(ICI, 'donnees.json'), encoding='utf-8'))
ECRANS = ((1920, 1080), (1024, 600))
LANGUES = ('fr', 'en', 'de', 'es', 'it', 'nl')
ETATS = ('selected', 'disabled', 'pressed')
CLES_FICHIER = {'version', 'resolution', 'start', 'defaults', 'styles', 'navigation', 'encoder', 'virtual_keyboard', 'menus', 'tabs'}
SONS = ('.mp3', '.ogg', '.wav', '.flac')
CLES_ONGLETS = {'shape', 'shadow', 'background', 'selected'}
CLES_STYLE = {'shape', 'radius', 'background', 'border', 'shadow', 'text', 'icon', 'scale', 'color', *ETATS}
CLES_MENU = {'title', 'subtitle', 'background', 'layout', 'style', 'columns', 'area', 'button_size', 'gap', 'align', 'overflow',
             'zones', 'buttons', 'button_changes', 'removed', 'shortcuts', 'show_version', 'info', 'remember', 'carousel'}
CLES_CARROUSEL = {'orientation', 'width', 'height', 'side_size', 'side_opacity', 'animation', 'dots', 'card'}
# Hors de la roue d'un carrousel sans « carousel: true » (include/ccarousel.py du jeu)
HORS_CARROUSEL = ('back', 'update', 'reset', 'restart', 'desktop', 'shutdown', 'infos', 'activity', 'online_players')
CLES_BOUTON = CLES_STYLE | {'id', 'action', 'shortcut', 'exhibition', 'visible', 'confirm', 'place', 'footer', 'logo', 'requires',
                            'dmd', 'order', 'space_before', 'space_left', 'span', 'cell', 'zone', 'style', 'carousel'}
# Couleurs écrites l'une sur l'autre par le jeu : (texte, fond, contraste conseillé)
PAIRES = (('menu-text', 'menu-header', 4.5), ('menu-text-black', 'menu-buttons', 4.5), ('menu-text-white', 'menu-selected', 4.5),
          ('description-text', 'description-bg', 4.5), ('description-game', 'description-bg', 3), ('message-text', 'message-bg', 4.5),
          ('game-player-name', 'game-player', 3), ('game-score', 'game-player', 3), ('game-text', 'game-bg', 4.5),
          ('game-title2', 'game-title1', 3), ('game-round', 'bg-round-nb', 3), ('game-darts', 'bg-darts-nb', 3),
          ('menu-text-black', 'menu-ok', 3), ('menu-text-black', 'menu-ko', 3), ('menu-warning', 'menu-item-black', 3),
          ('menu-ok', 'menu-header', 3), ('menu-ko', 'menu-header', 3), ('journey-accent', 'journey-veil', 3))
IMAGES = ('.png', '.jpg', '.jpeg')
TYPES = ('classic', 'fun', 'sport', 'favoris')
# Les réglages des tuiles de « Qui joue ? » : (le moins, le plus)
BORNES = {'tile-round-x': (-100, 100), 'tile-round-y': (-100, 100), 'tile-border-size': (0, 30), 'tile-avatar': (30, 95),
          'tile-ring-size': (0, 30), 'tile-name-size': (5, 60), 'tile-name-width': (30, 300), 'tile-name-x': (-100, 100),
          'tile-name-y': (-100, 100), 'tile-remove-x': (-100, 100), 'tile-remove-y': (-100, 100), 'tile-remove-size': (5, 60)}
erreurs, attentions = [], []
illisibles = {}


def erreur(texte):
    if texte not in erreurs:
        erreurs.append(texte)


def voir_carrousel(nom, menu, boutons):
    """ Un menu en carrousel : ses réglages ; les boutons hors de la roue qui ont une place, contrôlés comme les autres """
    reglages = menu.get('carousel') or {}
    if not isinstance(reglages, dict):
        erreur(f'menu {nom} : carousel doit être un bloc de réglages')
        return []
    for cle in set(reglages) - CLES_CARROUSEL:
        erreur(f'menu {nom} > carousel : réglage inconnu « {cle} »')
    if reglages.get('orientation', 'horizontal') not in ('horizontal', 'vertical'):
        erreur(f'menu {nom} > carousel : orientation horizontal ou vertical')
    for cle in ('width', 'height', 'side_size', 'side_opacity'):
        valeur = reglages.get(cle, 0.5)
        if isinstance(valeur, bool) or not isinstance(valeur, (int, float)) or not 0.05 <= valeur <= 1:
            erreur(f'menu {nom} > carousel : {cle} entre 0.05 et 1')
    for cle in ('animation', 'dots'):
        if cle in reglages and not isinstance(reglages[cle], bool):
            erreur(f'menu {nom} > carousel : {cle} true ou false')
    if not any(b.get('carousel', str(b.get('action')) not in HORS_CARROUSEL) for b in boutons):
        erreur(f'menu {nom} : aucun bouton dans le carrousel')
    attention(f"menu {nom} : carrousel, ses cartes ne sont pas dans l'aperçu ; les regarder sur la borne")
    return [b for b in boutons if not b.get('carousel', str(b.get('action')) not in HORS_CARROUSEL) and b.get('place')]


def illisible(ou, etat, encre, fond):
    """ Un texte illisible : dit une fois par couple de couleurs, avec les boutons concernés """
    illisibles.setdefault((etat or 'normal', tuple(encre[:3]), tuple(fond[:3])), []).append(ou.replace('menu ', ''))


def attention(texte):
    if texte not in attentions:
        attentions.append(texte)


# ------------------------------------------------------------------ couleurs
def lire_couleurs(dossier):
    """ Colorset.cfg, puis Colorset_perso.cfg par-dessus, comme le jeu """
    couleurs = {cle: tuple(v) if isinstance(v, list) else v for cle, v in DONNEES['couleurs_par_defaut'].items()}
    for nom in ('Colorset.cfg', 'Colorset_perso.cfg'):
        chemin = os.path.join(dossier, 'other', nom)
        if not os.path.isfile(chemin):
            erreur(f'other/{nom} manque')
            continue
        lecteur = configparser.ConfigParser(inline_comment_prefixes='#', interpolation=None)
        lecteur.optionxform = str
        try:
            lecteur.read(chemin, encoding='utf-8')
        except (configparser.Error, UnicodeDecodeError) as probleme:
            erreur(f'other/{nom} illisible : {probleme}')
            continue
        if not lecteur.has_section('Colorset'):
            erreur(f'other/{nom} : la première ligne doit être [Colorset]')
            continue
        for cle, texte in lecteur['Colorset'].items():
            modele = DONNEES['reglages'].get(cle)
            if modele is None:
                erreur(f'other/{nom} : réglage inconnu « {cle} »')
                continue
            try:
                valeur = ast.literal_eval(texte)
            except (ValueError, SyntaxError):
                erreur(f'other/{nom} : {cle} mal écrit ({texte}) ; une couleur s\'écrit (30, 48, 78)')
                continue
            if modele['type'] == 'couleur' and valeur is not None and valeur is not False:
                if not (isinstance(valeur, tuple) and len(valeur) in (3, 4)
                        and all(isinstance(part, int) and 0 <= part <= 255 for part in valeur)):
                    erreur(f'other/{nom} : {cle} doit être une couleur (rouge, vert, bleu) de 0 à 255, pas {texte}')
                    continue
            bornes = BORNES.get(cle)
            if bornes and not (isinstance(valeur, int) and bornes[0] <= valeur <= bornes[1]):
                erreur(f'other/{nom} : {cle} doit être un nombre entier de {bornes[0]} à {bornes[1]}, pas {texte}')
                continue
            if cle == 'tile-radius' and valeur not in (None, 'round') and not (isinstance(valeur, int) and 0 <= valeur <= 50):
                erreur(f"other/{nom} : tile-radius doit être None, 'round' ou un nombre de 0 à 50, pas {texte}")
                continue
            for reglage, choix in (('tile-name', moteur.TILE_NAMES), ('tile-remove', moteur.TILE_CORNERS)):
                if cle == reglage and valeur not in choix:
                    erreur(f'other/{nom} : {cle} doit être un de {choix}, pas {texte}')
            couleurs[cle] = valeur
    return couleurs


def couleur(valeur, couleurs, ou=''):
    """ Une couleur de menus.yaml : (r, g, b) ou (r, g, b, a), None si aucune """
    if valeur is None or valeur is False:
        return None
    if isinstance(valeur, (list, tuple)):
        return tuple(int(part) for part in valeur)
    texte = str(valeur).strip()
    if texte.lower() == 'transparent':
        return (0, 0, 0, 0)
    if texte.startswith('#'):
        if re.fullmatch(r'#([0-9a-fA-F]{6}|[0-9a-fA-F]{8})', texte):
            return tuple(int(texte[i:i + 2], 16) for i in range(1, len(texte), 2))
        erreur(f"{ou} : couleur « {texte} » mal écrite ('#RRGGBB' ou '#RRGGBBAA')")
        return None
    nom, _, facteur = texte.partition('*')
    trouve = couleurs.get(nom.strip())
    if nom.strip() not in couleurs or not (trouve is None or isinstance(trouve, tuple)):
        if ou:
            erreur(f'{ou} : couleur « {texte} » inconnue')
        return None
    if trouve and facteur:
        try:
            return tuple(int(min(255, part * float(facteur))) for part in trouve[:3])
        except ValueError:
            erreur(f'{ou} : « {texte} » mal écrit')
    return trouve


def contraste(une, deux):
    def clarte(rvb):
        parts = [part / 255 for part in rvb[:3]]
        parts = [part / 12.92 if part <= 0.03928 else ((part + 0.055) / 1.055) ** 2.4 for part in parts]
        return 0.2126 * parts[0] + 0.7152 * parts[1] + 0.0722 * parts[2]
    haut, bas = sorted((clarte(une), clarte(deux)), reverse=True)
    return (haut + 0.05) / (bas + 0.05)


def pleine(valeur):
    return isinstance(valeur, tuple) and (len(valeur) == 3 or valeur[3] == 255)


# ------------------------------------------------------------------ menus.yaml
def bloc_fond(bloc):
    if isinstance(bloc, str):
        image = '/' in bloc or bloc.lower().endswith(('.png', '.jpg', '.jpeg'))
        return {'image': bloc} if image else {'color': bloc}
    return bloc if isinstance(bloc, dict) else {}


def fichier_image(chemin, dossier):
    """ Le fichier d'une image nommée par un réglage : dans le thème, sinon dans les images de départ ; None """
    for racine in (dossier, DEPART):
        essai = os.path.join(racine, str(chemin))
        if chemin and os.path.isfile(essai):
            return essai
    return None


def voir_image(chemin, dossier, ou):
    if not chemin:
        return
    if not str(chemin).lower().endswith(IMAGES):
        erreur(f'{ou} : image « {chemin} » : PNG ou JPG seulement')
    elif not os.path.isfile(os.path.join(dossier, str(chemin))) and str(chemin) not in DONNEES['images_de_sombre']:
        erreur(f'{ou} : image « {chemin} » absente du thème (chemin depuis le dossier du thème : images/...)')


def voir_anime(fond, dossier, ou):
    """ background: {animated: {...}} : le fond animé des menus """
    anime = fond.get('animated') if isinstance(fond, dict) else None
    if anime is None:
        return
    permis = DONNEES['animations']
    if not isinstance(anime, dict) or anime.get('type') not in ('none', 'video', 'scene', 'effect', 'scene-effect'):
        erreur(f'{ou} : animated > type : none, video, scene, effect ou scene-effect')
        return
    for cle, valeur in anime.items():
        choix = {'scene': permis['scenes'], 'effect': permis['effets'], 'effect-amount': permis['quantites'],
                 'effect-speed': permis['vitesses'], 'rate': ['auto', '30', '20', '15', '10']}.get(cle)
        if cle not in ('type', 'video', 'rate', 'scene', 'scene-color', 'effect', 'effect-color', 'effect-amount', 'effect-speed'):
            erreur(f'{ou} : animated > réglage inconnu « {cle} »')
        elif choix and str(valeur) not in choix:
            erreur(f'{ou} : animated > {cle} : un de {", ".join(choix)}, pas « {valeur} »')
        elif cle in ('scene-color', 'effect-color') and str(valeur) not in permis['couleurs'] \
                and not re.fullmatch(r'\d{1,3}, ?\d{1,3}, ?\d{1,3}', str(valeur)):
            erreur(f"{ou} : animated > {cle} : un de {', '.join(permis['couleurs'])}, ou '30,120,200'")
    if anime['type'] != 'video':
        return
    chemin = os.path.join(dossier, str(anime.get('video') or ''))
    if not str(anime.get('video') or '').lower().endswith('.mp4') or not os.path.isfile(chemin):
        erreur(f"{ou} : vidéo « {anime.get('video')} » absente du thème (un fichier .mp4 dans images/background/)")
        return
    if os.path.getsize(chemin) > 20e6:
        attention(f'{ou} : vidéo de {os.path.getsize(chemin) / 1e6:.0f} Mo, plus lourde que nécessaire (960 x 540 suffit)')
    if shutil.which('ffprobe'):
        lu = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', chemin],
                            capture_output=True, text=True, check=False).stdout.strip()
        if re.fullmatch(r'[\d.]+', lu) and float(lu) > 30:
            erreur(f'{ou} : vidéo de {float(lu):.0f} s ; le jeu ne garde que 30 s, la boucle se verrait')


def voir_musique(defauts, menus, dossier):
    """ defaults: {music: ...} et les musiques de sounds/menu_music : ce qui s'entend dans les menus """
    choix, ici = defauts.get('music'), os.path.join(dossier, 'sounds', 'menu_music')
    trouves = [nom for nom in sorted(os.listdir(ici)) if not nom.startswith('.')] if os.path.isdir(ici) else []
    musiques = [nom for nom in trouves if nom.lower().endswith(SONS) and os.path.isfile(os.path.join(ici, nom))]
    for nom in set(trouves) - set(musiques):
        erreur(f'sounds/menu_music/{nom} : MP3, OGG, WAV ou FLAC seulement, sans sous-dossier')
    for nom in musiques:
        if os.path.getsize(os.path.join(ici, nom)) < 10000:
            erreur(f'sounds/menu_music/{nom} : fichier vide ou factice')
    poids = sum(os.path.getsize(os.path.join(ici, nom)) for nom in musiques) / 1e6
    if poids > 30:
        attention(f'sounds/menu_music : {poids:.0f} Mo de musiques, le zip doit rester sous 50 Mo (MP3 ou OGG, moins de morceaux)')
    if choix is None:
        return
    if choix not in ('none', 'theme', 'video', 'both'):
        erreur(f'defaults > music : none, theme, video ou both, pas « {choix} »')
        return
    if choix in ('theme', 'both') and not musiques:
        erreur(f'defaults > music : {choix}, mais aucune musique dans sounds/menu_music/')
    if choix in ('none', 'video') and musiques:
        attention(f'defaults > music : {choix}, les musiques de sounds/menu_music/ ne seront pas jouées')
    if choix in ('video', 'both'):
        fonds = [(bloc or {}).get('background') for bloc in (defauts, *menus.values())]
        animes = [fond.get('animated') for fond in fonds if isinstance(fond, dict)]
        videos = {os.path.join(dossier, str(anime.get('video'))) for anime in animes if isinstance(anime, dict) and anime.get('type') == 'video'}
        if not videos:
            erreur(f'defaults > music : {choix}, mais aucun fond des menus en vidéo (animated > type: video)')
        elif shutil.which('ffprobe') and not any('audio' in subprocess.run(
                ['ffprobe', '-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=codec_type', '-of', 'csv=p=0', video],
                capture_output=True, text=True, check=False).stdout for video in videos):
            erreur(f"defaults > music : {choix}, mais la vidéo de fond n'a pas de piste son")


def voir_images(dossier, contenu):
    """ Les images du thème : noms attendus par le jeu, tailles, transparence, poids """
    racine = os.path.join(dossier, 'images')
    trouvees = [os.path.relpath(os.path.join(ici, nom), dossier).replace(os.sep, '/')
                for ici, _dossiers, noms in os.walk(racine) for nom in noms]
    nommees = json.dumps(contenu, ensure_ascii=False)
    icones = 0
    try:
        from PIL import Image
    except ImportError:
        Image = None
    for chemin in sorted(trouvees):
        nom, plein = os.path.basename(chemin), os.path.join(dossier, chemin)
        connue = chemin in DONNEES['images_de_sombre'] or chemin == 'images/background/background.png'
        if chemin.startswith('images/logos_menu/') and not connue:
            erreur(f'{chemin} : ce nom ne correspond à aucune icône du jeu ; garder exactement les noms de images-de-depart/images/logos_menu '
                   f'(majuscules, tirets, .png)')
            continue
        if re.match(r'images/type_', chemin) and not connue:
            erreur(f'{chemin} : les images de « Quel type de jeu ? » s\'appellent ' + ', '.join(f'type_{nom}.jpg' for nom in TYPES))
            continue
        if not connue and chemin not in nommees:
            attention(f'{chemin} : cette image ne sert nulle part')
        if not nom.lower().endswith(IMAGES) or Image is None:
            continue
        try:
            image = Image.open(plein)
            large, haut = image.size
            trous = 'A' in image.getbands() and image.getchannel('A').getextrema()[0] < 255
        except OSError as probleme:
            erreur(f'{chemin} illisible : {probleme}')
            continue
        if (image.format == 'PNG') != nom.lower().endswith('.png'):
            erreur(f'{chemin} : le contenu est en {image.format}, pas ce que dit son nom ; le convertir')
        if max(large, haut) > 2000:
            attention(f'{chemin} : {large} x {haut}, trop grande pour un Raspberry Pi ; 1920 au plus')
        if os.path.getsize(plein) > (3e6 if chemin.startswith('images/background/') else 1.5e6):
            attention(f'{chemin} : {os.path.getsize(plein) / 1e6:.1f} Mo, à alléger')
        if chemin.startswith('images/logos_menu/'):
            icones += 1
            if not trous:
                attention(f'{chemin} : aucun pixel transparent, ses coins se verront sur le fond')
            if not 0.8 <= large / haut <= 1.25 or min(large, haut) < 400:
                attention(f'{chemin} : {large} x {haut} ; une icône est presque carrée, 800 x 800 environ')
        elif chemin.startswith('images/type_') and (not 1.2 <= large / haut <= 1.5 or haut < 900):
            attention(f'{chemin} : {large} x {haut} ; 1448 x 1086 conseillé (rapport 4/3)')
    toutes = [chemin for chemin in DONNEES['images_de_sombre'] if chemin.startswith('images/logos_menu/')]
    if 0 < icones < len(toutes):
        attention(f'{icones} icônes de jeux refaites sur {len(toutes)} : les autres garderont l\'ancien style (outils/icones.py les fait toutes)')


def voir_style(style, couleurs, dossier, ou):
    if not isinstance(style, dict):
        erreur(f'{ou} : un style est un bloc de réglages')
        return
    for cle in style:
        if cle not in CLES_STYLE and not ou.startswith('bouton'):
            erreur(f'{ou} : réglage inconnu « {cle} »')
    if style.get('shape') not in (None, 'rounded', 'rectangle', 'pill', 'none'):
        erreur(f"{ou} : shape « {style['shape']} » inconnue")
    fond = bloc_fond(style.get('background'))
    couleur(fond.get('color'), couleurs, ou)
    voir_image(fond.get('image'), dossier, ou)
    if fond.get('fit') not in (None, 'stretch', 'cover', 'contain', 'center', 'tile', 'slice'):
        erreur(f"{ou} : fit « {fond['fit']} » inconnu")
    if isinstance(style.get('border'), dict):
        couleur(style['border'].get('color'), couleurs, ou)
    if isinstance(style.get('text'), dict):
        couleur(style['text'].get('color'), couleurs, ou)
        boite = style['text'].get('box')
        if boite is not None and not (isinstance(boite, list) and len(boite) == 4 and all(isinstance(part, (int, float)) for part in boite)
                                      and boite[0] + boite[2] <= 1.001 and boite[1] + boite[3] <= 1.001):
            erreur(f"{ou} : text > box : [gauche, haut, largeur, hauteur], en parts de l'image, sans en sortir")
        police = style['text'].get('font')
        if police and police not in DONNEES['polices'] and not os.path.isfile(os.path.join(dossier, 'font', str(police))):
            erreur(f'{ou} : police « {police} » inconnue')
    for etat in ETATS:
        if isinstance(style.get(etat), dict):
            voir_style(style[etat], couleurs, dossier, f'{ou}, état {etat}')


def lire_menus(dossier):
    chemin = os.path.join(dossier, 'menu', 'menus.yaml')
    if not os.path.isfile(chemin):
        erreur('menu/menus.yaml manque')
        return {}
    try:
        contenu = yaml.safe_load(open(chemin, encoding='utf-8'))
    except (yaml.YAMLError, UnicodeDecodeError) as probleme:
        erreur(f'menu/menus.yaml illisible : {probleme}')
        return {}
    if not isinstance(contenu, dict) or not isinstance(contenu.get('menus') or {}, dict):
        erreur('menu/menus.yaml : ce n\'est pas une description de menus')
        return {}
    return contenu


def boutons_du_menu(nom, menu):
    """ Les boutons d'un menu : ceux du thème, sinon ceux du jeu """
    du_jeu = DONNEES['menus'].get(nom, {}).get('buttons') or []
    if not isinstance(menu.get('buttons'), list):
        changes = menu.get('button_changes') or {}
        for ident in set(changes) - {bouton['id'] for bouton in du_jeu}:
            erreur(f'menu {nom} > button_changes : pas de bouton « {ident} » dans ce menu')
        return [{**bouton, **(changes.get(bouton['id']) or {})} for bouton in du_jeu]
    boutons = [bouton for bouton in menu['buttons'] if isinstance(bouton, dict)]
    noms = [str(bouton.get('id') or bouton.get('action')) for bouton in boutons]
    retires = [str(nom_retire) for nom_retire in menu.get('removed') or []]
    for double in sorted({un for un in noms if noms.count(un) > 1}):
        erreur(f'menu {nom} : deux boutons ont le même id « {double} »')
    for bouton in du_jeu:
        if bouton['id'] not in noms and bouton['id'] not in retires:
            erreur(f"menu {nom} : le bouton du jeu « {bouton['id']} » manque ; le remettre (caché : visible: false), "
                   f"ou l'écrire dans removed: [...]")
    return boutons


def voir_bouton(nom, bouton, styles, couleurs, dossier):
    ident = str(bouton.get('id') or bouton.get('action'))
    ou = f'bouton {nom} > {ident}'
    for cle in bouton:
        if cle not in CLES_BOUTON:
            erreur(f'{ou} : réglage inconnu « {cle} »')
    action = str(bouton.get('action') or '')
    prefixe, _, suite = action.partition(':')
    if prefixe == 'game':
        if suite not in DONNEES['jeux']:
            erreur(f'{ou} : jeu « {suite} » inconnu')
    elif prefixe == 'category':
        if suite not in ('classic', 'fun', 'sport', 'favorites'):
            erreur(f'{ou} : catégorie « {suite} » inconnue')
    elif prefixe == 'menu':
        if suite not in ('miscellaneous', 'settings', 'main', 'categories'):
            erreur(f'{ou} : menu « {suite} » inconnu')
    elif prefixe != 'favorite' and action not in DONNEES['actions']:
        erreur(f'{ou} : action « {action} » inconnue')
    voir_aspect(ou, bouton, styles, couleurs, dossier)


def voir_aspect(ou, bouton, styles, couleurs, dossier):
    if bouton.get('style') and bouton['style'] not in styles:
        erreur(f"{ou} : style « {bouton['style']} » non défini dans styles")
    voir_style({cle: valeur for cle, valeur in bouton.items() if cle in CLES_STYLE
                and not (cle == 'text' and not est_aspect(valeur)) and not (cle == 'icon' and not isinstance(valeur, dict))},
               couleurs, dossier, ou)
    icone = bouton.get('icon')
    voir_image(icone.get('image') if isinstance(icone, dict) else icone, dossier, ou)
    if isinstance(icone, dict) and icone.get('position') not in (None, 'left', 'right', 'top', 'center'):
        erreur(f"{ou} : icon > position « {icone['position']} » : left, right, top ou center")
    if bouton.get('logo') and f"images/logos_menu/{bouton['logo']}.png" not in DONNEES['images_de_sombre']:
        erreur(f"{ou} : logo « {bouton['logo']} » : le nom d'une icône de jeu, sans .png (Cricket, High_Score)")


def icone_de(bouton):
    icone = bouton.get('icon')
    icone = icone.get('image') if isinstance(icone, dict) else icone
    return icone or (f"images/logos_menu/{bouton['logo']}.png" if bouton.get('logo') else None)


def est_aspect(texte):
    """ text: {text: ..., size: ...} donne un aspect ; {fr: ..., en: ...} n'est qu'un texte par langue """
    return isinstance(texte, dict) and not set(texte) <= set(LANGUES)


def texte_de(bouton):
    texte = bouton.get('text')
    if est_aspect(texte):
        texte = texte.get('text')
    if isinstance(texte, dict):
        texte = texte.get('fr') or texte.get('en') or next(iter(texte.values()), '')
    if texte is None:
        texte = bouton.get('id') or bouton.get('action')
    return DONNEES['textes'].get(str(texte), str(texte))


def style_de(menu, bouton, styles, defauts):
    nom = bouton.get('style') or menu.get('style') or defauts.get('style') or 'classic'
    style = styles.get(str(nom)) or {}
    direct = {cle: bouton[cle] for cle in CLES_STYLE if cle in bouton and cle not in ('text', 'icon', 'color')}
    if 'color' in bouton:
        direct['background'] = moteur.merge(bloc_fond(direct.get('background')), {'color': bouton['color']})
    if est_aspect(bouton.get('text')):
        direct['text'] = {cle: valeur for cle, valeur in bouton['text'].items() if cle != 'text'}
    if isinstance(bouton.get('icon'), dict):
        direct['icon'] = {cle: valeur for cle, valeur in bouton['icon'].items() if cle != 'image'}
    return moteur.merge(style, direct)


def dans_etat(style, etat):
    style = moteur.merge(moteur.STYLE_DEFAULTS, style)
    return moteur.merge(style, style.get(etat) or {}) if etat else style


def points_de(image):
    octets = image.convert('RGB').tobytes()
    return list(zip(octets[0::3], octets[1::3], octets[2::3]))


def difference(une, autre, rect):
    """ L'écart moyen entre les deux états d'un bouton (0 à 255 par couleur, la plus changée) """
    x, y, w, h = [int(part) for part in rect]
    points = [points_de(image.crop((x, y, x + w, y + h)).resize((48, 24))) for image in (une, autre)]
    return sum(max(abs(a - b) for a, b in zip(un, deux)) for un, deux in zip(*points)) / len(points[0])


def voir_places(nom, places, boutons, ecran):
    largeur, hauteur = ecran
    tous = [(str(boutons[index - 1].get('id')), rect) for index, rect in sorted(places.items())]
    for ident, (x, y, w, h) in tous:
        ou = f'menu {nom}, {largeur}x{hauteur} : « {ident} »'
        if x < 0 or y < 0 or x + w > largeur or y + h > hauteur:
            erreur(f'{ou} sort de l\'écran')
        if h < hauteur * 0.055 or w < largeur * 0.06:
            attention(f'{ou} est très petit ({w}x{h} pixels) : difficile à lire et à toucher')
        if nom == 'miscellaneous' and (y < hauteur * 0.11 or y + h > hauteur * 0.895):
            erreur(f'{ou} recouvre le titre (en haut) ou les boutons Retour / Mises à jour (en bas) : rester entre y 0.11 et 0.895')
    for rang, (ident, (x, y, w, h)) in enumerate(tous):
        for autre, (x2, y2, w2, h2) in tous[rang + 1:]:
            if x < x2 + w2 and x2 < x + w and y < y2 + h2 and y2 < y + h:
                erreur(f'menu {nom}, {largeur}x{hauteur} : « {ident} » et « {autre} » se chevauchent')


# ------------------------------------------------------------------ aperçu
def coupes(texte, nombre):
    """ Toutes les façons de couper un texte entre ses mots en tant de lignes, la plus étroite d'abord """
    mots = texte.split()
    if nombre == 1:
        return [[texte]]
    trouve = [[' '.join(mots[:n])] + suite for n in range(1, len(mots) - nombre + 2) for suite in coupes(' '.join(mots[n:]), nombre - 1)]
    return sorted(trouve, key=lambda lignes: max(len(ligne) for ligne in lignes))


def parcours_de(couleurs):
    """ Les couleurs du choix d'une partie : celles du thème, sinon à peu près ce que le jeu calcule """
    def lue(nom):
        valeur = couleurs.get('journey-' + nom)
        return tuple(valeur[:3]) if isinstance(valeur, tuple) and not (len(valeur) > 3 and valeur[3] == 0) else None

    def melange(une, deux, part):
        return tuple(round(a + (b - a) * part) for a, b in zip(une, deux))
    voile = lue('veil') or tuple((couleurs.get('menu-buttons') or (8, 10, 14))[:3])
    sombre = contraste(voile, (255, 255, 255)) > contraste(voile, (0, 0, 0))
    texte = lue('text') or ((245, 245, 247) if sombre else (22, 24, 32))
    accent = lue('accent') or tuple((couleurs.get('menu-selected') or (226, 35, 45))[:3])
    alpha = couleurs.get('journey-column-alpha')
    return {'veil': voile, 'text': texte, 'title': lue('title') or texte, 'accent': accent,
            'accent-text': (245, 245, 247) if contraste(accent, (255, 255, 255)) > 1.9 else (20, 20, 24),
            'muted': lue('muted') or ((200, 202, 212) if sombre else (90, 94, 106)),
            'column': lue('column') or ((16, 18, 24) if sombre else (255, 255, 255)),
            'column-alpha': alpha if isinstance(alpha, (int, float)) else 85,
            'button': lue('button') or melange(voile, (255, 255, 255) if sombre else (24, 26, 34), 0.16), 'button-text': lue('button-text') or texte}


class Dessin:
    def __init__(self, dossier, couleurs, ecran=(1920, 1080)):
        from PIL import Image, ImageChops, ImageDraw, ImageFont
        self.chops = ImageChops
        self.image_de, self.dessin_de, self.police_de = Image, ImageDraw, ImageFont
        self.dossier, self.couleurs, self.ecran = dossier, couleurs, ecran
        self.image = Image.new('RGB', ecran, (0, 0, 0))
        police = str(couleurs.get('font') or '')
        essais = [os.path.join(dossier, 'font', police), os.path.join(ICI, police), os.path.join(ICI, DONNEES['police_apercu'])]
        self.police = next(chemin for chemin in essais if os.path.isfile(chemin))
        if police and os.path.basename(self.police) != police:
            attention(f'aperçu : police « {police} » non fournie dans le kit, dessinée avec une autre (la largeur des textes change)')

    def fond(self, bloc):
        bloc = bloc_fond(bloc) or {'image': 'images/background/background.png'}
        anime = bloc.get('animated') if isinstance(bloc.get('animated'), dict) else {}
        if anime.get('type') in ('scene', 'scene-effect'):
            # Une scène : sa couleur remplit l'écran, l'image du thème ne se voit plus
            nom = str(anime.get('scene-color') or 'auto')
            choisie = DONNEES['animations']['couleurs'].get(nom)
            if nom == 'theme':
                choisie = self.couleurs['menu-selected']
            elif choisie is None:
                choisie = [int(part) for part in re.findall(r'\d+', nom)[:3]]
            if len(choisie) >= 3:
                self.image.paste(tuple(choisie[:3]), (0, 0, *self.ecran))
            return
        teinte = couleur(bloc.get('color'), self.couleurs, 'fond')
        if teinte:
            self.image.paste(teinte[:3], (0, 0, *self.ecran))
        chemin = os.path.join(self.dossier, str(bloc.get('image') or ''))
        if not bloc.get('image') and isinstance(bloc.get('animated'), dict):
            # Un fond animé : l'image fixe du thème à sa place
            chemin = os.path.join(self.dossier, 'images', 'background', 'background.png')
        if (bloc.get('image') or bloc.get('animated')) and os.path.isfile(chemin):
            photo = self.image_de.open(chemin).convert('RGB')
            rapport = max(self.ecran[0] / photo.width, self.ecran[1] / photo.height)
            photo = photo.resize((max(self.ecran[0], round(photo.width * rapport)), max(self.ecran[1], round(photo.height * rapport))))
            gauche, haut = (photo.width - self.ecran[0]) // 2, (photo.height - self.ecran[1]) // 2
            self.image.paste(photo.crop((gauche, haut, gauche + self.ecran[0], haut + self.ecran[1])))

    def forme(self, rect, teinte, rayon, bordure=0, teinte_bordure=None):
        x, y, w, h = [int(part) for part in rect]
        if w < 1 or h < 1:
            return
        grand = self.image_de.new('RGBA', (w * 2, h * 2))
        self.dessin_de.Draw(grand).rounded_rectangle(
            (0, 0, w * 2 - 1, h * 2 - 1), max(0, min(rayon, w // 2, h // 2)) * 2, fill=tuple(teinte) if teinte else None,
            outline=tuple(teinte_bordure) if bordure and teinte_bordure else None, width=int(bordure) * 2)
        petit = grand.resize((w, h))
        self.image.paste(petit, (x, y), petit)

    def texte(self, texte, rect, taille, teinte, alignement='center'):
        if not texte or not teinte:
            return taille
        x, y, w, h = rect
        crayon = self.dessin_de.Draw(self.image)
        demande = taille
        while True:
            police = self.police_de.truetype(self.police, max(6, int(taille)))
            large = crayon.textlength(texte, font=police)
            if large <= min(w * 0.94, w - h * 0.16) or taille <= 8:
                break
            taille = int(taille * 0.9)
        ancre, pos_x = {'left': ('lm', x + h * 0.08), 'right': ('rm', x + w - h * 0.08)}.get(alignement, ('mm', x + w / 2))
        crayon.text((pos_x, y + h / 2), texte, font=police, fill=tuple(teinte[:3]), anchor=ancre)
        return taille / demande

    def coller(self, chemin, rect, ajustement='contain', bloc=None, rayon=0, opacite=1.0):
        """ Une image dans rect, comme le jeu l'y met ; la place qu'elle prend vraiment, None si pas d'image """
        fichier = fichier_image(chemin, self.dossier)
        x, y, w, h = [int(round(part)) for part in rect]
        if not fichier or w < 2 or h < 2:
            return None
        bloc = bloc or {}
        image = self.image_de.open(fichier).convert('RGBA')
        ancre = moteur.ANCHORS.get(str(bloc.get('position') or 'center'), (0.5, 0.5))
        decale = bloc.get('offset') or [0, 0]
        if ajustement in ('cover', 'contain', 'center'):
            parts = (bloc.get('size') or [1, 1]) if ajustement == 'center' else [1, 1]
            rapport = (max if ajustement == 'cover' else min)(w * float(parts[0]) / image.width, h * float(parts[1]) / image.height)
            image = image.resize((max(1, int(image.width * rapport)), max(1, int(image.height * rapport))))
            dx = int((w - image.width) * ancre[0] + float(decale[0]) * w)
            dy = int((h - image.height) * ancre[1] + float(decale[1]) * h)
        elif ajustement == 'tile':
            motif, image, dx, dy = image, self.image_de.new('RGBA', (w, h)), 0, 0
            for gauche in range(0, w, motif.width):
                for haut in range(0, h, motif.height):
                    image.paste(motif, (gauche, haut))
        elif ajustement == 'slice':
            b = max(1, min(int(bloc.get('slice') or 12), image.width // 2 - 1, image.height // 2 - 1, w // 2, h // 2))
            morceaux, image, dx, dy = image, self.image_de.new('RGBA', (w, h)), 0, 0
            for (sx, sw, tx, tw) in ((0, b, 0, b), (b, morceaux.width - 2 * b, b, w - 2 * b), (morceaux.width - b, b, w - b, b)):
                for (sy, sh, ty, th) in ((0, b, 0, b), (b, morceaux.height - 2 * b, b, h - 2 * b), (morceaux.height - b, b, h - b, b)):
                    if min(sw, sh, tw, th) > 0:
                        image.paste(morceaux.crop((sx, sy, sx + sw, sy + sh)).resize((tw, th)), (tx, ty))
        else:
            image, dx, dy = image.resize((w, h)), 0, 0
        calque = self.image_de.new('RGBA', (w, h))
        calque.paste(image, (dx, dy))
        alpha = calque.getchannel('A')
        if rayon >= 1:
            masque = self.image_de.new('L', (w * 2, h * 2))
            self.dessin_de.Draw(masque).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), min(rayon, w // 2, h // 2) * 2, fill=255)
            alpha = self.chops.darker(alpha, masque.resize((w, h)))
        if opacite < 1:
            alpha = alpha.point([round(v * opacite) for v in range(256)])
        self.image.paste(calque, (x, y), alpha)
        return (x + dx, y + dy, image.width, image.height)

    def texte_boite(self, texte, place, reglages, teinte):
        """ text: {box: ...} : dans une partie de l'image, sur plusieurs lignes au besoin (boxed_text du jeu) """
        x, y, w, h = place
        gauche, haut, large, grand = [float(part) for part in reglages['box']]
        bx, by, bw, bh = x + gauche * w, y + haut * h, max(8, large * w), max(8, grand * h)
        texte = texte.upper() if reglages.get('upper') else texte
        crayon = self.dessin_de.Draw(self.image)
        taille = demande = max(8, int(float(reglages.get('size') or 0.4) * h))
        lignes = [texte]
        while taille > 8:
            police = self.police_de.truetype(self.police, taille)
            essais = [[texte]] + [coupe for n in range(2, int(reglages.get('lines') or 1) + 1) for coupe in coupes(texte, n)]
            bons = [essai for essai in essais if (len(essai) - 1) * taille * 1.1 + taille * 0.94 <= bh or len(essai) == 1]
            bons = [essai for essai in bons if max(crayon.textlength(ligne, font=police) for ligne in essai) <= bw]
            if bons:
                lignes = bons[0]
                break
            taille -= 1
        police = self.police_de.truetype(self.police, max(8, taille))
        part = {'left': 0.0, 'right': 1.0}.get(str(reglages.get('align') or 'center'), 0.5)
        for rang, ligne in enumerate(lignes):
            milieu = by + bh / 2 + (rang - (len(lignes) - 1) / 2) * taille * 1.1
            crayon.text((bx + (bw - crayon.textlength(ligne, font=police)) * part, milieu), ligne, font=police, fill=tuple(teinte[:3]), anchor='lm')
        return taille / demande

    def lisible(self, place, encre, ou, etat):
        """ Le texte sur ce qui est vraiment dessous (image, icône, fond) : mesuré avant de l'écrire """
        x, y, w, h = [int(part) for part in place]
        morceau = self.image.crop((max(0, x), max(0, y), min(self.ecran[0], x + w), min(self.ecran[1], y + h)))
        if morceau.width < 2 or morceau.height < 2:
            return
        points = points_de(morceau.resize((24, 8)))
        moyen = tuple(sum(point[canal] for point in points) // len(points) for canal in range(3))
        mauvais = sum(contraste(encre, point) < 2.5 for point in points) / len(points)
        if contraste(encre, moyen) < 3:
            illisible(ou, etat, encre, moyen)
        elif mauvais > 0.2:
            attention(f"{ou}, état {etat or 'normal'} : le texte passe sur une partie de l'image de même clarté ; lui laisser une zone unie "
                      f'(text > box)')

    def bouton(self, rect, style, texte, etat, ou, icone=None):
        valeurs = dans_etat(style, etat)
        x, y, w, h = rect
        echelle = float(valeurs.get('scale') or 1) if etat in ('selected',) else 1
        x, y, w, h = x + w * (1 - echelle) / 2, y + h * (1 - echelle) / 2, w * echelle, h * echelle
        forme, rayon = valeurs.get('shape'), float(valeurs.get('radius') or 0)
        rayon = h // 2 if forme == 'pill' else 0 if forme == 'rectangle' else rayon * h if rayon <= 1 else rayon
        fond, bord, ecriture = bloc_fond(valeurs.get('background')), valeurs.get('border') or {}, valeurs.get('text') or {}
        teinte = couleur(fond.get('color'), self.couleurs)
        opacite = float(fond.get('opacity') if fond.get('opacity') is not None else 1)
        if forme != 'none':
            remplie = teinte and (*teinte[:3], round((teinte[3] if len(teinte) > 3 else 255) * opacite))
            self.forme((x, y, w, h), remplie, rayon)
            if fond.get('image'):
                self.voir_image_de_bouton(fond, teinte, (w, h), rayon, ou, etat)
                self.coller(fond['image'], (x, y, w, h), str(fond.get('fit') or 'stretch'), fond, rayon, opacite)
            self.forme((x, y, w, h), None, rayon, bord.get('width') or 0, couleur(bord.get('color'), self.couleurs))
        encre = couleur(ecriture.get('color'), self.couleurs)
        if ecriture.get('show') is False:
            texte = ''
        zone = (x, y, w, h)
        if icone:
            reglages = valeurs.get('icon') or {}
            cote = min(w, h) * float(reglages.get('size') or 0.7)
            position = str(reglages.get('position') or 'left')
            if not texte or position == 'center':
                place = (x + (w - cote) / 2, y + (h - cote) / 2)
            elif position == 'top':
                place, zone = (x + (w - cote) / 2, y + h * 0.06), (x, y + h * 0.06 + cote, w, h * 0.94 - cote)
            elif position == 'right':
                place, zone = (x + w - h * 0.1 - cote, y + (h - cote) / 2), (x, y, w - h * 0.1 - cote, h)
            else:
                place, zone = (x + h * 0.1, y + (h - cote) / 2), (x + h * 0.1 + cote, y, w - h * 0.1 - cote, h)
            self.coller(icone, (*place, cote, cote), str(reglages.get('fit') or 'contain'))
        if not texte or not encre or (len(encre) > 3 and encre[3] == 0):
            return
        if ecriture.get('box'):
            dessous = (x, y, w, h)
            fichier = fichier_image(fond.get('image'), self.dossier)
            if fichier and str(fond.get('fit') or 'stretch') == 'contain':
                image = self.image_de.open(fichier)
                rapport = min(w / image.width, h / image.height)
                ancre = moteur.ANCHORS.get(str(fond.get('position') or 'center'), (0.5, 0.5))
                dessous = (x + (w - image.width * rapport) * ancre[0], y + (h - image.height * rapport) * ancre[1],
                           image.width * rapport, image.height * rapport)
            boite = [float(part) for part in ecriture['box']]
            self.lisible((dessous[0] + boite[0] * dessous[2], dessous[1] + boite[1] * dessous[3], boite[2] * dessous[2], boite[3] * dessous[3]),
                         encre, ou, etat)
            reduit, automatique = self.texte_boite(texte, dessous, ecriture, encre), False
        else:
            taille = ecriture.get('size')
            automatique = str(taille) == 'auto'
            pixels = zone[3] * 0.56 if automatique else moteur.Units(self.ecran).text(taille or '4.5%')
            large = min(zone[2] * 0.94, self.dessin_de.Draw(self.image).textlength(texte, font=self.police_de.truetype(self.police, max(6, int(pixels)))))
            alignement = str(ecriture.get('align') or 'center').replace('theme', 'center')
            gauche = {'left': zone[0] + zone[3] * 0.08, 'right': zone[0] + zone[2] - zone[3] * 0.08 - large}.get(alignement, zone[0] + (zone[2] - large) / 2)
            if zone[3] < pixels * 0.9:
                attention(f"{ou} : l'icône ne laisse pas la hauteur du texte ; réduire icon > size ou text > size")
            self.lisible((gauche, zone[1] + zone[3] / 2 - pixels * 0.35, large, pixels * 0.7), encre, ou, etat)
            reduit = self.texte(texte, zone, pixels, encre, alignement)
        if reduit is not None and reduit < 0.6 and not automatique:
            attention(f'{ou} : le texte « {texte} » est trop long pour son bouton, il sera écrit bien plus petit que les autres')

    def voir_image_de_bouton(self, fond, teinte, taille, rayon, ou, etat):
        fichier = fichier_image(fond['image'], self.dossier)
        if not fichier:
            return
        image = self.image_de.open(fichier)
        trous = 'A' in image.getbands() and image.getchannel('A').getextrema()[0] < 128
        if trous and teinte and (len(teinte) == 3 or teinte[3] > 0):
            attention(f"{ou}, état {etat or 'normal'} : la couleur de fond se voit dans les parties transparentes de l'image ; "
                      f'écrire color: transparent dans ce background')
        if trous and rayon >= 1:
            attention(f"{ou} : shape: rectangle conseillé avec une image détourée (l'arrondi couperait ses coins)")
        deforme = (taille[0] / taille[1]) / (image.width / image.height)
        if str(fond.get('fit') or 'stretch') == 'stretch' and not 0.92 <= deforme <= 1.08:
            attention(f'{ou} : image {image.width} x {image.height} étirée sur un bouton de {taille[0]:.0f} x {taille[1]:.0f} ; '
                      f'la refaire à ces proportions, ou fit: contain')
        if image.width < taille[0] * 0.7 and str(fond.get('fit') or 'stretch') not in ('tile', 'slice'):
            attention(f'{ou} : image de {image.width} pixels de large pour un bouton de {taille[0]:.0f} : elle sera floue')

    # ------------------------------------------------------------------ les écrans du choix d'une partie
    def parcours(self, etape, titre, fond, colonne=True):
        """ Le fond, la colonne des étapes et la question ; les couleurs du parcours """
        teintes = parcours_de(self.couleurs)
        self.fond(fond)
        if colonne:
            voile = self.image_de.new('RGB', (300, 1080), teintes['column'])
            self.image.paste(voile, (0, 0), self.image_de.new('L', (300, 1080), round(teintes['column-alpha'] * 2.55)))
            for rang, nom in enumerate(('Joueurs', 'Type de jeu', 'Jeu', 'Options')):
                place = (20, 90 + rang * 100, 260, 88)
                if rang == etape:
                    self.forme(place, teintes['accent'], 18)
                self.texte(nom, place, 40, teintes['accent-text'] if rang == etape else teintes['muted'])
        self.lisible((380, 70, 700, 90), teintes['title'], 'Choix d\'une partie > grands titres', None)
        self.texte(titre, (370, 50, 1400, 130), 105, teintes['title'], 'left')
        return teintes

    def qui_joue(self, fond, images):
        """ Les tuiles des joueurs, avec le code de placement du jeu ; la 2e est choisie """
        teintes = self.parcours(0, 'Qui joue ?', fond)
        look = moteur.tile_look(self.couleurs)
        noms = ('Maïté', 'Hugo', 'Jean-Baptiste', 'Ajouter un joueur', 'Ajouter un robot')
        rects = moteur.tiles_grid(len(noms), moteur.pygame.Rect(370, 200, 1490, 700))
        accent = tuple(self.couleurs['menu-border'])[:3]
        for rang, (nom, rect) in enumerate(zip(noms, rects)):
            choisie, joueur = rang == 1, rang < 3
            place = moteur.tile_layout(rect, look, choisie)
            rayon = place['radius']
            if rayon is None:
                general = self.couleurs.get('border-radius')
                rayon = rect.height * 0.12 if general == 'max' else min(int(general or 0), rect.height * 0.12)
            teinte = look['tile-selected' if choisie else 'tile-bg']
            cadre = tuple(place['frame'])
            if teinte and not (len(teinte) > 3 and teinte[3] == 0):
                self.forme(cadre, teinte[:3], rayon)
            bord = look['tile-border'] or accent
            if place['border'] and not (len(bord) > 3 and bord[3] == 0):
                self.forme(cadre, None, rayon, place['border'], bord[:3])
            avatar, crayon = place['avatar'], self.dessin_de.Draw(self.image)
            if joueur:
                anneau, epais = look['tile-ring'] or self.couleurs[f'player{rang + 1}'], look['tile-ring-size']
                if epais and not (len(anneau) > 3 and anneau[3] == 0):
                    r = avatar.width * (0.5 + epais / 100)
                    crayon.ellipse((avatar.centerx - r, avatar.centery - r, avatar.centerx + r, avatar.centery + r), fill=tuple(anneau[:3]))
                r = avatar.width / 2
                crayon.ellipse((avatar.x, avatar.y, avatar.right, avatar.bottom), fill=(92, 98, 112))
                crayon.ellipse((avatar.centerx - r * .34, avatar.centery - r * .55, avatar.centerx + r * .34, avatar.centery + r * .13), fill=(214, 218, 226))
                crayon.pieslice((avatar.centerx - r * .62, avatar.centery + r * .2, avatar.centerx + r * .62, avatar.centery + r * 1.4), 180, 360, fill=(214, 218, 226))
            else:
                image = images.get('add_player' if rang == 3 else 'add_robot')
                if not (image and self.coller(image, tuple(avatar), 'stretch')):
                    trait = bord[:3] if not (len(bord) > 3 and bord[3] == 0) else accent
                    crayon.ellipse((avatar.x, avatar.y, avatar.right, avatar.bottom), outline=trait, width=max(3, avatar.width // 24))
                    p, e = avatar.width // 4, max(4, avatar.width // 14) // 2
                    crayon.rectangle((avatar.centerx - p, avatar.centery - e, avatar.centerx + p, avatar.centery + e), fill=trait)
                    crayon.rectangle((avatar.centerx - e, avatar.centery - p, avatar.centerx + e, avatar.centery + p), fill=trait)
            encre = (look['tile-text-selected'] if choisie else look['tile-text']) or self.couleurs['menu-text-black']
            if place['name'] is not None and not (len(encre) > 3 and encre[3] == 0):
                boite = tuple(place['name'])
                self.lisible((boite[0] + boite[2] * .25, boite[1] + boite[3] * .25, boite[2] * .5, boite[3] * .5), encre,
                             'Qui joue ? > nom sur ' + ('la tuile choisie' if choisie else 'une tuile'), 'selected' if choisie else None)
                self.texte(nom, boite, boite[3] * 0.62, encre)
            if joueur:
                retirer = place['remove']
                if not (images.get('remove') and self.coller(images['remove'], tuple(retirer), 'stretch')):
                    self.forme(tuple(retirer), (200, 20, 30), retirer.width // 5)
                    self.texte('–', tuple(retirer), retirer.height, (255, 255, 255))
        for nom, x, large, principal in (('Mélanger', 960, 240, False), ('Retour', 1220, 240, False), ('Continuer', 1480, 380, True)):
            self.forme((x, 960, large, 80), teintes['accent' if principal else 'button'], 40)
            self.texte(nom, (x, 960, large, 80), 40, teintes['accent-text' if principal else 'button-text'])

    def type_de_jeu(self, fond):
        teintes = self.parcours(1, 'Quel type de jeu ?', fond)
        x = 300
        logos = ('menu_classic/classic_1', 'menu_fun/fun', 'menu_sport/sport_1', 'menu_favoris/favoris')
        for rang, (cle, nom, logo) in enumerate(zip(TYPES, ('Classiques', 'Fun', 'Sports', 'Mes favoris'), logos)):
            large = 595 if rang == 0 else 1920 - x if rang == 3 else 341
            fichier = fichier_image(f'images/type_{cle}.jpg', self.dossier)
            if fichier:
                image = self.image_de.open(fichier).convert('RGB')
                rapport = max(595 / image.width, 900 / image.height)
                image = image.resize((max(595, round(image.width * rapport)), max(900, round(image.height * rapport))))
                gauche = (image.width - large) // 2
                image = image.crop((gauche, 0, gauche + large, 900))
                self.image.paste(image if rang == 0 else image.point([round(v * 0.48) for v in range(256)] * 3), (x, 180))
            if rang == 0:
                self.forme((x, 180, large, 8), teintes['accent'], 0)
            cote, taille = (170, 84) if rang == 0 else (130, 58)
            haut = 180 + 900 * 0.42
            self.coller(f'images/logos_menu/{logo}.png', (x + (large - cote) / 2, haut, cote, cote))
            lignes = [(nom, taille)] + ([('Les jeux de fléchettes connus', 34)] if rang == 0 else [])
            y = haut + cote + 10
            for texte, corps in lignes:
                self.lisible((x + large * 0.2, y + corps * 0.3, large * 0.6, corps * 0.8), (255, 255, 255),
                             f'Quel type de jeu ? > textes sur type_{cle}.jpg', None)
                self.texte(texte, (x, y, large, corps * 1.4), corps, (255, 255, 255))
                y += corps * 1.4
            x += large
        self.forme((370, 960, 240, 80), teintes['button'], 40)
        self.texte('Retour', (370, 960, 240, 80), 40, teintes['button-text'])

    def icones(self, fond):
        """ Toutes les icônes des jeux, comme dans la rangée de « Choix du jeu » """
        teintes = parcours_de(self.couleurs)
        self.fond(fond)
        voile = self.image_de.new('RGB', self.ecran, teintes['veil'])
        self.image.paste(voile, (0, 0), self.image_de.new('L', self.ecran, 170))
        case = self.couleurs.get('journey-tile')
        chemins = sorted((chemin for chemin in DONNEES['images_de_sombre'] if chemin.startswith('images/logos_menu/')),
                         key=lambda chemin: (chemin.count('/'), chemin))
        for rang, chemin in enumerate(chemins):
            x, y = 24 + rang % 12 * 157, 20 + rang // 12 * 176
            if isinstance(case, tuple) and not (len(case) > 3 and case[3] == 0):
                self.forme((x, y, 148, 148), case, 22)
            self.coller(chemin, (x + 4, y + 4, 140, 140))

    def titre_et_pied(self, titre, pieds):
        largeur, hauteur = self.ecran
        self.forme((0, hauteur * 0.033, largeur, hauteur * 0.067), self.couleurs.get('menu-header'), 0)
        self.texte(titre, (0, hauteur * 0.033, largeur, hauteur * 0.067), hauteur * 0.037, self.couleurs.get('menu-text'))
        for nom, x in pieds:
            self.forme((x * largeur, hauteur * 0.905, largeur * 0.125, hauteur * 0.062), self.couleurs.get('menu-buttons'), 99)
            self.texte(nom, (x * largeur, hauteur * 0.905, largeur * 0.125, hauteur * 0.062), hauteur * 0.034, self.couleurs.get('menu-text-black'))

    def planche(self):
        """ Les couleurs du jeu et des joueurs, sur les fonds où elles servent """
        self.image.paste((60, 60, 64), (0, 0, *self.ecran))
        cases = [(encre, fond) for encre, fond, _ in PAIRES] + [(None, f'player{n}') for n in range(1, 13)]
        cases += [(None, cle) for cle in ('menu-border', 'menu-inactive', 'menu-warning', 'menu-favorite', 'game-option', 'game-type',
                                          'game-inactive', 'game-dead', 'game-headers', 'game-table')]
        for rang, (encre, fond) in enumerate(cases):
            x, y = 30 + rang % 6 * 312, 20 + rang // 6 * 150
            if self.couleurs.get(fond):
                self.forme((x, y, 300, 140), self.couleurs[fond], 12)
            clair = self.couleurs.get(encre) if encre else ((0, 0, 0) if contraste(self.couleurs.get(fond) or (60, 60, 64), (0, 0, 0)) > 7 else (255, 255, 255))
            self.texte(encre or fond, (x, y + 15, 300, 55), 32, clair)
            if encre:
                self.texte('sur ' + fond, (x, y + 70, 300, 55), 26, clair)

    def garder(self, nom):
        os.makedirs('apercu', exist_ok=True)
        self.image.resize((1280, 720)).save(os.path.join('apercu', nom + '.png'))


def voir_fond(dossier, couleurs):
    """ Les textes que le jeu écrit directement sur l'image de fond ou sur le bandeau """
    for cle in ('info-version', 'info-model', 'info-ips'):
        encre, bandeau = couleurs.get(cle) or couleurs.get('menu-text-black'), couleurs.get('menu-header')
        if pleine(encre) and pleine(bandeau) and contraste(encre, bandeau) < 3:
            erreur(f'Colorset : {cle} illisible sur menu-header (contraste {contraste(encre, bandeau):.1f}) ; lui donner une couleur '
                   f'(sans elle, le jeu prend menu-text-black)')
    try:
        from PIL import Image
        photo = Image.open(os.path.join(dossier, 'images', 'background', 'background.png')).convert('RGB').resize((192, 108))
    except (ImportError, OSError):
        return
    voile = couleurs.get('journey-veil') or couleurs.get('menu-buttons') or (0, 0, 0)
    calcule = (255, 255, 255) if contraste(voile, (255, 255, 255)) > contraste(voile, (0, 0, 0)) else (22, 24, 32)
    encre = couleurs.get('journey-title') or couleurs.get('journey-text') or calcule
    moyen = photo.crop((36, 5, 90, 18)).resize((1, 1), Image.BOX).getpixel((0, 0))
    if contraste(encre, moyen) < 3:
        erreur(f'« Qui joue ? » : titre {tuple(encre[:3])} illisible sur l\'image de fond (contraste {contraste(encre, moyen):.1f}) ; '
               f'accorder journey-veil au fond (sombre ou clair), ou changer le fond')


def controle(dossier):
    for nom in ('theme.json', 'images/background/background.png'):
        if not os.path.isfile(os.path.join(dossier, nom)):
            erreur(f'{nom} manque')
    try:
        infos = json.load(open(os.path.join(dossier, 'theme.json'), encoding='utf-8'))
        if infos.get('base') != 'sombre':
            erreur('theme.json : garder "base": "sombre" (le jeu y prend ce que le thème ne fournit pas)')
    except (OSError, ValueError, AttributeError) as probleme:
        erreur(f'theme.json illisible : {probleme}')
    if not re.fullmatch(r'[A-Za-z0-9_-]{1,40}', os.path.basename(dossier)) or os.path.basename(dossier) in ('sombre', 'clair', 'clear'):
        erreur('nom du dossier du thème : lettres sans accent, chiffres, - et _ seulement, et pas sombre, clair ni clear')
    couleurs = lire_couleurs(dossier)
    police = couleurs.get('font')
    if police and police not in DONNEES['polices'] and not os.path.isfile(os.path.join(dossier, 'font', str(police))):
        erreur(f'other/Colorset.cfg : police « {police} » inconnue')
    for encre, fond, voulu in PAIRES:
        un, deux = couleurs.get(encre), couleurs.get(fond)
        if pleine(un) and pleine(deux) and contraste(un, deux) < voulu:
            (erreur if contraste(un, deux) < 2 else attention)(
                f'Colorset : {encre} se lit mal sur {fond} (contraste {contraste(un, deux):.1f}, conseillé {voulu})')

    accent = couleurs.get('journey-accent')
    if pleine(accent) and contraste(accent, (255, 255, 255)) < 1.9:
        attention(f'Colorset : journey-accent {accent} est très clair ; le jeu y écrit « ÉTAPE 1 » en presque blanc, illisible. La foncer un peu')
    voir_fond(dossier, couleurs)
    contenu = lire_menus(dossier)
    voir_images(dossier, contenu)
    for cle in contenu:
        if cle not in CLES_FICHIER:
            erreur(f'menu/menus.yaml : « {cle} » inconnu')
    defauts = contenu.get('defaults') or {}
    styles = {**DONNEES['styles'], **(contenu.get('styles') or {})}
    for nom, style in (contenu.get('styles') or {}).items():
        voir_style(style, couleurs, dossier, f'style {nom}')
    onglets = contenu.get('tabs')
    if onglets is not None:
        for cle in set(onglets if isinstance(onglets, dict) else {}) - CLES_ONGLETS:
            erreur(f'tabs : réglage inconnu « {cle} » (shape, shadow, background, selected)')
        voir_style({cle: onglets[cle] for cle in CLES_ONGLETS if cle in onglets} if isinstance(onglets, dict) else onglets,
                   couleurs, dossier, 'tabs')
    voir_image(bloc_fond(defauts.get('background')).get('image'), dossier, 'defaults > background')
    voir_anime(defauts.get('background'), dossier, 'defaults > background')
    menus = contenu.get('menus') or {}
    voir_musique(defauts, menus, dossier)
    joueurs = menus.get('players') or {}
    images_joueurs = joueurs.get('images') or {}
    for cle in set(joueurs) - {'images'}:
        erreur(f'menu players : seul images se règle ici, pas « {cle} » ; les tuiles se règlent dans other/Colorset.cfg (tile-...)')
    for cle, chemin in images_joueurs.items():
        if cle not in ('remove', 'add_player', 'add_robot'):
            erreur(f'menu players > images : « {cle} » inconnu (remove, add_player, add_robot)')
        voir_image(chemin, dossier, f'menu players > images > {cle}')
    for nom, menu in menus.items():
        voir_anime((menu or {}).get('background'), dossier, f'menu {nom} > background')
        voir_image(bloc_fond((menu or {}).get('background')).get('image'), dossier, f'menu {nom} > background')
        if nom == 'players':
            continue
        if nom not in ('main', 'miscellaneous', 'settings'):
            attention(f'menu « {nom} » : hors de cette version du kit, non contrôlé')
    for nom in ('main', 'miscellaneous', 'settings'):
        menu = moteur.merge(moteur.merge(DONNEES['menus'][nom], defauts), menus.get(nom) or {})
        for cle in menus.get(nom) or {}:
            if cle not in CLES_MENU:
                erreur(f'menu {nom} : réglage inconnu « {cle} »')
        if menu.get('style') not in styles:
            erreur(f"menu {nom} : style « {menu.get('style')} » non défini dans styles")
        if nom != 'main' and 'buttons' in (menus.get(nom) or {}):
            erreur(f'menu {nom} : ne pas écrire buttons, le jeu les fournit')
        if nom == 'settings' and {'area', 'columns', 'layout', 'zones'} & set(menus.get(nom) or {}):
            attention('menu settings : le jeu range lui-même ces boutons sous des onglets ; layout, columns et area sont sans effet')
        boutons = boutons_du_menu(nom, menus.get(nom) or {})
        touches = {}
        for bouton in boutons:
            if nom == 'main':
                voir_bouton(nom, bouton, styles, couleurs, dossier)
            elif bouton.get('id') in ((menus.get(nom) or {}).get('button_changes') or {}):
                change = menus[nom]['button_changes'][bouton['id']]
                for cle in set(change) - CLES_STYLE - {'style', 'logo'}:
                    erreur(f"bouton {nom} > {bouton['id']} : dans button_changes, seulement l'aspect (style, icon, background, text...), pas « {cle} »")
                voir_aspect(f"bouton {nom} > {bouton['id']}", bouton, styles, couleurs, dossier)
            for touche in moteur.as_list(bouton.get('shortcut')):
                if str(touche).lower() == 'c':
                    erreur(f"menu {nom} : la touche « c » est réservée au jeu")
                if touche in touches:
                    erreur(f"menu {nom} : {touche} sert à deux boutons ({touches[touche]} et {bouton.get('id')})")
                touches[touche] = bouton.get('id')
        if nom == 'main':
            visibles = [str(b.get('action')) for b in boutons if b.get('visible', True) is not False]
            if not any(action == 'local_game' or action.startswith(('game:', 'category:')) for action in visibles):
                erreur('menu main : aucun bouton visible pour jouer (local_game, ou un jeu)')
            for indispensable in ('menu:miscellaneous', 'shutdown'):
                if indispensable not in visibles:
                    erreur(f'menu main : aucun bouton visible pour {indispensable}, indispensable')
        montres = [b for b in boutons if not b.get('footer') and b.get('visible', True) is not False]
        if nom == 'settings':
            montres = moteur.settings_tab([b for b in boutons if b.get('visible', True) is not False], 0)
            montres = [b for b in montres if not b.get('footer')]
        if menu.get('layout') == 'carousel' and nom != 'settings':
            montres = voir_carrousel(nom, menu, montres)
        try:
            for ecran in ECRANS:
                places = moteur.layout(menu, montres, ecran, contenu.get('resolution'))[0]
                voir_places(nom, places, montres, ecran)
            places = moteur.layout(menu, montres, ECRANS[0], contenu.get('resolution'))[0]
        except (TypeError, ValueError, KeyError, AttributeError) as probleme:
            erreur(f'menu {nom} : disposition impossible à calculer ({type(probleme).__name__} : {probleme})')
            continue
        try:
            dessin = Dessin(dossier, couleurs)
        except ImportError:
            attention('Pillow absent : pas d\'aperçu')
            continue
        titre = {'main': '1-menu-principal', 'miscellaneous': '2-parametres', 'settings': '3-parametrage'}[nom]
        choisis = Dessin(dossier, couleurs)
        for toile in (dessin, choisis):
            toile.fond(menu.get('background'))
            if nom == 'miscellaneous':
                toile.titre_et_pied('Paramètres', (('Retour', 0.125), ('Mises à jour', 0.75)))
            elif nom == 'settings':
                toile.titre_et_pied('Paramétrage matériel', (('Retour', 0.125),))
        ordinaires = Dessin(dossier, couleurs)
        ordinaires.fond(menu.get('background'))
        for index, rect in sorted(places.items()):
            bouton = montres[index - 1]
            ou = f"menu {nom} > {bouton.get('id')}"
            if bouton.get('action') == 'tab':
                style = {'shape': 'pill', 'background': {'color': 'menu-selected' if bouton['tab'] == 0 else 'menu-buttons'},
                         'text': {'size': 0.035, 'color': 'menu-text-white' if bouton['tab'] == 0 else 'menu-text-black'}}
                dessin.bouton(rect, style, texte_de(bouton), None, ou)
                choisis.bouton(rect, style, texte_de(bouton), None, ou)
                continue
            style, icone = style_de(menu, bouton, styles, defauts), icone_de(bouton)
            # Les deux états, sur le même fond : le bouton choisi doit se voir
            ordinaires.bouton(rect, style, texte_de(bouton), None, ou, icone)
            choisis.bouton(rect, style, texte_de(bouton), 'selected', ou, icone)
            dessin.bouton(rect, style, texte_de(bouton), 'selected' if index == 1 and nom != 'settings' else None, ou, icone)
            ecart = difference(ordinaires.image, choisis.image, rect)
            if ecart < 6:
                erreur(f"menu {nom}, style « {bouton.get('style') or menu.get('style')} » : le bouton choisi ne se distingue presque pas des autres "
                       f'({ecart:.0f} sur 255, 25 conseillé) ; changer sa couleur ou son image dans selected')
            elif ecart < 25:
                attention(f"menu {nom}, style « {bouton.get('style') or menu.get('style')} » : le bouton choisi ressemble trop aux autres "
                          f'({ecart:.0f} sur 255, 25 conseillé)')
        dessin.garder(titre)
        choisis.garder(titre + '-tous-choisis')
    fond = defauts.get('background') or {'image': 'images/background/background.png'}
    try:
        for nom, dessiner in (('5-qui-joue', lambda toile: toile.qui_joue(fond, images_joueurs)), ('6-type-de-jeu', lambda toile: toile.type_de_jeu(fond)),
                              ('7-icones-des-jeux', lambda toile: toile.icones(fond))):
            dessin = Dessin(dossier, couleurs)
            dessiner(dessin)
            dessin.garder(nom)
    except ImportError:
        pass
    try:
        dessin = Dessin(dossier, couleurs)
        dessin.planche()
        dessin.garder('4-couleurs')
    except ImportError:
        pass


def main():
    if len(sys.argv) < 2 or not os.path.isdir(sys.argv[1]):
        print(__doc__)
        return 2
    dossier = os.path.abspath(sys.argv[1])
    controle(dossier)
    for (etat, encre, fond), boutons in illisibles.items():
        suite = f' et {len(boutons) - 3} autres' if len(boutons) > 3 else ''
        erreur(f"texte {encre} illisible sur le fond {fond}, état {etat} (contraste {contraste(encre, fond):.1f}, il faut 3 au moins, "
               f"4.5 conseillé) : {', '.join(boutons[:3])}{suite}")
    for texte in erreurs:
        print('ERREUR    ', texte)
    for texte in attentions:
        print('ATTENTION ', texte)
    print(f'{len(erreurs)} erreur(s), {len(attentions)} point(s) à regarder. Aperçus dans apercu/')
    if '--zip' in sys.argv and not erreurs:
        nom = os.path.basename(dossier)
        with zipfile.ZipFile(nom + '.zip', 'w', zipfile.ZIP_DEFLATED) as archive:
            for racine, _dossiers, fichiers in os.walk(dossier):
                for fichier in sorted(fichiers):
                    chemin = os.path.join(racine, fichier)
                    archive.write(chemin, os.path.join(nom, os.path.relpath(chemin, dossier)))
        print(f'{nom}.zip écrit : à importer sur la borne')
    return 1 if erreurs else 0


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    sys.exit(main())
