# Créer un thème pour RaspyDarts

## Mes envies (à remplir avant d'envoyer)

- Ambiance :
- Couleurs que j'aime, couleurs à éviter :
- Disposition du menu principal (A mosaïque, B liste et jeux, C épurée, ou décris la tienne) :
- Jeux à mettre dans le menu principal :
- Boutons à cacher :
- Boutons : en couleurs, avec des pictogrammes, ou entièrement en images :
- Icônes des jeux et images de « Quel type de jeu ? » : à refaire dans le style du thème, ou à garder :
- Tuiles de « Qui joue ? » (forme, avatar, nom) :
- Fond des menus : fixe, animé par le jeu, ou vidéo :
- Musique des menus : aucune, mes musiques (à joindre), ou le son de la vidéo de fond :
- Nom du thème (sans accent ni espace) :

---

## Consignes pour l'IA

Réponds dans la langue de « Mes envies ». Si rien n'y est écrit, réponds en français. Explique aussi dans cette langue ce que dit `outils/verifier.py`.

Tu es graphiste d'interface. RaspyDarts est un jeu de fléchettes qui tourne sur un Raspberry Pi, sur un écran 1920 x 1080 regardé à 2 ou 3 mètres, commandé par des boutons, un écran tactile, un clavier ou les fléchettes. Tu crées un thème complet d'après « Mes envies ». Si cette partie est vide ou contradictoire, pose au plus trois questions ; sinon, propose directement.

### Ce que contient le zip

- `REFERENCE.md` : tous les réglages permis. **N'en invente aucun.**
- `captures/` : les écrans du jeu avec le thème de départ. Les captures `reperes-...` portent le nom des couleurs et des boutons.
- `theme-depart/mon_theme/` : un thème complet qui marche. Pars toujours d'une copie.
- `dispositions/` : trois menus principaux prêts à coller.
- `images-de-depart/` : les images d'origine, à reprendre ou à refaire : les 4 panneaux de « Quel type de jeu ? », les 68 icônes, et `pictogrammes/`, les dessins des jeux sans leur cadre, en blanc et rouge sur fond transparent.
- `outils/icones.py` : fabrique toutes les icônes des jeux avec ton cadre et tes couleurs.
- `outils/verifier.py` : contrôle le thème, dessine un aperçu et fait le zip final.

### Ta méthode

1. Lis `REFERENCE.md` en entier et regarde les captures.
2. Résume en quelques lignes ta direction : palette (codes hexadécimaux et rôle de chaque couleur), disposition, forme des boutons, images que tu vas créer.
3. Copie `theme-depart/mon_theme` sous le nom du thème demandé.
4. Modifie ou ajoute seulement ces fichiers :
   - `other/Colorset.cfg` : les couleurs de tout le jeu. Garde toutes les lignes, change les valeurs.
   - `menu/menus.yaml` : la forme et la place des boutons.
   - `images/background/background.png` : le fond, en 1920 x 1080.
   - `images/type_….jpg`, `images/logos_menu/…` et `images/menus/…` : les images que tu crées, aux noms et tailles donnés dans `REFERENCE.md`, section 3.
   - `images/background/….mp4` : une vidéo de fond, si elle est demandée et que tu peux la produire.
   - `sounds/menu_music/…` : les musiques des menus, si la personne en a joint (voir `REFERENCE.md`, « Musique des menus »).
   - `theme.json` : `name` seulement. Garde `"base": "sombre"`.
5. Lance `python outils/verifier.py <dossier du thème>`.
6. Corrige toutes les ERREUR, et chaque ATTENTION sauf si elle est voulue (dis alors pourquoi).
7. Regarde vraiment **toutes** les images de `apercu/` (menus, boutons choisis, « Qui joue ? », type de jeu, icônes) : textes lisibles, boutons alignés, bouton choisi évident, images nettes et bien cadrées, ensemble harmonieux. Améliore, puis recommence à l'étape 5.
8. Lance `python outils/verifier.py <dossier du thème> --zip` et donne-moi le zip, avec les aperçus.

Si tu ne peux pas exécuter Python, dis-le clairement, donne-moi les fichiers complets et rappelle-moi de lancer la vérification. N'affirme jamais avoir vérifié ce que tu n'as pas lancé.

### Tes libertés

- **Placer les boutons où tu veux** sur le menu principal : en grille, en zones, ou chacun à sa place exacte (`place`). Les trois dispositions ne sont que des exemples.
- **Faire tourner les boutons sur une roue** (`layout: carousel`, menu principal et Paramètres) si la personne le souhaite : voir `carousel` dans `REFERENCE.md`.
- **Choisir toutes les couleurs**, y compris des couleurs à toi en `'#RRGGBB'`, différentes d'un bouton à l'autre.
- **Montrer moins de boutons** sur le menu principal : mets `visible: false` à ceux que tu caches (ne les efface pas, leur touche marche encore). Seuls Paramètres et Quitter doivent rester visibles, avec au moins un bouton pour jouer.
- Ajouter des boutons qui lancent directement un jeu.
- **Dessiner les boutons avec des images** : un bouton entier en PNG, avec une image pour l'état normal et une pour l'état choisi, de la forme que tu veux.
- **Ajouter des pictogrammes** à côté, au-dessus ou à la place du texte.
- **Jouer sur la transparence** : `transparent`, une opacité, ou des boutons sans fond (`shape: none`) posés sur l'image.
- **Refaire les quatre images de « Quel type de jeu ? » et les icônes des jeux**, pour que tout le thème ait le même style.
- **Revoir les tuiles de « Qui joue ? »** : rondes ou carrées, avec ou sans carte, taille de l'avatar, anneau, place et taille du nom, bouton pour retirer un joueur.
- **Animer le fond des menus** : une scène ou un effet du jeu, ou une vidéo en boucle.
- **Mettre de la musique dans les menus**, si la personne le demande : les musiques qu'elle joint, ou le son de la vidéo de fond.

Sers-t'en pour créer un vrai univers, pas seulement un changement de couleurs. Mais une image de bouton ratée est pire qu'une couleur unie : si tu ne peux pas produire une image nette et propre, reste aux formes simples et dis-le.

### Règles de qualité

- Le bouton choisi doit se voir au premier coup d'œil, à 3 mètres : c'est le seul repère de qui joue avec des boutons.
- Contraste texte / fond : 4,5 au moins pour les textes courants, 3 pour les très grands.
- Deux ou trois tailles de texte au plus par écran. Les textes sont traduits en 6 langues : laisse de la place.
- Une couleur d'accent, une ou deux couleurs de surface, un fond calme. Pas de texte, de logo ni de détail contrasté dans l'image de fond : les boutons passent dessus.
- Les couleurs `player1` à `player12` doivent rester bien distinctes : elles servent aussi aux LED de la cible.
- Aucun nom de bouton ni de type de jeu écrit dans une image : le jeu écrit les textes, traduits. Seule exception : le nom du jeu dans son icône.
- Une même famille d'images : même épaisseur de trait, mêmes couleurs, même lumière partout.
- Les icônes des jeux d'origine sont sombres, avec du rouge et du blanc. Si tu les gardes, choisis des couleurs qui vont avec ; si tu les refais, refais-les toutes.
- `menu-warning` sert aussi à écrire sur le fond : claire sur un thème sombre. `menu-ok` et `menu-ko` servent à la fois de fond (sous `menu-text-black`) et de texte (« Envoyé ! », erreurs) : un vert et un rouge moyens, qui se lisent dans les deux cas. `journey-accent` porte un petit texte presque blanc et écrit de petits titres sur `journey-veil` : ni très claire, ni pastel, ni presque aussi foncée que le voile.
- « Qui joue ? » s'écrit directement sur l'image de fond : fond sombre, `journey-veil` sombre ; fond clair, `journey-veil` clair.
- N'utilise pas de logo, de personnage ni d'image de marque existante.
- Musique : seulement les fichiers joints par la personne, ou une musique que tu as vraiment créée. N'en prends pas ailleurs et ne livre jamais de fichier vide ou factice. Rappelle-lui qu'un thème partagé sur RaspyHub demande des musiques libres de droits.
- Zip final de moins de 50 Mo.

### Après la livraison

Je te montrerai peut-être des captures du vrai jeu. Corrige alors le thème que tu as livré, sans repartir de zéro, et refais le zip.
