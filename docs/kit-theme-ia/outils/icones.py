"""
Les icônes de tous les jeux, dans le style du thème : un cadre (dessiné ici, ou une image), le pictogramme
du jeu recoloré, son nom. Écrites dans <thème>/images/logos_menu, sous les noms que le jeu attend.

    python outils/icones.py <dossier du thème> --clair "#EAF4FF" --accent "#FF8A1E" --fond "#101C2A" --bord "#4FC3F7"
    python outils/icones.py <dossier du thème> --cadre mon_cadre.png --zone 0.2,0.12,0.6,0.6 --zone-nom 0.1,0.78,0.8,0.13

    --cadre image.png        ton cadre (PNG à fond transparent, presque carré) à la place du cadre dessiné
    --forme                  carre, arrondi, rond, hexagone, incline, aucune (sans --cadre)
    --fond, --bord           couleurs du cadre dessiné ('#RRGGBB', ou '#RRGGBBAA' plus ou moins transparent)
    --clair, --accent        couleurs du pictogramme (le blanc et le rouge des pictogrammes fournis)
    --texte                  couleur du nom (sinon : --clair)
    --zone, --zone-nom       places du pictogramme et du nom : gauche,haut,largeur,hauteur en parts de l'image
    --sans-nom               pas de nom (le jeu ne l'écrit alors que sur le jeu choisi)
    --pictogrammes dossier   tes propres pictogrammes, sous les mêmes noms ; ceux qui manquent sont ceux du kit
    --jeux Cricket,Golf      seulement ceux-là, pour un essai
"""
import argparse
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ICI = os.path.dirname(os.path.abspath(__file__))
PICTOGRAMMES = os.path.join(os.path.dirname(ICI), 'images-de-depart', 'pictogrammes')
POLICE = 'NotoSansDisplay_SemiCondensed-BoldItalic.ttf'
COTE = 800
# Les places du pictogramme et du nom dans chaque cadre dessiné (et dans une image : celles d'arrondi)
ZONES = {'rond': ((0.24, 0.13, 0.52, 0.52), (0.22, 0.68, 0.56, 0.15)), 'hexagone': ((0.24, 0.12, 0.52, 0.52), (0.2, 0.69, 0.6, 0.15)),
         'incline': ((0.22, 0.12, 0.56, 0.56), (0.12, 0.74, 0.7, 0.15)), 'arrondi': ((0.2, 0.1, 0.6, 0.58), (0.09, 0.74, 0.82, 0.15))}
# Les icônes des quatre types de jeu : dans leur dossier, sans nom (le jeu l'écrit dans la langue du joueur)
TYPES = {'classic_1': 'menu_classic', 'fun': 'menu_fun', 'sport_1': 'menu_sport', 'favoris': 'menu_favoris'}


def teinte(texte):
    texte = texte.lstrip('#')
    if len(texte) not in (6, 8):
        raise argparse.ArgumentTypeError("une couleur s'écrit '#RRGGBB' ou '#RRGGBBAA'")
    return tuple(int(texte[i:i + 2], 16) for i in range(0, len(texte), 2))


def zone(texte):
    parts = tuple(float(part) for part in texte.split(','))
    if len(parts) != 4:
        raise argparse.ArgumentTypeError('quatre nombres : gauche,haut,largeur,hauteur')
    return parts


def recolore(image, clair, accent):
    """ Le blanc vers clair, le rouge vers accent ; la transparence (les gris) reste """
    image = image.convert('RGBA')
    _, vert, _, alpha = image.split()
    # Vert : 255 dans le blanc, 20 dans le rouge
    part = vert.point([max(0, min(255, round((255 - v) * 255 / 235))) for v in range(256)])
    sortie = Image.composite(Image.new('RGB', image.size, accent[:3]), Image.new('RGB', image.size, clair[:3]), part)
    sortie.putalpha(alpha)
    return sortie


def cadre_dessine(forme, fond, bord):
    grand = COTE * 2
    image = Image.new('RGBA', (grand, grand))
    crayon = ImageDraw.Draw(image)
    m, e = 16, 22
    if forme in ('carre', 'arrondi', 'rond'):
        rayon = {'carre': 0, 'arrondi': 220, 'rond': grand}[forme]
        crayon.rounded_rectangle((m, m, grand - m, grand - m), min(rayon, grand // 2 - m), fill=fond, outline=bord, width=e)
    elif forme != 'aucune':
        points = {'hexagone': ((.25, 0), (.75, 0), (1, .5), (.75, 1), (.25, 1), (0, .5)),
                  'incline': ((.16, 0), (1, 0), (.84, 1), (0, 1))}[forme]
        points = [(m + x * (grand - 2 * m), m + y * (grand - 2 * m)) for x, y in points]
        crayon.polygon(points, fill=fond)
        crayon.line(points + points[:2], fill=bord, width=e, joint='curve')
    return image.resize((COTE, COTE), Image.LANCZOS)


def icone(cadre, picto, nom, police, choix):
    image = cadre.copy()
    large, haut = image.size
    x, y, w, h = [round(part * cote) for part, cote in zip(choix.zone if nom else choix.zone_seul, (large, haut, large, haut))]
    dessin = recolore(picto, choix.clair, choix.accent)
    rapport = min(w / dessin.width, h / dessin.height)
    dessin = dessin.resize((max(1, round(dessin.width * rapport)), max(1, round(dessin.height * rapport))), Image.LANCZOS)
    calque = Image.new('RGBA', image.size)
    calque.paste(dessin, (x + (w - dessin.width) // 2, y + (h - dessin.height) // 2))
    if nom:
        x, y, w, h = [part * cote for part, cote in zip(choix.zone_nom, (large, haut, large, haut))]
        crayon = ImageDraw.Draw(calque)

        def corps(lignes):
            """ La plus grande écriture qui tient dans la zone """
            taille = int(h * (0.95 if len(lignes) == 1 else 0.75))
            while taille > 10 and max(crayon.textlength(ligne, font=ImageFont.truetype(police, taille)) for ligne in lignes) > w:
                taille -= 2
            return taille
        mots = nom.split()
        essais = [[nom]] + [[' '.join(mots[:n]), ' '.join(mots[n:])] for n in range(1, len(mots))]
        # (deux lignes seulement si le nom y gagne nettement)
        lignes = max(essais, key=lambda essai: corps(essai) * (1.25 if len(essai) == 1 else 1))
        taille = corps(lignes)
        for rang, ligne in enumerate(lignes):
            crayon.text((x + w / 2, y + h / 2 + (rang - (len(lignes) - 1) / 2) * taille * 0.95), ligne,
                        font=ImageFont.truetype(police, taille), fill=choix.texte or choix.clair, anchor='mm')
    return Image.alpha_composite(image, calque)


def main():
    lecteur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    lecteur.add_argument('theme')
    lecteur.add_argument('--cadre')
    lecteur.add_argument('--forme', default='arrondi', choices=('carre', 'arrondi', 'rond', 'hexagone', 'incline', 'aucune'))
    lecteur.add_argument('--fond', type=teinte, default=teinte('#1D1E22'))
    lecteur.add_argument('--bord', type=teinte, default=teinte('#F2F2F3'))
    lecteur.add_argument('--clair', type=teinte, default=teinte('#F2F2F3'))
    lecteur.add_argument('--accent', type=teinte, default=teinte('#E6142D'))
    lecteur.add_argument('--texte', type=teinte)
    lecteur.add_argument('--zone', type=zone)
    lecteur.add_argument('--zone-nom', type=zone)
    lecteur.add_argument('--sans-nom', action='store_true')
    lecteur.add_argument('--pictogrammes')
    lecteur.add_argument('--jeux')
    choix = lecteur.parse_args()
    if not os.path.isdir(choix.theme):
        sys.exit(f'{choix.theme} : dossier introuvable')
    places = ZONES.get('arrondi' if choix.cadre else choix.forme, ZONES['arrondi'])
    # Sans nom, le pictogramme se met au milieu (une place donnée par --zone reste)
    choix.zone_seul = choix.zone or (places[0][0], (1 - places[0][3]) / 2, places[0][2], places[0][3])
    choix.zone, choix.zone_nom = choix.zone or places[0], choix.zone_nom or places[1]
    cadre = cadre_dessine(choix.forme, choix.fond, choix.bord)
    if choix.cadre:
        cadre = Image.open(choix.cadre).convert('RGBA')
        cadre.thumbnail((COTE, COTE), Image.LANCZOS)
        if cadre.getextrema()[3][0] == 255:
            print('ATTENTION : le cadre n\'a aucune partie transparente, ses coins se verront sur le fond')
    voulus = [nom.strip().replace(' ', '_') for nom in choix.jeux.split(',')] if choix.jeux else None
    police = os.path.join(ICI, POLICE)
    faites = 0
    for fichier in sorted(os.listdir(PICTOGRAMMES)):
        nom = os.path.splitext(fichier)[0]
        if voulus and nom not in voulus:
            continue
        a_soi = os.path.join(choix.pictogrammes or '', fichier)
        picto = Image.open(a_soi if choix.pictogrammes and os.path.isfile(a_soi) else os.path.join(PICTOGRAMMES, fichier))
        ecrit = '' if choix.sans_nom or nom in TYPES else nom.replace('_', ' ').upper()
        dossier = os.path.join(choix.theme, 'images', 'logos_menu', TYPES.get(nom, ''))
        os.makedirs(dossier, exist_ok=True)
        icone(cadre, picto, ecrit, police, choix).save(os.path.join(dossier, fichier), optimize=True)
        faites += 1
    print(f'{faites} icônes écrites dans {os.path.join(choix.theme, "images", "logos_menu")}')


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    main()
