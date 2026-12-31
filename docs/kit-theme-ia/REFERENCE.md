# Référence des réglages d'un thème RaspyDarts

Fabriquée depuis le code du jeu : un réglage absent d'ici n'existe pas.

## 1. Couleurs : `other/Colorset.cfg`

Première ligne : `[Colorset]`. Une couleur s'écrit `nom: (rouge, vert, bleu)`, de 0 à 255. `(0, 0, 0, 0)` : transparent. `None` : valeur calculée par le jeu, là où c'est indiqué. Un texte est entre apostrophes. `#` commence un commentaire.

Les captures `captures/reperes-…` montrent où servent les principales couleurs. Pour le contraste, voir le contrôle de `outils/verifier.py`, qui connaît les couples texte / fond du jeu.

### Menus et réglages

| Réglage | Rôle |
|---|---|
| `menu-header` | bandeau du titre, en haut des écrans |
| `menu-text` | texte du bandeau de titre |
| `menu-buttons` | fond des boutons |
| `menu-text-black` | texte des boutons (malgré son nom, toute couleur convient) |
| `menu-selected` | fond du bouton choisi : la couleur d'accent |
| `menu-text-white` | texte du bouton choisi |
| `menu-border` | bordure du bouton choisi |
| `menu-shortcut` | case des raccourcis (F1, F2…) |
| `menu-alternate` | en-têtes des listes de réglages |
| `menu-item-black` | fond des lignes de réglages |
| `menu-item-white` | fond des valeurs de réglages |
| `menu-ok` | message : tout va bien ; fond sous menu-text-black, et couleur de TEXTE sur le bandeau et le fond : teinte moyenne |
| `menu-warning` | message : attention ; aussi une couleur de TEXTE sur le fond : claire sur un thème sombre |
| `menu-ko` | message : erreur ; mêmes usages que menu-ok : teinte moyenne |
| `menu-favorite` | étoile et marque des favoris |
| `menu-inactive` | élément indisponible |
| `info-version` | numéro de version dans Paramètres (None : comme les textes) |
| `info-model` | modèle du Raspberry Pi (None : idem) |
| `info-ips` | adresses réseau (None : idem) |

### Messages et description

| Réglage | Rôle |
|---|---|
| `message-bg` | fond des messages |
| `message-text` | texte des messages |
| `description-bg` | fond de la description d'un jeu |
| `description-game` | nom du jeu dans sa description |
| `description-text` | texte de la description |

### Choix d'une partie (Qui joue ?, Type de jeu, Choix du jeu, Options)

| Réglage | Rôle |
|---|---|
| `journey-accent` | étape en cours et bouton principal ; ni trop claire (un petit texte blanc est écrit dessus) ni trop foncée (elle écrit de petits titres sur journey-veil) |
| `journey-title` | grands titres |
| `journey-text` | textes |
| `journey-muted` | textes secondaires |
| `journey-veil` | voile posé sur l'image du jeu ; sombre ou clair, il décide du reste |
| `journey-column` | colonne des étapes, à gauche |
| `journey-done` | étape terminée |
| `journey-todo` | étape à venir |
| `journey-tile` | case sous l'icône d'un jeu ; (0, 0, 0, 0) : aucune, l'icône est plus grande et son cadre suffit |
| `journey-tile-selected` | case du jeu choisi |
| `journey-tile-text-selected` | texte de la case choisie |
| `journey-glass` | panneau des options |
| `journey-button` | boutons du bas |
| `journey-button-text` | texte des boutons du bas |
| `journey-favorite` | étoile |
| `journey-ok` | pastille « jouable » |
| `journey-ko` | pastille « pas jouable » |

### Tuiles des joueurs (None : couleurs des menus)

| Réglage | Rôle |
|---|---|
| `tile-bg` | fond d'une tuile |
| `tile-selected` | tuile choisie |
| `tile-text` | nom du joueur |
| `tile-text-selected` | nom sur la tuile choisie |
| `tile-border` | bordure |
| `tile-ring` | anneau autour de l'avatar |

### Joueurs (écran et LED de la cible)

| Réglage | Rôle |
|---|---|
| `player1` | joueur 1 |
| `player2` | joueur 2 |
| `player3` | joueur 3 |
| `player4` | joueur 4 |
| `player5` | joueur 5 |
| `player6` | joueur 6 |
| `player7` | joueur 7 |
| `player8` | joueur 8 |
| `player9` | joueur 9 |
| `player10` | joueur 10 |
| `player11` | joueur 11 |
| `player12` | joueur 12 |

### Écran de jeu

| Réglage | Rôle |
|---|---|
| `game-bg` | fond des cases |
| `game-score` | scores |
| `game-headers` | en-têtes des colonnes |
| `game-alt-headers` | autres en-têtes |
| `game-player` | ligne du joueur |
| `game-player-name` | nom du joueur |
| `game-round` | numéro du tour |
| `game-title1` | titre, première couleur |
| `game-title2` | titre, seconde couleur |
| `game-type` | type de partie |
| `game-table` | traits des tableaux |
| `game-text` | textes |
| `game-option` | options de la partie |
| `game-darts` | nombre de fléchettes |
| `game-inactive` | joueur en attente |
| `game-dead` | joueur éliminé |
| `bg-global` | True : pas d'image de fond ; garder False |
| `bg-round-nb` | fond du numéro de tour |
| `bg-round-nb-header` | son en-tête |
| `bg-LOGO` | fond du logo |
| `bg-darts-nb` | fond du nombre de fléchettes |
| `bg-darts-nb-header` | son en-tête |
| `bg-optionslist` | fond de la liste des options |
| `bg-optionslist-header` | son en-tête |
| `color-black` | noir ; ne pas changer |

### Couleurs de certains jeux (garder la teinte que dit le nom)

| Réglage | Rôle |
|---|---|
| `game-red` | rouge |
| `game-green` | vert |
| `game-blue` | bleu |
| `game-purple` | violet |
| `game-grey` | gris clair |
| `game-grey2` | gris foncé |
| `game-gold` | or, 1er |
| `game-silver` | argent, 2e |
| `game-bronze` | bronze, 3e |
| `suggestion-color-allplayer` | couleur des suggestions sur la cible ; garder None |

### Bob's 27

| Réglage | Rôle |
|---|---|
| `bob27-bg` | fond |
| `bob27-blue` | case bleue |
| `bob27-green` | case verte |
| `bob27-red` | case rouge |
| `bob27-hit` | touché |
| `bob27-miss` | raté |
| `bob27-text` | textes |

### Fighters

| Réglage | Rôle |
|---|---|
| `fighters-medic` | soin |
| `fighters-actual-player` | joueur en cours |
| `fighters-alive-player` | joueur en vie |
| `fighters-dead-player` | joueur éliminé |
| `fighters-targets` | cibles |
| `fighters-scores` | scores |
| `fighters-round` | tour |
| `fighters-darts` | fléchettes |

### LED de la vraie cible : ne pas changer

| Réglage | Rôle |
|---|---|
| `target-sb` | segments de la cible |
| `target-db` | segments de la cible |
| `target-double1` | segments de la cible |
| `target-double2` | segments de la cible |
| `target-triple1` | segments de la cible |
| `target-triple2` | segments de la cible |
| `target-simple1` | segments de la cible |
| `target-simple2` | segments de la cible |
| `target-bgcolor1` | segments de la cible |
| `target-bgcolor2` | segments de la cible |
| `target-bgcolor3` | segments de la cible |

Une ligne `journey-…` ou `tile-…` absente : le jeu calcule la couleur d'après celles des menus. C'est souvent très bien.

### Formes et police

| Réglage | Rôle |
|---|---|
| `border-radius` | arrondi des cases, en pixels (0 à 40), ou 'max' |
| `button-radius` | arrondi des boutons du bas, en pixels (0 à 40), ou 'max' |
| `border-size` | épaisseur de la bordure de l'élément choisi (0 à 15) |
| `padding` | marge entre cette bordure et le fond (0 à 15) |
| `font` | police de tout le jeu, voir la liste plus bas |
| `journey-column-alpha` | opacité de la colonne des étapes, en % (0 à 100) |
| `journey-glass-alpha` | opacité du panneau des options, en % (0 à 100) |
| `tile-radius` | arrondi des tuiles, en % de leur hauteur (0 à 50), 'round' : un rond parfait, None : comme les menus |
| `tile-round-x` | tuile ronde : le rond déplacé, en % de la largeur |
| `tile-round-y` | idem, en % de la hauteur |
| `tile-border-size` | bordure des tuiles (0 à 30 ; 0 : aucune) |
| `tile-avatar` | taille de l'avatar, en % de la largeur (30 à 95) |
| `tile-ring-size` | épaisseur de l'anneau autour de l'avatar, en % (0 à 30 ; 0 : aucun) |
| `tile-name` | place du nom : 'Bottom', 'Top', 'Hidden' |
| `tile-name-size` | hauteur du nom, en % de la tuile (5 à 60) |
| `tile-name-width` | largeur du nom, en % de la tuile (30 à 300 ; plus de 100 : il peut dépasser) |
| `tile-name-x` | nom déplacé, en % de la largeur (-100 à 100) |
| `tile-name-y` | nom déplacé, en % de la hauteur (-100 à 100) |
| `tile-remove` | coin du bouton qui retire le joueur : 'TopRight', 'TopLeft', 'BottomRight', 'BottomLeft' |
| `tile-remove-x` | ce bouton déplacé, en % de la largeur (-100 à 100) |
| `tile-remove-y` | idem, en % de la hauteur |
| `tile-remove-size` | sa taille, en % de la largeur de la tuile (5 à 60) |

Polices : `Baldur.ttf`, `Becker.ttf`, `Blackwood.ttf`, `Campfire.ttf`, `CarbonBlock.ttf`, `Chizz.ttf`, `Digital.ttf`, `Erika.ttf`, `Fabrik.ttf`, `FreeSansBold.ttf`, `Impact.ttf`, `Kamikzon.ttf`, `MaPolice.ttf`, `MagicSchool.ttf`, `Magnetob.ttf`, `Moderna.ttf`, `Monoglyceride.ttf`, `MorrisRoman.ttf`, `PirataOne.ttf`, `Purisa.ttf`, `SonOfTmU.ttf`, `Unispace.ttf`, `comic-sans-ms.ttf`, `unicode.compacta.ttf`, `NotoSansDisplay_SemiCondensed-BoldItalic.ttf`.

Seule `NotoSansDisplay_SemiCondensed-BoldItalic.ttf` est fournie dans le kit ; avec une autre, l'aperçu garde celle-ci. Éviter les polices fantaisie : elles n'ont pas toujours les accents.

Les autres réglages présents dans `Colorset.cfg` (raccourcis, alignements des textes) : les laisser comme ils sont.

## 2. Boutons : `menu/menus.yaml`

Toutes les positions et tailles sont des **parts de l'écran**, de 0 à 1 (`x: 0.5` : le milieu ; `height: 0.1` : un dixième de la hauteur). Le thème de départ montre la structure complète : garder `version`, `resolution: auto`, `defaults`, `styles` et `menus`.

### Styles

Un style décrit l'aspect d'un bouton ; on lui donne le nom qu'on veut, et `style: nom` l'applique à un menu ou à un bouton.

| Réglage | Valeurs |
|---|---|
| `shape` | `rounded`, `rectangle`, `pill` (bouts ronds), `none` (texte seul) |
| `radius` | arrondi, en part de la hauteur du bouton (0 à 0.5) |
| `background` | `{color: ..., opacity: 0 à 1}` ; ou une image, voir « Boutons en images » |
| `border` | `{width: pixels, color: ...}` |
| `shadow` | `true` ou `false` |
| `text` | `{size: ..., color: ..., align: left / center / right, bold: true / false, shadow: true / false}` ; `size` : part de la hauteur de l'écran (0.04 est une bonne taille), ou `auto` (suit la hauteur du bouton) |
| `icon` | taille et place du pictogramme : `{size: 0.7, position: left}` ; voir « Pictogrammes » |
| `selected` | le bouton choisi : `background`, `border`, `text`, `icon`, `scale` (1.04 : un peu plus grand) |
| `pressed` | le bouton qu'on vient de valider ; `{scale: 0.96}` |
| `disabled` | le bouton indisponible |

Une couleur est le nom d'un réglage de `Colorset.cfg` (`menu-buttons`), ce nom éclairci ou assombri (`menu-buttons*1.3`), ou `'#RRGGBB'` **entre apostrophes**. Préférer les noms : le thème reste cohérent et modifiable sur la borne. `transparent` : rien n'est dessiné ; `'#10203080'` : à moitié transparent (les deux derniers chiffres, de 00 à FF), comme `opacity: 0.5`. Un texte trop long est réduit par le jeu jusqu'à tenir.

### Boutons en images

Une image par état, en PNG ou JPG, rangée dans `images/menus/` du thème :

```yaml
- id: local
  action: local_game
  text: {text: game-type-local, color: '#FFFFFF', box: [0.08, 0.2, 0.55, 0.6], size: 0.3, lines: 2}
  shape: rectangle
  border: {width: 0}
  background: {color: transparent, image: images/menus/jouer.png, fit: contain}
  selected:
    background: {color: transparent, image: images/menus/jouer_choisi.png, fit: contain}
    text: {color: '#101820'}
    border: {width: 0}
  pressed:
    background: {color: transparent, image: images/menus/jouer_choisi.png, fit: contain}
```

- **`color: transparent` dans chaque état.** Sans lui, une couleur se voit dans les parties transparentes du PNG.
- **`shape: rectangle`** avec un PNG détouré : la forme est celle de l'image.
- `fit` : `contain` (entière, sans la déformer ; conseillé), `stretch` (étirée, c'est le réglage par défaut), `cover` (remplit, coupe ce qui dépasse), `slice` (bords gardés, milieu étiré : un même cadre pour des boutons de tailles différentes, avec `slice: 24` pixels de bord), `tile` (motif répété).
- **Ne pas écrire le nom du bouton dans l'image** : le jeu l'écrit dans la langue du joueur (6 langues). Laisser une zone unie et y placer le texte avec `box: [gauche, haut, largeur, hauteur]`, en parts de l'image. `size` devient alors une part de la hauteur de l'image, `lines` le nombre de lignes au plus, `upper: true` met en capitales.
- `text: {show: false}` : aucun texte. Seulement si le dessin se comprend sans mot (un trophée, un engrenage) ou pour un jeu dont le nom ne se traduit pas.
- Dessiner à la taille réelle du bouton sur un écran de 1920 x 1080 (`verifier.py` signale une image floue ou déformée).
- Le même bloc peut être un **style** partagé par plusieurs boutons : le mettre dans `styles`, et seulement `text` et `icon` sur chaque bouton.

### Pictogrammes

Une petite image à côté du texte d'un bouton ordinaire :

```yaml
- {id: jeu2, action: 'game:Cricket', text: Cricket, icon: images/menus/picto_cricket.png}
- {id: trophees, action: trophies, text: trophees, icon: {image: images/menus/picto_trophee.png, size: 0.6, position: left}}
- {id: jeu3, action: 'game:Golf', text: Golf, logo: Golf, icon: {position: top, size: 0.62}}
```

| Réglage | Valeurs |
|---|---|
| `icon` | le chemin de l'image, ou `{image, size, position, fit}` |
| `size` | part du plus petit côté du bouton (0.7 par défaut) |
| `position` | `left`, `right`, `top` (texte dessous), `center` (texte par-dessus) |
| `logo: Cricket` | l'icône de ce jeu (`images/logos_menu/Cricket.png`), sans la copier |

Un pictogramme a un fond transparent et deux ou trois couleurs. Il reste le même quand le bouton est choisi : il doit se voir sur les deux couleurs de fond. `images-de-depart/pictogrammes/` contient ceux des 64 jeux, en blanc et rouge, à recolorer librement.

### Disposition d'un menu

| Réglage | Rôle |
|---|---|
| `layout` | `list` (une colonne), `grid` (plusieurs) ou `carousel` (une roue de cartes ; `main` et `miscellaneous` seulement) |
| `carousel` | avec `layout: carousel` : `{orientation: horizontal ou vertical, width, height, side_size, side_opacity, animation, dots, card}` ; `width` et `height` de la carte du milieu en parts de `area` ; `card` : l'aspect des cartes, comme un style ; `animation` : `false` pour une roue qui change d'un coup ; `dots` : `true` pour montrer les petits points de position sous la roue (cachés par défaut, ne les mettre que si la personne les demande). Sur un bouton de `main`, `carousel: false` le sort de la roue, `true` l'y met ; Bureau, Redémarrer et Quitter sont dehors par défaut |
| `columns` | nombre de colonnes de `grid` ; 12 permet toutes les largeurs |
| `area` | la zone des boutons : `{x, y, width, height}` |
| `gap` | l'écart entre les boutons : `{x, y}` |
| `button_size` | `{width: part de la colonne, height: part de l'écran}` ; s'il y a trop de lignes, le jeu réduit la hauteur |
| `zones` | d'autres zones, chacune avec ses `layout`, `columns`, `area`… ; un bouton y va par `zone: nom` (voir la disposition B) |
| `title` | `false` : pas de titre |
| `show_version` | la place du numéro de version : `{x, y, width, height, color}` ; à garder visible |
| `shortcuts` | `{show: false}` : raccourcis non écrits, mais toujours actifs |

### Un bouton

| Réglage | Rôle |
|---|---|
| `id`, `action` | son nom et ce qu'il déclenche ; ne pas les changer pour les boutons du jeu |
| `text` | une clé du jeu (`game-type-local`), un texte, ou un texte par langue `{fr: ..., en: ..., de: ..., es: ..., it: ..., nl: ...}` |
| `style` | un des styles du fichier |
| `icon`, `logo` | un pictogramme, ou l'icône d'un jeu (voir plus haut) |
| `background`, `border`, `shape`, `selected`… | un aspect propre à ce bouton, par-dessus son style |
| `span` | cases occupées : `{columns: 6, rows: 3}` |
| `cell` | case fixe : `{row: 0, column: 2}`, comptées depuis 0 |
| `place` | place libre : `{x, y, width, height}` ; si on l'utilise, le faire pour tous les boutons visibles du menu |
| `space_before` | écart au-dessus, en hauteurs de bouton |
| `visible` | `false` : caché |
| `shortcut`, `exhibition`, `confirm` | les laisser comme dans le thème de départ |

### Les trois menus

- **`main`** : tout est libre. C'est là que se fait le caractère du thème.
- **`miscellaneous`** (Paramètres) : ne pas écrire `buttons`, le jeu les fournit et en ajoute de temps en temps. Régler `columns`, `area`, `gap`, `button_size` et `style`, entre y 0.11 et y 0.895 : le titre est au-dessus, Retour et Mises à jour au-dessous. Pour donner un pictogramme ou une image à certains boutons, les nommer dans `button_changes`, sans toucher aux autres :

  ```yaml
  miscellaneous:
    button_changes:
      firstnames: {icon: images/menus/picto_joueurs.png}
      games: {icon: images/menus/picto_etoile.png}
  ```

- **`settings`** (Paramétrage matériel) : le jeu range ces boutons sous des onglets. Régler seulement `style`, et `button_changes` pour des pictogrammes.

### Les onglets du haut (facultatif)

`tabs`, à la racine du fichier (à côté de `defaults` et de `menus`), donne l'aspect des onglets en haut des pages (Paramétrage du jeu, Paramétrage matériel, Jeux favoris…), le même partout :

```yaml
tabs:
  shape: rounded          # rectangle, rounded ou pill
  shadow: true
  background: {color: '#1F4E3D'}
  selected: {background: {color: '#FFD23F'}}
```

Seulement ces quatre réglages ; une image va aussi (`background: {image: images/menus/onglet.png}`). Le texte prend tout seul une couleur lisible. Sans `tabs`, les onglets prennent les couleurs du Colorset. L'aperçu ne les montre pas.

Les autres écrans (choix d'une partie, écran de jeu, messages, réglages) se règlent par `Colorset.cfg` et par les images ci-dessous.

## 3. Images

Chemins à partir du dossier du thème. **Garder exactement ces noms** : une image d'un autre nom n'est jamais affichée. Une image absente du thème est prise dans le thème « sombre ».

| Fichier | Rôle | Format |
|---|---|---|
| `images/background/background.png` | fond des menus et des écrans de jeu, calme et peu contrasté | 1920 x 1080, 2 Mo au plus |
| `images/type_classic.jpg`, `type_fun.jpg`, `type_sport.jpg`, `type_favoris.jpg` | les quatre panneaux de « Quel type de jeu ? » | JPG, 1448 x 1086 |
| `images/logos_menu/<Jeu>.png` | l'icône de chaque jeu (64) | PNG transparent, environ 800 x 800 |
| `images/logos_menu/menu_classic/classic_1.png`, `menu_fun/fun.png`, `menu_sport/sport_1.png`, `menu_favoris/favoris.png` | les icônes des quatre types | idem |
| `images/menus/…` | les images et pictogrammes des boutons : noms libres, cités dans `menus.yaml` | PNG ou JPG |

Les originaux sont dans `images-de-depart/images/`, rangés de la même façon.

### Les quatre panneaux de « Quel type de jeu ? »

Voir `captures/05-type-de-jeu.jpg` et `apercu/6-type-de-jeu.png`. Le jeu affiche l'image sur toute la hauteur et n'en montre que **le milieu** : la moitié de sa largeur quand le panneau est choisi, un peu plus du quart sinon (il est alors assombri).

- Mettre le motif principal en haut, dans les 40 premiers % de la hauteur, centré, dans les 28 % du milieu de la largeur.
- De 42 % à 90 % de la hauteur : une zone calme et **sombre**. Le jeu y écrit en blanc le nom du type, sa description et le nombre de jeux, sous l'icône du type.
- Pas de texte dans l'image : le nom est écrit par le jeu, traduit.
- Même composition pour les quatre, une couleur ou un motif différent pour chacune.

### Les icônes des jeux

Voir `captures/11-icones-des-jeux.jpg`. Elles servent dans « Choix du jeu », dans les options, et sur les boutons qui ont `logo:`. Affichées entre 100 et 220 pixels : formes simples, traits épais.

`outils/icones.py` les fabrique toutes d'un coup dans un même style : ton cadre (dessiné par l'outil, ou ton image PNG avec `--cadre`), tes couleurs, le pictogramme et le nom de chaque jeu. Faire d'abord un essai avec `--jeux Cricket,Golf,Ho_One`, regarder, puis lancer sans `--jeux`. Pour des dessins à toi, les mettre dans un dossier sous les mêmes noms et ajouter `--pictogrammes ce_dossier` : ceux que tu n'as pas faits restent ceux du kit.

Refaire toutes les icônes ou aucune : un mélange de deux styles se voit. Garder le nom du jeu dans l'icône : dans la rangée des jeux, il n'est écrit que sous le jeu choisi. L'icône sert aussi, agrandie et très floue, de décor à l'écran du jeu choisi.

## 4. Tuiles de « Qui joue ? »

Tout se règle dans `Colorset.cfg` avec les lignes `tile-…` (section 1) : couleurs, forme, avatar, anneau, nom, bouton pour retirer un joueur. Ajouter la ligne si elle n'y est pas. Le jeu choisit seul la taille des tuiles selon le nombre de joueurs (jusqu'à 12). `apercu/5-qui-joue.png` les dessine avec les mêmes calculs que le jeu. Quelques idées :

| Aspect | Réglages |
|---|---|
| Carte classique | `tile-radius: 12`, `tile-border-size: 6`, `tile-avatar: 74` |
| Médaillon rond, nom dessous | `tile-radius: 'round'`, `tile-round-y: -10`, `tile-avatar: 78`, `tile-border-size: 5`, `tile-ring-size: 5`, `tile-name-size: 15`, `tile-name-y: 14` ; le nom est alors écrit sur le fond : `tile-text-selected` doit s'y lire aussi |
| Sans carte : avatar et nom sur le fond | `tile-bg: (0, 0, 0, 0)`, `tile-border: (0, 0, 0, 0)`, `tile-ring-size: 8` ; garder une `tile-selected` bien visible |
| Bandeau : nom en haut | `tile-name: 'Top'`, `tile-remove: 'BottomRight'` |

`tile-ring: None` et `tile-border: None` : couleur du joueur, et couleur `menu-border`. Garder au moins l'anneau à la couleur du joueur : elle sert à le reconnaître pendant la partie. Le nom et l'avatar doivent rester dans l'écran et ne pas se recouvrir.

Trois petites images peuvent aussi être remplacées, dans `menus.yaml` :

```yaml
menus:
  players:
    images:
      remove: images/menus/retirer.png           # bouton qui retire un joueur, 145 x 116
      add_player: images/menus/plus_joueur.png   # à la place du grand +, carré, 400 x 400
      add_robot: images/menus/plus_robot.png     # idem pour « Ajouter un robot »
```

## 5. Fond animé des menus

Facultatif, dans `defaults`. L'écran de jeu garde l'image fixe, toujours nécessaire.

```yaml
defaults:
  background:
    animated: {type: scene, scene: starfield, scene-color: '10,18,32'}
```

| `type` | Autres réglages |
|---|---|
| `video` | `video: images/background/fond.mp4`, `rate: '15'`. MP4 (H.264), sans son sauf s'il doit s'entendre (voir « Musique des menus »), 960 x 540, 15 images par seconde, 30 s au plus, qui boucle sans saut. Mouvement lent, contraste faible |
| `scene` | `scene`, `scene-color` : un fond dessiné par le jeu, à la place de l'image. `scene-color` est la couleur de **tout le fond** (les motifs en sont déduits) : une couleur sombre et calme en `'rouge,vert,bleu'` ; `blue` ou `red` donnent un fond très vif |
| `effect` | `effect`, `effect-color`, `effect-amount`, `effect-speed` : par-dessus l'image fixe |
| `scene-effect` | les deux |

- `scene` : `night-sky`, `starfield`, `logo-spin`, `logo-bounce`, `shapes`, `dartboard`, `fireworks`, `soft-lights`.
- `effect` : `sparks`, `snow`, `bubbles`, `fireflies`, `confetti`, `rain`, `leaves`, `twinkles`, `darts`.
- `scene-color`, `effect-color` : `auto`, `white`, `red`, `orange`, `yellow`, `green`, `blue`, `purple`, `theme`, ou `'30,120,200'`.
- `effect-amount` : `few`, `normal`, `many`.
- `effect-speed` : `slow`, `normal`, `fast`.

Sur un fond animé, le jeu dessine les parties à moitié transparentes des boutons comme si elles étaient pleines : préférer des boutons opaques, et des images aux bords nets, sans ombre ni halo diffus.

Si une vidéo a été demandée et que tu ne peux pas la produire, dis-le et propose une scène ou un effet. Ne livre pas de réglage vers une vidéo absente.

### Musique des menus

Facultatif, `music` dans `defaults` seulement. Elle se coupe quand une partie commence et revient avec les menus.

```yaml
defaults:
  music: theme
```

| `music` | Ce qui s'entend |
|---|---|
| `none` | rien |
| `theme` | les musiques du dossier `sounds/menu_music/` du thème, chacune une fois avant qu'une revienne |
| `video` | le son de la vidéo de fond, calé sur ses images : il faut une vidéo (`type: video`) qui a une piste son |
| `both` | les deux ensemble |

- Fichiers : MP3, OGG, WAV ou FLAC, directement dans `sounds/menu_music/`, aux noms libres. Préférer le MP3 ou l'OGG : tout le zip doit rester sous 50 Mo.
- Sans la ligne `music`, le jeu joue les musiques du thème s'il en a, sinon rien.
- Une musique d'ambiance, sans début ni fin brusques, au même volume d'un fichier à l'autre. Le joueur règle son volume à part (Paramétrage du jeu > Son > Réglage fin des sons), et peut changer ce choix dans Modifier les écrans > Musique des menus.
- Ne rien mettre d'autre dans `sounds/` : le thème prend ses autres sons dans « sombre ».

## 6. Listes

### Boutons du menu principal

Tous doivent être dans `buttons:` (caché : `visible: false`). Garder leur `id`.

| id | action | Texte français | Remarque |
|---|---|---|---|
| `local` | `local_game` | Partie simple | indispensable |
| `network` | `network` | Partie en réseau |  |
| `miscellaneous` | `menu:miscellaneous` | Divers (Favoris, paramétrage,...) | indispensable : ouvre Paramètres |
| `trophees` | `trophies` | Trophées et progression |  |
| `gallery` | `gallery` | Galerie |  |
| `mp3` | `mp3` | Lecteur MP3 |  |
| `infos` | `infos` |  | caché par défaut |
| `restart` | `restart` |  | caché par défaut |
| `quit` | `desktop` | Revenir sur le bureau |  |
| `shutdown` | `shutdown` | Quitter | indispensable ; garder `confirm: realy-stop` |

### Jeux (`action: 'game:Nom'`)

- Classiques : `321_Zlip`, `Batard`, `Bermuda_Triangle`, `Big6`, `Bob27`, `By_Fives`, `Chti_501`, `Color`, `Cricket`, `Duel`, `High_Score`, `Ho_One`, `Kapital`, `Killer`, `Kinito`, `Low_Score`, `Mickey`, `Practice`, `Round_the_clock`, `Routine`, `Scram_Cricket`, `Shanghai`, `Shoot-out`, `Slider`, `Up_Down_Count_Up`
- Fun : `Bingo`, `Bulls`, `Castle`, `Challenge`, `Chaos`, `Conquer`, `Dragon`, `Dungeon`, `Fiesta`, `GameOfGoose`, `Hangman`, `Incendie`, `Morpion`, `Othello`, `Puissance4`, `Pursuit`, `Risk`, `Robin_Drink`, `Robin_Strip`, `Sabotage`, `Simon`, `Switch`, `Target`, `Tower`, `Treasure`, `Voleur`, `Yahtzydarts`
- Sports : `Balltrap`, `Baseball`, `Bowling`, `Fighters`, `Football`, `Golf`, `Horse`, `Pingpong`, `Punch-Out`, `Snooker`, `Tennis`

Le nom affiché s'écrit dans `text` : `text: High Score`. Un bouton de jeu a un `id` à lui (`jeu1`, `jeu2`…).

### Boutons fournis par le jeu

- Paramètres (`miscellaneous`) : Mes joueurs, Jeux favoris, Réglages jeux en ligne, Paramétrage du jeu, Animations Leds, Paramétrage matériel, Gestion des sauvegardes, Mode exposition, Afficheur DMD (Raspy2DMD), Autodarts, Cible Bluetooth, ChtiMISS, Commande vocale, Modifier les écrans, Retour, Vérifier les mises à jour.
- Paramétrage matériel (`settings`) : Paramétrage des boutons et toys, Paramétrage des leds, Affectation des leds, Paramétrage couleur segment d'origine, Paramétrage de la caméra, Paramétrage boutons, molettes et manettes USB, Monnayeur, LED des boutons, Test des boutons, Test de la cible, Test des toys, Carte et lecture des fléchettes, LED de la cible, Réinitialiser, Retour.
