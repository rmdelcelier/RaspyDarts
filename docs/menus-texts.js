// Textes du configurateur de menus (docs/configurateur-menus.html), dans les langues du jeu
const T = {
fr: {
  'menu-install': 'Installation', 'menu-custom': 'Personnalisation des menus', 'menu-site': 'Site',
  'intro-title': 'Personnaliser les menus de la borne',
  'intro': 'Réglez les menus et leur aspect : l’aperçu montre la borne telle qu’elle sera. Le fichier <code>menus.yaml</code> obtenu se copie dans le dossier <code>~/.raspydarts</code> de la borne. Rien n’est envoyé sur Internet ; votre travail reste dans ce navigateur.',
  'new-file': 'Repartir des menus du jeu', 'open-file': 'Ouvrir un menus.yaml', 'download': 'Télécharger menus.yaml',
  'new-confirm': 'Effacer vos réglages et repartir des menus du jeu ?',
  'screen-title': 'Écran et premier menu', 'resolution-mode': 'Résolution de l’écran de la borne',
  'res-auto': 'Placement automatique (convient à tous les écrans)', 'res-known': 'Je connais ma résolution',
  'res-other': 'Autre…', 'res-auto-hint': 'Positions et tailles en % de l’écran : changez la taille de l’aperçu pour vérifier que tout tient.',
  'res-known-hint': 'Positions et tailles en pixels de {w} × {h}. Sur un autre écran, elles sont mises à l’échelle.',
  'start': 'Premier écran', 'start-hint': 'Les options « Ne pas afficher le menu principal » et « Afficher uniquement les jeux favoris » de la borne restent prioritaires.',
  'start-main': 'Le menu principal', 'start-local': 'Le choix des joueurs (partie simple)', 'start-category': 'Les joueurs puis la catégorie',
  'start-game': 'Les joueurs puis le jeu',
  'theme-title': 'Thème de l’aperçu', 'theme-own': 'Mon thème (dossier à charger)', 'own-theme-load': 'Dossier de votre thème',
  'own-theme-info': 'Thème « {name} » : {images} images, {colors} couleurs.',
  'theme-note': 'Le fichier ne contient pas le thème. Un thème se place dans <code>~/.raspydarts/themes/&lt;nom&gt;</code> de la borne (le nom de votre choix), puis se choisit dans les paramètres de la borne. Le dossier d’exemple (<code>.raspydarts</code>) est dans la release « Dossier .raspydarts exemple » du dépôt GitHub.',
  'menu-title': 'Menu', 'screen-main': 'Menu principal', 'screen-miscellaneous': 'Divers', 'screen-settings': 'Paramètres',
  'screen-categories': 'Catégories', 'screen-games': 'Liste des jeux', 'screen-options': 'Options d’un jeu', 'screen-players': 'Joueurs',
  'f-title': 'Titre', 'f-subtitle': 'Sous-titre', 'f-text': 'Texte',
  'f-text-hint': 'Une clé de traduction du jeu (game-type-menu…) ou votre texte. Vide : celui du jeu.',
  'f-size': 'Taille (part de la hauteur)', 'f-size-px': 'Taille (pixels)', 'f-font': 'Police', 'f-color': 'Couleur', 'f-band': 'Bande derrière', 'f-bold': 'Gras',
  'f-background': 'Fond', 'f-menu-background': 'Fond de l’écran', 'f-image': 'Image', 'f-fit': 'Remplissage', 'f-position': 'Position',
  'f-opacity': 'Opacité (0 à 1)', 'f-slice': 'Bords gardés (9-slice)',
  'fit-stretch': 'Étirée', 'fit-cover': 'Couvre (coupée)', 'fit-contain': 'Entière', 'fit-center': 'Taille choisie', 'fit-tile': 'Mosaïque', 'fit-slice': '9-slice',
  'pos-center': 'Centre', 'pos-top': 'Haut', 'pos-bottom': 'Bas', 'pos-left': 'Gauche', 'pos-right': 'Droite',
  'pos-top_left': 'Haut gauche', 'pos-top_right': 'Haut droite', 'pos-bottom_left': 'Bas gauche', 'pos-bottom_right': 'Bas droite',
  'f-style': 'Style des boutons', 'f-style-hint': '« classic » : les boutons de toujours. Créez un style dans « Styles des boutons ».',
  'f-style-hint-game': 'Un style autre que « classic » donne ses couleurs, sa forme et sa police à cet écran (et des tuiles à la liste des jeux).',
  'f-layout-title': 'Disposition', 'f-layout': 'Rangement', 'layout-list': 'Liste', 'layout-grid': 'Grille', 'layout-tiles': 'Tuiles',
  'f-columns': 'Colonnes', 'f-overflow': 'Trop de boutons', 'overflow-pages': 'Pages', 'overflow-scroll': 'Défilement',
  'f-align': 'Alignement vertical', 'align-center': 'Centré', 'align-top': 'En haut',
  'f-area': 'Zone des boutons', 'f-button-size': 'Taille des boutons', 'f-size-width': 'Largeur (part de la colonne)', 'f-gap': 'Écart entre les boutons',
  'u-x': 'X', 'u-y': 'Y', 'u-width': 'Largeur', 'u-height': 'Hauteur',
  'f-shortcuts': 'Raccourcis (F1…)', 'f-sc-hide': 'Ne pas les afficher (ils restent actifs)', 'f-sc-format': 'Format ({key} : la touche)',
  'f-size-part': 'Taille (part du bouton)', 'f-info': 'Informations et mémoire', 'f-show-version': 'Version en bas à droite',
  'info-version': 'Version complète (en haut à gauche)', 'info-rpi_version': 'Modèle du Raspberry', 'info-ips': 'Adresses IP',
  'f-remember': 'Rouvrir sur le dernier bouton choisi',
  'buttons-title': 'Boutons du menu', 'btn-add': 'Ajouter', 'btn-del': 'Supprimer', 'btn-reset': 'Menu du jeu',
  'reset-confirm': 'Remettre ce menu tel que le jeu le fournit ?', 'new-button': 'Nouveau bouton',
  'tag-hidden': 'caché', 'tag-footer': 'en bas', 'tag-placed': 'placé',
  'f-action': 'Action', 'g-actions': 'Écrans du jeu', 'g-menus': 'Menus', 'g-categories': 'Catégorie de jeux', 'g-games': 'Un jeu (joueurs, puis ses options)',
  'g-favorites': 'Favori numéroté', 'favorite': 'Favori',
  'cat-classic': 'Classiques', 'cat-fun': 'Fun', 'cat-sport': 'Sports', 'cat-favorites': 'Favoris',
  'f-id': 'Nom du bouton', 'f-id-hint': 'Facultatif : sert au mode exposition et aux changements d’un seul bouton.',
  'f-button-text-hint': 'Vide : le texte du jeu pour cette action.', 'f-shortcut': 'Raccourcis',
  'f-shortcut-hint': 'F1…F12, une lettre, enter, escape, btn:validate, dart:S20… Plusieurs : séparés par des virgules.',
  'f-visible': 'Visible (caché : il reste joignable par son raccourci)', 'f-exhibition': 'Visible en mode exposition',
  'f-confirm': 'Confirmation', 'f-confirm-hint': 'Texte d’une question Oui / Non avant l’action (vide : aucune).',
  'f-space-before': 'Écart au-dessus (en boutons)', 'f-footer': 'Bouton du bas',
  'f-logo': 'Logo (tuiles classiques)', 'f-logo-hint': 'Une image de logos_menu du thème (menu_classic…).', 'f-icon': 'Icône (image)',
  'f-place': 'Placement libre', 'f-place-on': 'Placer ce bouton librement', 'f-anchor': 'Point de placement',
  'f-place-hint': 'Astuce : faites glisser le bouton dans l’aperçu.',
  'f-button-look': 'Aspect de ce bouton seul', 'f-button-color-hint': 'Couleur de fond de ce bouton.', 'f-shape': 'Forme',
  'shape-rounded': 'Arrondie', 'shape-rectangle': 'Rectangle', 'shape-pill': 'Pilule', 'shape-none': 'Texte seul',
  'styles-title': 'Styles des boutons', 'styles-hint': 'Un style décrit l’aspect des boutons ; un menu ou un bouton le choisit par son nom.',
  'style-add': 'Nouveau style', 'styles-none': 'Aucun style : les menus gardent les boutons de toujours.', 'style-name-ask': 'Nom du nouveau style :',
  'style-del-confirm': 'Supprimer le style « {name} » ?', 'f-radius': 'Arrondi (part de la hauteur)', 'f-border-width': 'Bordure (épaisseur)',
  'f-border-color': 'Couleur de bordure', 'f-shadow': 'Ombre', 'f-text-look': 'Texte', 'f-text-align': 'Alignement', 'f-text-shadow': 'Ombre du texte',
  'f-icon-look': 'Icône', 'state-selected': 'Bouton choisi', 'state-disabled': 'Bouton inactif', 'state-pressed': 'Bouton appuyé',
  'f-text-color': 'Couleur du texte', 'f-scale': 'Agrandissement (1 = aucun)',
  'images-title': 'Vos images', 'images-hint': 'Elles restent sur votre ordinateur. Copiez-les sur la borne dans <code>~/.raspydarts/images/menus/</code>.',
  'yaml-title': 'Fichier menus.yaml', 'yaml-hint': 'Ce que contiendra le fichier : seulement ce qui change par rapport aux menus du jeu.',
  'yaml-header': 'Menus de RaspyDarts, faits avec la page « Personnalisation des menus »',
  'download-images': 'Copiez aussi ces images dans ~/.raspydarts de la borne, en gardant leur chemin :\n{list}',
  'not-menus': 'ce n’est pas un fichier de menus', 'open-error': 'Fichier illisible :', 'draw-error': 'Aperçu impossible :',
  'preview-size': 'Aperçu en', 'fav-games': 'Il existe des jeux favoris', 'preview-hint': 'Cliquez un bouton pour l’éditer ; flèches pour changer de bouton.',
  'footer': 'RaspyDarts — le fichier de menus est décrit dans docs/menu/menus.md du dépôt.'
},
en: {
  'menu-install': 'Installation', 'menu-custom': 'Menu customisation', 'menu-site': 'Website',
  'intro-title': 'Customise the menus of the cabinet',
  'intro': 'Set the menus and their look: the preview shows the cabinet as it will be. Copy the resulting <code>menus.yaml</code> into the <code>~/.raspydarts</code> folder of the cabinet. Nothing is sent over the Internet; your work stays in this browser.',
  'new-file': 'Start again from the game menus', 'open-file': 'Open a menus.yaml', 'download': 'Download menus.yaml',
  'new-confirm': 'Erase your settings and start again from the game menus?',
  'screen-title': 'Screen and first menu', 'resolution-mode': 'Resolution of the cabinet screen',
  'res-auto': 'Automatic placement (fits every screen)', 'res-known': 'I know my resolution',
  'res-other': 'Other…', 'res-auto-hint': 'Positions and sizes in % of the screen: change the preview size to check that everything fits.',
  'res-known-hint': 'Positions and sizes in pixels of {w} × {h}. On another screen they are scaled.',
  'start': 'First screen', 'start-hint': 'The cabinet options “Do not show the main menu” and “Show only favourite games” stay first.',
  'start-main': 'The main menu', 'start-local': 'The choice of players (local game)', 'start-category': 'The players then the category',
  'start-game': 'The players then the game',
  'theme-title': 'Preview theme', 'theme-own': 'My theme (folder to load)', 'own-theme-load': 'Folder of your theme',
  'own-theme-info': 'Theme “{name}”: {images} images, {colors} colours.',
  'theme-note': 'The file does not hold the theme. A theme goes into <code>~/.raspydarts/themes/&lt;name&gt;</code> on the cabinet (any name), then is chosen in the cabinet settings. The example folder (<code>.raspydarts</code>) is in the “Dossier .raspydarts exemple” release of the GitHub repository.',
  'menu-title': 'Menu', 'screen-main': 'Main menu', 'screen-miscellaneous': 'Miscellaneous', 'screen-settings': 'Settings',
  'screen-categories': 'Categories', 'screen-games': 'List of games', 'screen-options': 'Game options', 'screen-players': 'Players',
  'f-title': 'Title', 'f-subtitle': 'Subtitle', 'f-text': 'Text',
  'f-text-hint': 'A translation key of the game (game-type-menu…) or your text. Empty: the game’s.',
  'f-size': 'Size (part of the height)', 'f-size-px': 'Size (pixels)', 'f-font': 'Font', 'f-color': 'Colour', 'f-band': 'Band behind', 'f-bold': 'Bold',
  'f-background': 'Background', 'f-menu-background': 'Screen background', 'f-image': 'Image', 'f-fit': 'Fill', 'f-position': 'Position',
  'f-opacity': 'Opacity (0 to 1)', 'f-slice': 'Kept edges (9-slice)',
  'fit-stretch': 'Stretched', 'fit-cover': 'Cover (cropped)', 'fit-contain': 'Whole', 'fit-center': 'Chosen size', 'fit-tile': 'Tiled', 'fit-slice': '9-slice',
  'pos-center': 'Centre', 'pos-top': 'Top', 'pos-bottom': 'Bottom', 'pos-left': 'Left', 'pos-right': 'Right',
  'pos-top_left': 'Top left', 'pos-top_right': 'Top right', 'pos-bottom_left': 'Bottom left', 'pos-bottom_right': 'Bottom right',
  'f-style': 'Button style', 'f-style-hint': '“classic”: the usual buttons. Create a style in “Button styles”.',
  'f-style-hint-game': 'A style other than “classic” gives its colours, shape and font to this screen (and tiles to the list of games).',
  'f-layout-title': 'Layout', 'f-layout': 'Arrangement', 'layout-list': 'List', 'layout-grid': 'Grid', 'layout-tiles': 'Tiles',
  'f-columns': 'Columns', 'f-overflow': 'Too many buttons', 'overflow-pages': 'Pages', 'overflow-scroll': 'Scrolling',
  'f-align': 'Vertical alignment', 'align-center': 'Centred', 'align-top': 'Top',
  'f-area': 'Area of the buttons', 'f-button-size': 'Size of the buttons', 'f-size-width': 'Width (part of the column)', 'f-gap': 'Gap between buttons',
  'u-x': 'X', 'u-y': 'Y', 'u-width': 'Width', 'u-height': 'Height',
  'f-shortcuts': 'Shortcuts (F1…)', 'f-sc-hide': 'Do not show them (they still work)', 'f-sc-format': 'Format ({key}: the key)',
  'f-size-part': 'Size (part of the button)', 'f-info': 'Information and memory', 'f-show-version': 'Version at the bottom right',
  'info-version': 'Full version (top left)', 'info-rpi_version': 'Raspberry model', 'info-ips': 'IP addresses',
  'f-remember': 'Reopen on the last button chosen',
  'buttons-title': 'Buttons of the menu', 'btn-add': 'Add', 'btn-del': 'Delete', 'btn-reset': 'Game’s menu',
  'reset-confirm': 'Put this menu back as the game provides it?', 'new-button': 'New button',
  'tag-hidden': 'hidden', 'tag-footer': 'bottom', 'tag-placed': 'placed',
  'f-action': 'Action', 'g-actions': 'Screens of the game', 'g-menus': 'Menus', 'g-categories': 'Category of games', 'g-games': 'A game (players, then its options)',
  'g-favorites': 'Numbered favourite', 'favorite': 'Favourite',
  'cat-classic': 'Classics', 'cat-fun': 'Fun', 'cat-sport': 'Sports', 'cat-favorites': 'Favourites',
  'f-id': 'Button name', 'f-id-hint': 'Optional: used by the exhibition mode and to change one button only.',
  'f-button-text-hint': 'Empty: the game’s text for this action.', 'f-shortcut': 'Shortcuts',
  'f-shortcut-hint': 'F1…F12, a letter, enter, escape, btn:validate, dart:S20… Several: separated by commas.',
  'f-visible': 'Visible (hidden: still reached by its shortcut)', 'f-exhibition': 'Visible in exhibition mode',
  'f-confirm': 'Confirmation', 'f-confirm-hint': 'Text of a Yes / No question before the action (empty: none).',
  'f-space-before': 'Space above (in buttons)', 'f-footer': 'Bottom button',
  'f-logo': 'Logo (classic tiles)', 'f-logo-hint': 'An image of logos_menu of the theme (menu_classic…).', 'f-icon': 'Icon (image)',
  'f-place': 'Free placement', 'f-place-on': 'Place this button freely', 'f-anchor': 'Placement point',
  'f-place-hint': 'Tip: drag the button in the preview.',
  'f-button-look': 'Look of this button only', 'f-button-color-hint': 'Background colour of this button.', 'f-shape': 'Shape',
  'shape-rounded': 'Rounded', 'shape-rectangle': 'Rectangle', 'shape-pill': 'Pill', 'shape-none': 'Text only',
  'styles-title': 'Button styles', 'styles-hint': 'A style describes the look of buttons; a menu or a button picks it by its name.',
  'style-add': 'New style', 'styles-none': 'No style: the menus keep the usual buttons.', 'style-name-ask': 'Name of the new style:',
  'style-del-confirm': 'Delete the style “{name}”?', 'f-radius': 'Rounding (part of the height)', 'f-border-width': 'Border (thickness)',
  'f-border-color': 'Border colour', 'f-shadow': 'Shadow', 'f-text-look': 'Text', 'f-text-align': 'Alignment', 'f-text-shadow': 'Text shadow',
  'f-icon-look': 'Icon', 'state-selected': 'Chosen button', 'state-disabled': 'Inactive button', 'state-pressed': 'Pressed button',
  'f-text-color': 'Text colour', 'f-scale': 'Enlargement (1 = none)',
  'images-title': 'Your images', 'images-hint': 'They stay on your computer. Copy them to the cabinet in <code>~/.raspydarts/images/menus/</code>.',
  'yaml-title': 'menus.yaml file', 'yaml-hint': 'What the file will hold: only what changes from the game menus.',
  'yaml-header': 'RaspyDarts menus, made with the “Menu customisation” page',
  'download-images': 'Also copy these images into ~/.raspydarts on the cabinet, keeping their path:\n{list}',
  'not-menus': 'this is not a menus file', 'open-error': 'Unreadable file:', 'draw-error': 'Preview impossible:',
  'preview-size': 'Preview at', 'fav-games': 'There are favourite games', 'preview-hint': 'Click a button to edit it; arrows to change button.',
  'footer': 'RaspyDarts — the menus file is described in docs/menu/menus.md of the repository.'
},
de: {
  'menu-install': 'Installation', 'menu-custom': 'Menüs anpassen', 'menu-site': 'Website',
  'intro-title': 'Die Menüs des Automaten anpassen',
  'intro': 'Menüs und ihr Aussehen einstellen: die Vorschau zeigt den Automaten so, wie er sein wird. Die erzeugte <code>menus.yaml</code> wird in den Ordner <code>~/.raspydarts</code> des Automaten kopiert. Nichts wird ins Internet gesendet; Ihre Arbeit bleibt in diesem Browser.',
  'new-file': 'Von den Spielmenüs neu beginnen', 'open-file': 'Eine menus.yaml öffnen', 'download': 'menus.yaml herunterladen',
  'new-confirm': 'Ihre Einstellungen löschen und von den Spielmenüs neu beginnen?',
  'screen-title': 'Bildschirm und erstes Menü', 'resolution-mode': 'Auflösung des Bildschirms',
  'res-auto': 'Automatische Platzierung (für jeden Bildschirm)', 'res-known': 'Ich kenne meine Auflösung',
  'res-other': 'Andere…', 'res-auto-hint': 'Positionen und Größen in % des Bildschirms: Vorschaugröße wechseln, um zu prüfen, dass alles passt.',
  'res-known-hint': 'Positionen und Größen in Pixeln von {w} × {h}. Auf einem anderen Bildschirm werden sie skaliert.',
  'start': 'Erster Bildschirm', 'start-hint': 'Die Optionen „Hauptmenü nicht anzeigen“ und „Nur Lieblingsspiele anzeigen“ haben Vorrang.',
  'start-main': 'Das Hauptmenü', 'start-local': 'Die Spielerauswahl (lokales Spiel)', 'start-category': 'Die Spieler, dann die Kategorie',
  'start-game': 'Die Spieler, dann das Spiel',
  'theme-title': 'Thema der Vorschau', 'theme-own': 'Mein Thema (Ordner laden)', 'own-theme-load': 'Ordner Ihres Themas',
  'own-theme-info': 'Thema „{name}“: {images} Bilder, {colors} Farben.',
  'theme-note': 'Die Datei enthält das Thema nicht. Ein Thema kommt in <code>~/.raspydarts/themes/&lt;Name&gt;</code> des Automaten (beliebiger Name) und wird in den Einstellungen gewählt. Der Beispielordner (<code>.raspydarts</code>) ist im Release „Dossier .raspydarts exemple“ des GitHub-Repositorys.',
  'menu-title': 'Menü', 'screen-main': 'Hauptmenü', 'screen-miscellaneous': 'Verschiedenes', 'screen-settings': 'Einstellungen',
  'screen-categories': 'Kategorien', 'screen-games': 'Spieleliste', 'screen-options': 'Spieloptionen', 'screen-players': 'Spieler',
  'f-title': 'Titel', 'f-subtitle': 'Untertitel', 'f-text': 'Text',
  'f-text-hint': 'Ein Übersetzungsschlüssel des Spiels (game-type-menu…) oder Ihr Text. Leer: der des Spiels.',
  'f-size': 'Größe (Anteil der Höhe)', 'f-size-px': 'Größe (Pixel)', 'f-font': 'Schrift', 'f-color': 'Farbe', 'f-band': 'Band dahinter', 'f-bold': 'Fett',
  'f-background': 'Hintergrund', 'f-menu-background': 'Bildschirmhintergrund', 'f-image': 'Bild', 'f-fit': 'Füllung', 'f-position': 'Position',
  'f-opacity': 'Deckkraft (0 bis 1)', 'f-slice': 'Erhaltene Ränder (9-slice)',
  'fit-stretch': 'Gestreckt', 'fit-cover': 'Deckend (beschnitten)', 'fit-contain': 'Ganz', 'fit-center': 'Gewählte Größe', 'fit-tile': 'Gekachelt', 'fit-slice': '9-slice',
  'pos-center': 'Mitte', 'pos-top': 'Oben', 'pos-bottom': 'Unten', 'pos-left': 'Links', 'pos-right': 'Rechts',
  'pos-top_left': 'Oben links', 'pos-top_right': 'Oben rechts', 'pos-bottom_left': 'Unten links', 'pos-bottom_right': 'Unten rechts',
  'f-style': 'Tastenstil', 'f-style-hint': '„classic“: die üblichen Tasten. Einen Stil unter „Tastenstile“ anlegen.',
  'f-style-hint-game': 'Ein anderer Stil als „classic“ gibt diesem Bildschirm seine Farben, Form und Schrift (und Kacheln der Spieleliste).',
  'f-layout-title': 'Anordnung', 'f-layout': 'Aufteilung', 'layout-list': 'Liste', 'layout-grid': 'Raster', 'layout-tiles': 'Kacheln',
  'f-columns': 'Spalten', 'f-overflow': 'Zu viele Tasten', 'overflow-pages': 'Seiten', 'overflow-scroll': 'Blättern',
  'f-align': 'Vertikale Ausrichtung', 'align-center': 'Mittig', 'align-top': 'Oben',
  'f-area': 'Bereich der Tasten', 'f-button-size': 'Größe der Tasten', 'f-size-width': 'Breite (Anteil der Spalte)', 'f-gap': 'Abstand zwischen Tasten',
  'u-x': 'X', 'u-y': 'Y', 'u-width': 'Breite', 'u-height': 'Höhe',
  'f-shortcuts': 'Tastenkürzel (F1…)', 'f-sc-hide': 'Nicht anzeigen (sie bleiben aktiv)', 'f-sc-format': 'Format ({key}: die Taste)',
  'f-size-part': 'Größe (Anteil der Taste)', 'f-info': 'Informationen und Gedächtnis', 'f-show-version': 'Version unten rechts',
  'info-version': 'Vollständige Version (oben links)', 'info-rpi_version': 'Raspberry-Modell', 'info-ips': 'IP-Adressen',
  'f-remember': 'Auf der zuletzt gewählten Taste wieder öffnen',
  'buttons-title': 'Tasten des Menüs', 'btn-add': 'Hinzufügen', 'btn-del': 'Löschen', 'btn-reset': 'Menü des Spiels',
  'reset-confirm': 'Dieses Menü so zurücksetzen, wie das Spiel es liefert?', 'new-button': 'Neue Taste',
  'tag-hidden': 'versteckt', 'tag-footer': 'unten', 'tag-placed': 'platziert',
  'f-action': 'Aktion', 'g-actions': 'Bildschirme des Spiels', 'g-menus': 'Menüs', 'g-categories': 'Spielkategorie', 'g-games': 'Ein Spiel (Spieler, dann Optionen)',
  'g-favorites': 'Nummerierter Favorit', 'favorite': 'Favorit',
  'cat-classic': 'Klassiker', 'cat-fun': 'Fun', 'cat-sport': 'Sport', 'cat-favorites': 'Favoriten',
  'f-id': 'Tastenname', 'f-id-hint': 'Optional: für den Ausstellungsmodus und um nur eine Taste zu ändern.',
  'f-button-text-hint': 'Leer: der Text des Spiels für diese Aktion.', 'f-shortcut': 'Tastenkürzel',
  'f-shortcut-hint': 'F1…F12, ein Buchstabe, enter, escape, btn:validate, dart:S20… Mehrere: durch Kommas getrennt.',
  'f-visible': 'Sichtbar (versteckt: über das Kürzel erreichbar)', 'f-exhibition': 'Im Ausstellungsmodus sichtbar',
  'f-confirm': 'Bestätigung', 'f-confirm-hint': 'Text einer Ja/Nein-Frage vor der Aktion (leer: keine).',
  'f-space-before': 'Abstand darüber (in Tasten)', 'f-footer': 'Untere Taste',
  'f-logo': 'Logo (klassische Kacheln)', 'f-logo-hint': 'Ein Bild aus logos_menu des Themas (menu_classic…).', 'f-icon': 'Symbol (Bild)',
  'f-place': 'Freie Platzierung', 'f-place-on': 'Diese Taste frei platzieren', 'f-anchor': 'Platzierungspunkt',
  'f-place-hint': 'Tipp: die Taste in der Vorschau ziehen.',
  'f-button-look': 'Aussehen nur dieser Taste', 'f-button-color-hint': 'Hintergrundfarbe dieser Taste.', 'f-shape': 'Form',
  'shape-rounded': 'Abgerundet', 'shape-rectangle': 'Rechteck', 'shape-pill': 'Pille', 'shape-none': 'Nur Text',
  'styles-title': 'Tastenstile', 'styles-hint': 'Ein Stil beschreibt das Aussehen der Tasten; ein Menü oder eine Taste wählt ihn über seinen Namen.',
  'style-add': 'Neuer Stil', 'styles-none': 'Kein Stil: die Menüs behalten die üblichen Tasten.', 'style-name-ask': 'Name des neuen Stils:',
  'style-del-confirm': 'Den Stil „{name}“ löschen?', 'f-radius': 'Rundung (Anteil der Höhe)', 'f-border-width': 'Rand (Stärke)',
  'f-border-color': 'Randfarbe', 'f-shadow': 'Schatten', 'f-text-look': 'Text', 'f-text-align': 'Ausrichtung', 'f-text-shadow': 'Textschatten',
  'f-icon-look': 'Symbol', 'state-selected': 'Gewählte Taste', 'state-disabled': 'Inaktive Taste', 'state-pressed': 'Gedrückte Taste',
  'f-text-color': 'Textfarbe', 'f-scale': 'Vergrößerung (1 = keine)',
  'images-title': 'Ihre Bilder', 'images-hint': 'Sie bleiben auf Ihrem Computer. Auf den Automaten nach <code>~/.raspydarts/images/menus/</code> kopieren.',
  'yaml-title': 'Datei menus.yaml', 'yaml-hint': 'Was die Datei enthalten wird: nur die Änderungen gegenüber den Spielmenüs.',
  'yaml-header': 'RaspyDarts-Menüs, erstellt mit der Seite „Menüs anpassen“',
  'download-images': 'Kopieren Sie auch diese Bilder nach ~/.raspydarts des Automaten, mit ihrem Pfad:\n{list}',
  'not-menus': 'das ist keine Menüdatei', 'open-error': 'Datei unlesbar:', 'draw-error': 'Vorschau unmöglich:',
  'preview-size': 'Vorschau in', 'fav-games': 'Es gibt Lieblingsspiele', 'preview-hint': 'Eine Taste anklicken, um sie zu bearbeiten; Pfeile zum Wechseln.',
  'footer': 'RaspyDarts — die Menüdatei ist in docs/menu/menus.md des Repositorys beschrieben.'
},
es: {
  'menu-install': 'Instalación', 'menu-custom': 'Personalizar los menús', 'menu-site': 'Sitio',
  'intro-title': 'Personalizar los menús de la máquina',
  'intro': 'Ajuste los menús y su aspecto: la vista previa muestra la máquina tal como será. El <code>menus.yaml</code> obtenido se copia en la carpeta <code>~/.raspydarts</code> de la máquina. Nada se envía por Internet; su trabajo se queda en este navegador.',
  'new-file': 'Volver a los menús del juego', 'open-file': 'Abrir un menus.yaml', 'download': 'Descargar menus.yaml',
  'new-confirm': '¿Borrar sus ajustes y volver a los menús del juego?',
  'screen-title': 'Pantalla y primer menú', 'resolution-mode': 'Resolución de la pantalla',
  'res-auto': 'Colocación automática (sirve para todas las pantallas)', 'res-known': 'Conozco mi resolución',
  'res-other': 'Otra…', 'res-auto-hint': 'Posiciones y tamaños en % de la pantalla: cambie el tamaño de la vista previa para comprobar que todo cabe.',
  'res-known-hint': 'Posiciones y tamaños en píxeles de {w} × {h}. En otra pantalla se escalan.',
  'start': 'Primera pantalla', 'start-hint': 'Las opciones «No mostrar el menú principal» y «Mostrar solo los juegos favoritos» siguen teniendo prioridad.',
  'start-main': 'El menú principal', 'start-local': 'La elección de jugadores (partida simple)', 'start-category': 'Los jugadores y luego la categoría',
  'start-game': 'Los jugadores y luego el juego',
  'theme-title': 'Tema de la vista previa', 'theme-own': 'Mi tema (carpeta a cargar)', 'own-theme-load': 'Carpeta de su tema',
  'own-theme-info': 'Tema «{name}»: {images} imágenes, {colors} colores.',
  'theme-note': 'El archivo no contiene el tema. Un tema va en <code>~/.raspydarts/themes/&lt;nombre&gt;</code> de la máquina (el nombre que quiera) y se elige en los ajustes. La carpeta de ejemplo (<code>.raspydarts</code>) está en la release «Dossier .raspydarts exemple» del repositorio GitHub.',
  'menu-title': 'Menú', 'screen-main': 'Menú principal', 'screen-miscellaneous': 'Varios', 'screen-settings': 'Ajustes',
  'screen-categories': 'Categorías', 'screen-games': 'Lista de juegos', 'screen-options': 'Opciones de un juego', 'screen-players': 'Jugadores',
  'f-title': 'Título', 'f-subtitle': 'Subtítulo', 'f-text': 'Texto',
  'f-text-hint': 'Una clave de traducción del juego (game-type-menu…) o su texto. Vacío: el del juego.',
  'f-size': 'Tamaño (parte de la altura)', 'f-size-px': 'Tamaño (píxeles)', 'f-font': 'Fuente', 'f-color': 'Color', 'f-band': 'Banda detrás', 'f-bold': 'Negrita',
  'f-background': 'Fondo', 'f-menu-background': 'Fondo de la pantalla', 'f-image': 'Imagen', 'f-fit': 'Relleno', 'f-position': 'Posición',
  'f-opacity': 'Opacidad (0 a 1)', 'f-slice': 'Bordes conservados (9-slice)',
  'fit-stretch': 'Estirada', 'fit-cover': 'Cubre (recortada)', 'fit-contain': 'Entera', 'fit-center': 'Tamaño elegido', 'fit-tile': 'Mosaico', 'fit-slice': '9-slice',
  'pos-center': 'Centro', 'pos-top': 'Arriba', 'pos-bottom': 'Abajo', 'pos-left': 'Izquierda', 'pos-right': 'Derecha',
  'pos-top_left': 'Arriba izquierda', 'pos-top_right': 'Arriba derecha', 'pos-bottom_left': 'Abajo izquierda', 'pos-bottom_right': 'Abajo derecha',
  'f-style': 'Estilo de los botones', 'f-style-hint': '«classic»: los botones de siempre. Cree un estilo en «Estilos de los botones».',
  'f-style-hint-game': 'Un estilo distinto de «classic» da sus colores, forma y fuente a esta pantalla (y mosaicos a la lista de juegos).',
  'f-layout-title': 'Disposición', 'f-layout': 'Ordenación', 'layout-list': 'Lista', 'layout-grid': 'Cuadrícula', 'layout-tiles': 'Mosaicos',
  'f-columns': 'Columnas', 'f-overflow': 'Demasiados botones', 'overflow-pages': 'Páginas', 'overflow-scroll': 'Desplazamiento',
  'f-align': 'Alineación vertical', 'align-center': 'Centrado', 'align-top': 'Arriba',
  'f-area': 'Zona de los botones', 'f-button-size': 'Tamaño de los botones', 'f-size-width': 'Anchura (parte de la columna)', 'f-gap': 'Separación entre botones',
  'u-x': 'X', 'u-y': 'Y', 'u-width': 'Anchura', 'u-height': 'Altura',
  'f-shortcuts': 'Atajos (F1…)', 'f-sc-hide': 'No mostrarlos (siguen activos)', 'f-sc-format': 'Formato ({key}: la tecla)',
  'f-size-part': 'Tamaño (parte del botón)', 'f-info': 'Información y memoria', 'f-show-version': 'Versión abajo a la derecha',
  'info-version': 'Versión completa (arriba a la izquierda)', 'info-rpi_version': 'Modelo de Raspberry', 'info-ips': 'Direcciones IP',
  'f-remember': 'Volver a abrir en el último botón elegido',
  'buttons-title': 'Botones del menú', 'btn-add': 'Añadir', 'btn-del': 'Borrar', 'btn-reset': 'Menú del juego',
  'reset-confirm': '¿Devolver este menú tal como lo da el juego?', 'new-button': 'Nuevo botón',
  'tag-hidden': 'oculto', 'tag-footer': 'abajo', 'tag-placed': 'colocado',
  'f-action': 'Acción', 'g-actions': 'Pantallas del juego', 'g-menus': 'Menús', 'g-categories': 'Categoría de juegos', 'g-games': 'Un juego (jugadores, luego sus opciones)',
  'g-favorites': 'Favorito numerado', 'favorite': 'Favorito',
  'cat-classic': 'Clásicos', 'cat-fun': 'Fun', 'cat-sport': 'Deportes', 'cat-favorites': 'Favoritos',
  'f-id': 'Nombre del botón', 'f-id-hint': 'Opcional: sirve al modo exposición y para cambiar un solo botón.',
  'f-button-text-hint': 'Vacío: el texto del juego para esta acción.', 'f-shortcut': 'Atajos',
  'f-shortcut-hint': 'F1…F12, una letra, enter, escape, btn:validate, dart:S20… Varios: separados por comas.',
  'f-visible': 'Visible (oculto: accesible por su atajo)', 'f-exhibition': 'Visible en modo exposición',
  'f-confirm': 'Confirmación', 'f-confirm-hint': 'Texto de una pregunta Sí / No antes de la acción (vacío: ninguna).',
  'f-space-before': 'Espacio encima (en botones)', 'f-footer': 'Botón de abajo',
  'f-logo': 'Logo (mosaicos clásicos)', 'f-logo-hint': 'Una imagen de logos_menu del tema (menu_classic…).', 'f-icon': 'Icono (imagen)',
  'f-place': 'Colocación libre', 'f-place-on': 'Colocar este botón libremente', 'f-anchor': 'Punto de colocación',
  'f-place-hint': 'Consejo: arrastre el botón en la vista previa.',
  'f-button-look': 'Aspecto de este botón solo', 'f-button-color-hint': 'Color de fondo de este botón.', 'f-shape': 'Forma',
  'shape-rounded': 'Redondeada', 'shape-rectangle': 'Rectángulo', 'shape-pill': 'Píldora', 'shape-none': 'Solo texto',
  'styles-title': 'Estilos de los botones', 'styles-hint': 'Un estilo describe el aspecto de los botones; un menú o un botón lo elige por su nombre.',
  'style-add': 'Nuevo estilo', 'styles-none': 'Ningún estilo: los menús conservan los botones de siempre.', 'style-name-ask': 'Nombre del nuevo estilo:',
  'style-del-confirm': '¿Borrar el estilo «{name}»?', 'f-radius': 'Redondeo (parte de la altura)', 'f-border-width': 'Borde (grosor)',
  'f-border-color': 'Color del borde', 'f-shadow': 'Sombra', 'f-text-look': 'Texto', 'f-text-align': 'Alineación', 'f-text-shadow': 'Sombra del texto',
  'f-icon-look': 'Icono', 'state-selected': 'Botón elegido', 'state-disabled': 'Botón inactivo', 'state-pressed': 'Botón pulsado',
  'f-text-color': 'Color del texto', 'f-scale': 'Ampliación (1 = ninguna)',
  'images-title': 'Sus imágenes', 'images-hint': 'Se quedan en su ordenador. Cópielas en la máquina en <code>~/.raspydarts/images/menus/</code>.',
  'yaml-title': 'Archivo menus.yaml', 'yaml-hint': 'Lo que contendrá el archivo: solo lo que cambia respecto a los menús del juego.',
  'yaml-header': 'Menús de RaspyDarts, hechos con la página «Personalizar los menús»',
  'download-images': 'Copie también estas imágenes en ~/.raspydarts de la máquina, conservando su ruta:\n{list}',
  'not-menus': 'no es un archivo de menús', 'open-error': 'Archivo ilegible:', 'draw-error': 'Vista previa imposible:',
  'preview-size': 'Vista previa en', 'fav-games': 'Hay juegos favoritos', 'preview-hint': 'Haga clic en un botón para editarlo; flechas para cambiar de botón.',
  'footer': 'RaspyDarts — el archivo de menús está descrito en docs/menu/menus.md del repositorio.'
},
it: {
  'menu-install': 'Installazione', 'menu-custom': 'Personalizzare i menu', 'menu-site': 'Sito',
  'intro-title': 'Personalizzare i menu della macchina',
  'intro': 'Regolate i menu e il loro aspetto: l’anteprima mostra la macchina come sarà. Il <code>menus.yaml</code> ottenuto si copia nella cartella <code>~/.raspydarts</code> della macchina. Niente viene inviato su Internet; il vostro lavoro resta in questo browser.',
  'new-file': 'Ripartire dai menu del gioco', 'open-file': 'Aprire un menus.yaml', 'download': 'Scaricare menus.yaml',
  'new-confirm': 'Cancellare le vostre impostazioni e ripartire dai menu del gioco?',
  'screen-title': 'Schermo e primo menu', 'resolution-mode': 'Risoluzione dello schermo',
  'res-auto': 'Posizionamento automatico (va bene per ogni schermo)', 'res-known': 'Conosco la mia risoluzione',
  'res-other': 'Altra…', 'res-auto-hint': 'Posizioni e dimensioni in % dello schermo: cambiate la dimensione dell’anteprima per verificare che tutto ci stia.',
  'res-known-hint': 'Posizioni e dimensioni in pixel di {w} × {h}. Su un altro schermo vengono ridimensionate.',
  'start': 'Primo schermo', 'start-hint': 'Le opzioni «Non mostrare il menu principale» e «Mostrare solo i giochi preferiti» restano prioritarie.',
  'start-main': 'Il menu principale', 'start-local': 'La scelta dei giocatori (partita semplice)', 'start-category': 'I giocatori poi la categoria',
  'start-game': 'I giocatori poi il gioco',
  'theme-title': 'Tema dell’anteprima', 'theme-own': 'Il mio tema (cartella da caricare)', 'own-theme-load': 'Cartella del vostro tema',
  'own-theme-info': 'Tema «{name}»: {images} immagini, {colors} colori.',
  'theme-note': 'Il file non contiene il tema. Un tema va in <code>~/.raspydarts/themes/&lt;nome&gt;</code> della macchina (il nome che volete), poi si sceglie nelle impostazioni. La cartella di esempio (<code>.raspydarts</code>) è nella release «Dossier .raspydarts exemple» del repository GitHub.',
  'menu-title': 'Menu', 'screen-main': 'Menu principale', 'screen-miscellaneous': 'Varie', 'screen-settings': 'Impostazioni',
  'screen-categories': 'Categorie', 'screen-games': 'Lista dei giochi', 'screen-options': 'Opzioni di un gioco', 'screen-players': 'Giocatori',
  'f-title': 'Titolo', 'f-subtitle': 'Sottotitolo', 'f-text': 'Testo',
  'f-text-hint': 'Una chiave di traduzione del gioco (game-type-menu…) o il vostro testo. Vuoto: quello del gioco.',
  'f-size': 'Dimensione (parte dell’altezza)', 'f-size-px': 'Dimensione (pixel)', 'f-font': 'Carattere', 'f-color': 'Colore', 'f-band': 'Fascia dietro', 'f-bold': 'Grassetto',
  'f-background': 'Sfondo', 'f-menu-background': 'Sfondo dello schermo', 'f-image': 'Immagine', 'f-fit': 'Riempimento', 'f-position': 'Posizione',
  'f-opacity': 'Opacità (da 0 a 1)', 'f-slice': 'Bordi conservati (9-slice)',
  'fit-stretch': 'Stirata', 'fit-cover': 'Copre (ritagliata)', 'fit-contain': 'Intera', 'fit-center': 'Dimensione scelta', 'fit-tile': 'Mosaico', 'fit-slice': '9-slice',
  'pos-center': 'Centro', 'pos-top': 'Alto', 'pos-bottom': 'Basso', 'pos-left': 'Sinistra', 'pos-right': 'Destra',
  'pos-top_left': 'Alto sinistra', 'pos-top_right': 'Alto destra', 'pos-bottom_left': 'Basso sinistra', 'pos-bottom_right': 'Basso destra',
  'f-style': 'Stile dei pulsanti', 'f-style-hint': '«classic»: i pulsanti di sempre. Create uno stile in «Stili dei pulsanti».',
  'f-style-hint-game': 'Uno stile diverso da «classic» dà i suoi colori, la forma e il carattere a questo schermo (e riquadri alla lista dei giochi).',
  'f-layout-title': 'Disposizione', 'f-layout': 'Ordinamento', 'layout-list': 'Lista', 'layout-grid': 'Griglia', 'layout-tiles': 'Riquadri',
  'f-columns': 'Colonne', 'f-overflow': 'Troppi pulsanti', 'overflow-pages': 'Pagine', 'overflow-scroll': 'Scorrimento',
  'f-align': 'Allineamento verticale', 'align-center': 'Centrato', 'align-top': 'In alto',
  'f-area': 'Zona dei pulsanti', 'f-button-size': 'Dimensione dei pulsanti', 'f-size-width': 'Larghezza (parte della colonna)', 'f-gap': 'Spazio tra i pulsanti',
  'u-x': 'X', 'u-y': 'Y', 'u-width': 'Larghezza', 'u-height': 'Altezza',
  'f-shortcuts': 'Scorciatoie (F1…)', 'f-sc-hide': 'Non mostrarle (restano attive)', 'f-sc-format': 'Formato ({key}: il tasto)',
  'f-size-part': 'Dimensione (parte del pulsante)', 'f-info': 'Informazioni e memoria', 'f-show-version': 'Versione in basso a destra',
  'info-version': 'Versione completa (in alto a sinistra)', 'info-rpi_version': 'Modello del Raspberry', 'info-ips': 'Indirizzi IP',
  'f-remember': 'Riaprire sull’ultimo pulsante scelto',
  'buttons-title': 'Pulsanti del menu', 'btn-add': 'Aggiungere', 'btn-del': 'Eliminare', 'btn-reset': 'Menu del gioco',
  'reset-confirm': 'Rimettere questo menu come lo fornisce il gioco?', 'new-button': 'Nuovo pulsante',
  'tag-hidden': 'nascosto', 'tag-footer': 'in basso', 'tag-placed': 'posizionato',
  'f-action': 'Azione', 'g-actions': 'Schermi del gioco', 'g-menus': 'Menu', 'g-categories': 'Categoria di giochi', 'g-games': 'Un gioco (giocatori, poi le sue opzioni)',
  'g-favorites': 'Preferito numerato', 'favorite': 'Preferito',
  'cat-classic': 'Classici', 'cat-fun': 'Fun', 'cat-sport': 'Sport', 'cat-favorites': 'Preferiti',
  'f-id': 'Nome del pulsante', 'f-id-hint': 'Facoltativo: serve alla modalità esposizione e per cambiare un solo pulsante.',
  'f-button-text-hint': 'Vuoto: il testo del gioco per questa azione.', 'f-shortcut': 'Scorciatoie',
  'f-shortcut-hint': 'F1…F12, una lettera, enter, escape, btn:validate, dart:S20… Più di una: separate da virgole.',
  'f-visible': 'Visibile (nascosto: raggiungibile con la sua scorciatoia)', 'f-exhibition': 'Visibile in modalità esposizione',
  'f-confirm': 'Conferma', 'f-confirm-hint': 'Testo di una domanda Sì / No prima dell’azione (vuoto: nessuna).',
  'f-space-before': 'Spazio sopra (in pulsanti)', 'f-footer': 'Pulsante in basso',
  'f-logo': 'Logo (riquadri classici)', 'f-logo-hint': 'Un’immagine di logos_menu del tema (menu_classic…).', 'f-icon': 'Icona (immagine)',
  'f-place': 'Posizionamento libero', 'f-place-on': 'Posizionare liberamente questo pulsante', 'f-anchor': 'Punto di posizionamento',
  'f-place-hint': 'Suggerimento: trascinate il pulsante nell’anteprima.',
  'f-button-look': 'Aspetto di questo solo pulsante', 'f-button-color-hint': 'Colore di sfondo di questo pulsante.', 'f-shape': 'Forma',
  'shape-rounded': 'Arrotondata', 'shape-rectangle': 'Rettangolo', 'shape-pill': 'Pillola', 'shape-none': 'Solo testo',
  'styles-title': 'Stili dei pulsanti', 'styles-hint': 'Uno stile descrive l’aspetto dei pulsanti; un menu o un pulsante lo sceglie con il suo nome.',
  'style-add': 'Nuovo stile', 'styles-none': 'Nessuno stile: i menu conservano i pulsanti di sempre.', 'style-name-ask': 'Nome del nuovo stile:',
  'style-del-confirm': 'Eliminare lo stile «{name}»?', 'f-radius': 'Arrotondamento (parte dell’altezza)', 'f-border-width': 'Bordo (spessore)',
  'f-border-color': 'Colore del bordo', 'f-shadow': 'Ombra', 'f-text-look': 'Testo', 'f-text-align': 'Allineamento', 'f-text-shadow': 'Ombra del testo',
  'f-icon-look': 'Icona', 'state-selected': 'Pulsante scelto', 'state-disabled': 'Pulsante inattivo', 'state-pressed': 'Pulsante premuto',
  'f-text-color': 'Colore del testo', 'f-scale': 'Ingrandimento (1 = nessuno)',
  'images-title': 'Le vostre immagini', 'images-hint': 'Restano sul vostro computer. Copiatele sulla macchina in <code>~/.raspydarts/images/menus/</code>.',
  'yaml-title': 'File menus.yaml', 'yaml-hint': 'Ciò che conterrà il file: solo ciò che cambia rispetto ai menu del gioco.',
  'yaml-header': 'Menu di RaspyDarts, fatti con la pagina «Personalizzare i menu»',
  'download-images': 'Copiate anche queste immagini in ~/.raspydarts della macchina, conservando il loro percorso:\n{list}',
  'not-menus': 'non è un file di menu', 'open-error': 'File illeggibile:', 'draw-error': 'Anteprima impossibile:',
  'preview-size': 'Anteprima in', 'fav-games': 'Ci sono giochi preferiti', 'preview-hint': 'Cliccate un pulsante per modificarlo; frecce per cambiare pulsante.',
  'footer': 'RaspyDarts — il file dei menu è descritto in docs/menu/menus.md del repository.'
}
};
// Editeur par selection (panneau selon ce qui est clique dans l'apercu)
Object.assign(T.fr, {
  'tab-edit': 'Écran et boutons', 'tab-file': 'Fichier et réglages', 'undo': '↶ Annuler',
  'sel-screen': 'Écran : {name}', 'sel-screen-hint': 'Cliquez un bouton de l’aperçu pour le modifier ; cliquez à côté des boutons pour revenir ici.',
  'sel-button': 'Bouton : {name}', 'back-screen': '← Retour à l’écran',
  'drawing-classic': 'Dessin classique du thème. Changer la disposition, ou déplacer un bouton, passe au dessin par la disposition.',
  'f-rows': 'Lignes', 'fit-area': 'Remplir la zone', 'f-size': 'Taille (% de la hauteur)',
  'fit-notice': 'Les boutons ont été réduits pour tenir sur un seul écran.',
  'area-hint': 'Ou faites glisser la zone en pointillés (son bord) et ses poignées dans l’aperçu.',
  'layout-remove': 'Revenir au dessin classique', 'layout-remove-confirm': 'Retirer la disposition et les placements libres de cet écran ?',
  'sc-box': 'Couleur de la case', 'sc-text': 'Couleur de la touche', 'sc-nobox': 'Sans case (la touche seule)',
  'pos-title': 'Position et taille', 'pos-free-hint': 'Placé librement : faites-le glisser, et ses poignées pour le redimensionner.',
  'pos-grid-hint': 'Rangé par la disposition de l’écran. Faites-le glisser pour le placer où vous voulez ; ses poignées changent sa taille.',
  'pos-back-grid': 'Remettre dans la disposition', 'order': 'Ordre', 'look-title': 'Aspect',
  'scope-one': 'Ce bouton', 'scope-all': 'Tous les boutons de l’écran',
  'scope-hint-one': 'Les changements ne valent que pour ce bouton.',
  'scope-hint-all': 'Les changements valent pour tous les boutons de l’écran (style « {style} »).',
  'scope-shared': 'Ce style sert aussi à : {list}.',
  'look-footer': 'Bouton du bas de l’écran : il garde l’aspect du thème tant qu’on ne lui en donne pas un ici.', 'more': 'Plus de réglages',
  'ask-resize': 'Appliquer cette taille à tous les boutons de la disposition ?',
  'ask-resize-sub': 'Non : seul ce bouton prend cette taille, et il devient placé librement.',
  'yes': 'Oui', 'no': 'Non', 'cancel': 'Annuler', 'btn-reset': 'Remettre l’écran du jeu',
  'game-screen-hint': 'Écran du jeu : ses boutons sont ceux du jeu. Réglez son style, son titre et son fond.',
  'preview-hint': 'Cliquez un bouton pour le sélectionner, glissez-le pour le déplacer (Alt : sans aimant), tirez ses poignées pour le redimensionner. Ctrl+Z : annuler.',
  'f-screen-style': 'Style des boutons de cet écran'
});
Object.assign(T.en, {
  'tab-edit': 'Screen and buttons', 'tab-file': 'File and settings', 'undo': '↶ Undo',
  'sel-screen': 'Screen: {name}', 'sel-screen-hint': 'Click a button of the preview to change it; click beside the buttons to come back here.',
  'sel-button': 'Button: {name}', 'back-screen': '← Back to the screen',
  'drawing-classic': 'Classic drawing of the theme. Changing the layout, or moving a button, switches to the drawing by the layout.',
  'f-rows': 'Rows', 'fit-area': 'Fill the area', 'f-size': 'Size (% of the height)',
  'fit-notice': 'The buttons were made smaller to fit on one screen.',
  'area-hint': 'Or drag the dotted area (its edge) and its handles in the preview.',
  'layout-remove': 'Back to the classic drawing', 'layout-remove-confirm': 'Remove the layout and the free placements of this screen?',
  'sc-box': 'Colour of the box', 'sc-text': 'Colour of the key', 'sc-nobox': 'No box (the key alone)',
  'pos-title': 'Position and size', 'pos-free-hint': 'Placed freely: drag it, and its handles to resize it.',
  'pos-grid-hint': 'Arranged by the layout of the screen. Drag it to put it where you want; its handles change its size.',
  'pos-back-grid': 'Put back in the layout', 'order': 'Order', 'look-title': 'Look',
  'scope-one': 'This button', 'scope-all': 'All the buttons of the screen',
  'scope-hint-one': 'Changes apply to this button only.',
  'scope-hint-all': 'Changes apply to all the buttons of the screen (style “{style}”).',
  'scope-shared': 'This style is also used by: {list}.',
  'look-footer': 'Bottom button of the screen: it keeps the look of the theme until it is given one here.', 'more': 'More settings',
  'ask-resize': 'Apply this size to all the buttons of the layout?',
  'ask-resize-sub': 'No: only this button takes this size, and it becomes placed freely.',
  'yes': 'Yes', 'no': 'No', 'cancel': 'Cancel', 'btn-reset': 'Back to the game’s screen',
  'game-screen-hint': 'Screen of the game: its buttons are the game’s. Set its style, its title and its background.',
  'preview-hint': 'Click a button to select it, drag it to move it, pull its handles to resize it. Ctrl+Z: undo.',
  'f-screen-style': 'Style of the buttons of this screen'
});
Object.assign(T.de, {
  'tab-edit': 'Bildschirm und Tasten', 'tab-file': 'Datei und Einstellungen', 'undo': '↶ Rückgängig',
  'sel-screen': 'Bildschirm: {name}', 'sel-screen-hint': 'Eine Taste der Vorschau anklicken, um sie zu ändern; neben die Tasten klicken, um hierher zurückzukehren.',
  'sel-button': 'Taste: {name}', 'back-screen': '← Zurück zum Bildschirm',
  'drawing-classic': 'Klassische Darstellung des Themas. Eine Änderung der Anordnung oder das Verschieben einer Taste wechselt zur Darstellung nach Anordnung.',
  'f-rows': 'Zeilen', 'fit-area': 'Bereich füllen', 'f-size': 'Größe (% der Höhe)',
  'fit-notice': 'Die Tasten wurden verkleinert, damit sie auf einen Bildschirm passen.',
  'area-hint': 'Oder den gestrichelten Bereich (seinen Rand) und seine Griffe in der Vorschau ziehen.',
  'layout-remove': 'Zurück zur klassischen Darstellung', 'layout-remove-confirm': 'Anordnung und freie Platzierungen dieses Bildschirms entfernen?',
  'sc-box': 'Farbe des Kästchens', 'sc-text': 'Farbe der Taste', 'sc-nobox': 'Ohne Kästchen (nur die Taste)',
  'pos-title': 'Position und Größe', 'pos-free-hint': 'Frei platziert: ziehen, und an den Griffen die Größe ändern.',
  'pos-grid-hint': 'Von der Anordnung des Bildschirms platziert. Ziehen, um sie beliebig zu platzieren; die Griffe ändern ihre Größe.',
  'pos-back-grid': 'Zurück in die Anordnung', 'order': 'Reihenfolge', 'look-title': 'Aussehen',
  'scope-one': 'Diese Taste', 'scope-all': 'Alle Tasten des Bildschirms',
  'scope-hint-one': 'Änderungen gelten nur für diese Taste.',
  'scope-hint-all': 'Änderungen gelten für alle Tasten des Bildschirms (Stil „{style}“).',
  'scope-shared': 'Dieser Stil dient auch: {list}.',
  'look-footer': 'Untere Taste des Bildschirms: sie behält das Aussehen des Themas, bis sie hier ein eigenes bekommt.', 'more': 'Weitere Einstellungen',
  'ask-resize': 'Diese Größe auf alle Tasten der Anordnung anwenden?',
  'ask-resize-sub': 'Nein: nur diese Taste bekommt diese Größe und wird frei platziert.',
  'yes': 'Ja', 'no': 'Nein', 'cancel': 'Abbrechen', 'btn-reset': 'Bildschirm des Spiels wiederherstellen',
  'game-screen-hint': 'Bildschirm des Spiels: seine Tasten sind die des Spiels. Stil, Titel und Hintergrund einstellen.',
  'preview-hint': 'Taste anklicken zum Auswählen, ziehen zum Verschieben, an den Griffen die Größe ändern. Strg+Z: rückgängig.',
  'f-screen-style': 'Stil der Tasten dieses Bildschirms'
});
Object.assign(T.es, {
  'tab-edit': 'Pantalla y botones', 'tab-file': 'Archivo y ajustes', 'undo': '↶ Deshacer',
  'sel-screen': 'Pantalla: {name}', 'sel-screen-hint': 'Haga clic en un botón de la vista previa para cambiarlo; haga clic junto a los botones para volver aquí.',
  'sel-button': 'Botón: {name}', 'back-screen': '← Volver a la pantalla',
  'drawing-classic': 'Dibujo clásico del tema. Cambiar la disposición, o mover un botón, pasa al dibujo por la disposición.',
  'f-rows': 'Filas', 'fit-area': 'Llenar la zona', 'f-size': 'Tamaño (% de la altura)',
  'fit-notice': 'Los botones se han reducido para caber en una sola pantalla.',
  'area-hint': 'O arrastre la zona punteada (su borde) y sus tiradores en la vista previa.',
  'layout-remove': 'Volver al dibujo clásico', 'layout-remove-confirm': '¿Quitar la disposición y las colocaciones libres de esta pantalla?',
  'sc-box': 'Color de la casilla', 'sc-text': 'Color de la tecla', 'sc-nobox': 'Sin casilla (la tecla sola)',
  'pos-title': 'Posición y tamaño', 'pos-free-hint': 'Colocado libremente: arrástrelo, y sus tiradores para cambiar su tamaño.',
  'pos-grid-hint': 'Colocado por la disposición de la pantalla. Arrástrelo para ponerlo donde quiera; sus tiradores cambian su tamaño.',
  'pos-back-grid': 'Devolver a la disposición', 'order': 'Orden', 'look-title': 'Aspecto',
  'scope-one': 'Este botón', 'scope-all': 'Todos los botones de la pantalla',
  'scope-hint-one': 'Los cambios valen solo para este botón.',
  'scope-hint-all': 'Los cambios valen para todos los botones de la pantalla (estilo «{style}»).',
  'scope-shared': 'Este estilo sirve también a: {list}.',
  'look-footer': 'Botón de abajo de la pantalla: conserva el aspecto del tema hasta que se le dé uno aquí.', 'more': 'Más ajustes',
  'ask-resize': '¿Aplicar este tamaño a todos los botones de la disposición?',
  'ask-resize-sub': 'No: solo este botón toma este tamaño, y pasa a estar colocado libremente.',
  'yes': 'Sí', 'no': 'No', 'cancel': 'Cancelar', 'btn-reset': 'Restablecer la pantalla del juego',
  'game-screen-hint': 'Pantalla del juego: sus botones son los del juego. Ajuste su estilo, su título y su fondo.',
  'preview-hint': 'Haga clic en un botón para seleccionarlo, arrástrelo para moverlo, tire de sus tiradores para cambiar su tamaño. Ctrl+Z: deshacer.',
  'f-screen-style': 'Estilo de los botones de esta pantalla'
});
Object.assign(T.it, {
  'tab-edit': 'Schermo e pulsanti', 'tab-file': 'File e impostazioni', 'undo': '↶ Annulla',
  'sel-screen': 'Schermo: {name}', 'sel-screen-hint': 'Cliccate un pulsante dell’anteprima per modificarlo; cliccate accanto ai pulsanti per tornare qui.',
  'sel-button': 'Pulsante: {name}', 'back-screen': '← Torna allo schermo',
  'drawing-classic': 'Disegno classico del tema. Cambiare la disposizione, o spostare un pulsante, passa al disegno secondo la disposizione.',
  'f-rows': 'Righe', 'fit-area': 'Riempire la zona', 'f-size': 'Dimensione (% dell’altezza)',
  'fit-notice': 'I pulsanti sono stati rimpiccioliti per stare in un solo schermo.',
  'area-hint': 'Oppure trascinate la zona tratteggiata (il suo bordo) e le sue maniglie nell’anteprima.',
  'layout-remove': 'Tornare al disegno classico', 'layout-remove-confirm': 'Togliere la disposizione e i posizionamenti liberi di questo schermo?',
  'sc-box': 'Colore della casella', 'sc-text': 'Colore del tasto', 'sc-nobox': 'Senza casella (solo il tasto)',
  'pos-title': 'Posizione e dimensione', 'pos-free-hint': 'Posizionato liberamente: trascinatelo, e le sue maniglie per ridimensionarlo.',
  'pos-grid-hint': 'Posizionato dalla disposizione dello schermo. Trascinatelo per metterlo dove volete; le sue maniglie cambiano la sua dimensione.',
  'pos-back-grid': 'Rimettere nella disposizione', 'order': 'Ordine', 'look-title': 'Aspetto',
  'scope-one': 'Questo pulsante', 'scope-all': 'Tutti i pulsanti dello schermo',
  'scope-hint-one': 'Le modifiche valgono solo per questo pulsante.',
  'scope-hint-all': 'Le modifiche valgono per tutti i pulsanti dello schermo (stile «{style}»).',
  'scope-shared': 'Questo stile serve anche a: {list}.',
  'look-footer': 'Pulsante in basso dello schermo: mantiene l’aspetto del tema finché non gliene viene dato uno qui.', 'more': 'Altre impostazioni',
  'ask-resize': 'Applicare questa dimensione a tutti i pulsanti della disposizione?',
  'ask-resize-sub': 'No: solo questo pulsante prende questa dimensione, e diventa posizionato liberamente.',
  'yes': 'Sì', 'no': 'No', 'cancel': 'Annulla', 'btn-reset': 'Ripristinare lo schermo del gioco',
  'game-screen-hint': 'Schermo del gioco: i suoi pulsanti sono quelli del gioco. Regolate il suo stile, il titolo e lo sfondo.',
  'preview-hint': 'Cliccate un pulsante per selezionarlo, trascinatelo per spostarlo, tirate le sue maniglie per ridimensionarlo. Ctrl+Z: annulla.',
  'f-screen-style': 'Stile dei pulsanti di questo schermo'
});
// Raccourcis selon le theme, texte a la taille du bouton
Object.assign(T.fr, { 'f-sc-show': 'Afficher les raccourcis (par défaut : comme le thème)', 'f-text-auto': 'Taille selon le bouton (comme les boutons classiques)' });
Object.assign(T.en, { 'f-sc-show': 'Show the shortcuts (default: as the theme)', 'f-text-auto': 'Size following the button (as the classic buttons)' });
Object.assign(T.de, { 'f-sc-show': 'Tastenkürzel anzeigen (Standard: wie das Thema)', 'f-text-auto': 'Größe nach der Taste (wie die klassischen Tasten)' });
Object.assign(T.es, { 'f-sc-show': 'Mostrar los atajos (por defecto: como el tema)', 'f-text-auto': 'Tamaño según el botón (como los botones clásicos)' });
Object.assign(T.it, { 'f-sc-show': 'Mostrare le scorciatoie (predefinito: come il tema)', 'f-text-auto': 'Dimensione secondo il pulsante (come i pulsanti classici)' });
// Boutons sur plusieurs cases (span)
Object.assign(T.fr, { 'ask-resize-sub': 'Non : seul ce bouton prend cette taille, en cases entières de la disposition ; les autres boutons se rangent autour.', 'f-span': 'Cases occupées dans la disposition', 'span-columns': 'Colonnes', 'span-rows': 'Lignes', 'span-label': '{c} × {r} case(s)' });
Object.assign(T.en, { 'ask-resize-sub': 'No: only this button takes this size, in whole cells of the layout; the other buttons arrange around it.', 'f-span': 'Cells taken in the layout', 'span-columns': 'Columns', 'span-rows': 'Rows', 'span-label': '{c} × {r} cell(s)' });
Object.assign(T.de, { 'ask-resize-sub': 'Nein: nur diese Taste bekommt diese Größe, in ganzen Feldern der Anordnung; die anderen Tasten ordnen sich darum herum an.', 'f-span': 'Belegte Felder der Anordnung', 'span-columns': 'Spalten', 'span-rows': 'Zeilen', 'span-label': '{c} × {r} Feld(er)' });
Object.assign(T.es, { 'ask-resize-sub': 'No: solo este botón toma este tamaño, en casillas enteras de la disposición; los demás botones se colocan alrededor.', 'f-span': 'Casillas ocupadas en la disposición', 'span-columns': 'Columnas', 'span-rows': 'Filas', 'span-label': '{c} × {r} casilla(s)' });
Object.assign(T.it, { 'ask-resize-sub': 'No: solo questo pulsante prende questa dimensione, in caselle intere della disposizione; gli altri pulsanti si dispongono intorno.', 'f-span': 'Caselle occupate nella disposizione', 'span-columns': 'Colonne', 'span-rows': 'Righe', 'span-label': '{c} × {r} casella/e' });
// Cases fixes et reperes d'alignement
Object.assign(T.fr, { 'pos-grid-hint': 'Rangé par la disposition de l’écran. Glissez-le sur une case de la zone (en vert) pour l’y fixer, ou hors de la zone pour le placer où vous voulez ; ses poignées changent sa taille.', 'cell-title': 'Case fixe dans la disposition', 'cell-row': 'Ligne', 'cell-column': 'Colonne', 'cell-free': 'Laisser se ranger avec les autres', 'guide-center': 'centre' });
Object.assign(T.en, { 'pos-grid-hint': 'Arranged by the layout of the screen. Drag it onto a cell of the area (in green) to fix it there, or out of the area to put it where you want; its handles change its size.', 'cell-title': 'Fixed cell in the layout', 'cell-row': 'Row', 'cell-column': 'Column', 'cell-free': 'Let it flow with the others', 'guide-center': 'centre' });
Object.assign(T.de, { 'pos-grid-hint': 'Von der Anordnung des Bildschirms platziert. Auf ein Feld des Bereichs ziehen (grün), um sie dort festzulegen, oder aus dem Bereich heraus, um sie frei zu platzieren; die Griffe ändern ihre Größe.', 'cell-title': 'Festes Feld in der Anordnung', 'cell-row': 'Zeile', 'cell-column': 'Spalte', 'cell-free': 'Mit den anderen anordnen lassen', 'guide-center': 'Mitte' });
Object.assign(T.es, { 'pos-grid-hint': 'Colocado por la disposición de la pantalla. Arrástrelo a una casilla de la zona (en verde) para fijarlo ahí, o fuera de la zona para ponerlo donde quiera; sus tiradores cambian su tamaño.', 'cell-title': 'Casilla fija en la disposición', 'cell-row': 'Fila', 'cell-column': 'Columna', 'cell-free': 'Dejar que se coloque con los demás', 'guide-center': 'centro' });
Object.assign(T.it, { 'pos-grid-hint': 'Posizionato dalla disposizione dello schermo. Trascinatelo su una casella della zona (in verde) per fissarlo lì, o fuori dalla zona per metterlo dove volete; le sue maniglie cambiano la dimensione.', 'cell-title': 'Casella fissa nella disposizione', 'cell-row': 'Riga', 'cell-column': 'Colonna', 'cell-free': 'Lasciarlo disporre con gli altri', 'guide-center': 'centro' });
// Zones de boutons, version placee, images chargees, question retenue
Object.assign(T.fr, {"zone-name": "Zone {n}", "zones-title": "Zones de boutons", "zone-add": "Ajouter une zone", "zone-delete": "Supprimer cette zone", "zone-delete-confirm": "Supprimer cette zone ? Ses boutons rejoignent une autre zone.", "zone-hint": "Glissez des boutons dans cette zone (pointillés) pour les y ranger ; son intérieur se glisse pour la déplacer, ses poignées la redimensionnent.", "zones-hint": "Cliquez une zone dans l’aperçu (pointillés) pour régler sa disposition.", "zone-count": "{n} bouton(s)", "zone-only": "Seule zone de l’écran : pour revenir au dessin classique, utilisez le bouton de sa disposition.", "version-title": "Version", "version-hint": "Glissez-la dans l’aperçu ; ses poignées changent sa taille.", "version-reset": "Remettre à sa place habituelle", "version-hide": "Ne plus l’afficher", "version-edit": "Placer la version", "remember-choice": "Se souvenir de mon choix et ne pas me le redemander", "choice-note-all": "Redimensionner un bouton de la disposition : toujours « Oui » (tous les boutons).", "choice-note-one": "Redimensionner un bouton de la disposition : toujours « Non » (lui seul).", "choice-ask-again": "Me le redemander", "image-load": "Charger…", "image-copy": "N’oubliez pas de copier « {file} » sur la borne dans ~/.raspydarts/{folder}/ (pour tous les thèmes) ou dans ~/.raspydarts/themes/{theme}/{folder}/ (pour ce thème seulement) : sinon l’image n’apparaîtra pas.", "image-missing": "Image absente du thème « {theme} » : copiez « {file} » sur la borne dans ~/.raspydarts/{folder}/ ou ~/.raspydarts/themes/{theme}/{folder}/, sinon elle n’apparaîtra pas.", "f-space-hint": "Espace vide au-dessus de la rangée de ce bouton, en hauteurs de bouton (0 ou vide : aucun).", "span-columns": "Largeur (colonnes)", "span-label": "{c} col. × {r} rangée(s)", "sel-screen-hint": "Cliquez un bouton pour le modifier, une zone de boutons (pointillés) pour régler sa disposition, la version pour la placer ; à côté pour revenir ici."});
Object.assign(T.en, {"zone-name": "Area {n}", "zones-title": "Button areas", "zone-add": "Add an area", "zone-delete": "Delete this area", "zone-delete-confirm": "Delete this area? Its buttons join another area.", "zone-hint": "Drag buttons into this area (dotted) to arrange them there; drag its inside to move it, its handles to resize it.", "zones-hint": "Click an area in the preview (dotted) to set its layout.", "zone-count": "{n} button(s)", "zone-only": "Only area of the screen: to go back to the classic drawing, use the button of its layout.", "version-title": "Version", "version-hint": "Drag it in the preview; its handles change its size.", "version-reset": "Back to its usual place", "version-hide": "Hide it", "version-edit": "Place the version", "remember-choice": "Remember my choice and do not ask again", "choice-note-all": "Resizing a button of the layout: always “Yes” (all the buttons).", "choice-note-one": "Resizing a button of the layout: always “No” (this one only).", "choice-ask-again": "Ask me again", "image-load": "Load…", "image-copy": "Remember to copy “{file}” onto the cabinet in ~/.raspydarts/{folder}/ (for all themes) or in ~/.raspydarts/themes/{theme}/{folder}/ (for this theme only): otherwise the image will not show.", "image-missing": "Image not in the theme “{theme}”: copy “{file}” onto the cabinet in ~/.raspydarts/{folder}/ or ~/.raspydarts/themes/{theme}/{folder}/, otherwise it will not show.", "f-space-hint": "Empty space above the row of this button, in button heights (0 or empty: none).", "span-columns": "Width (columns)", "span-label": "{c} col. × {r} row(s)", "sel-screen-hint": "Click a button to change it, a button area (dotted) to set its layout, the version to place it; beside to come back here."});
Object.assign(T.de, {"zone-name": "Bereich {n}", "zones-title": "Tastenbereiche", "zone-add": "Bereich hinzufügen", "zone-delete": "Diesen Bereich löschen", "zone-delete-confirm": "Diesen Bereich löschen? Seine Tasten kommen in einen anderen Bereich.", "zone-hint": "Tasten in diesen Bereich (gestrichelt) ziehen, um sie dort anzuordnen; sein Inneres ziehen, um ihn zu verschieben, seine Griffe ändern die Größe.", "zones-hint": "Einen Bereich in der Vorschau (gestrichelt) anklicken, um seine Anordnung einzustellen.", "zone-count": "{n} Taste(n)", "zone-only": "Einziger Bereich des Bildschirms: zurück zur klassischen Darstellung über die Taste seiner Anordnung.", "version-title": "Version", "version-hint": "In der Vorschau ziehen; die Griffe ändern ihre Größe.", "version-reset": "Zurück an ihren üblichen Platz", "version-hide": "Nicht mehr anzeigen", "version-edit": "Version platzieren", "remember-choice": "Meine Wahl merken und nicht mehr fragen", "choice-note-all": "Größe einer Taste der Anordnung ändern: immer „Ja“ (alle Tasten).", "choice-note-one": "Größe einer Taste der Anordnung ändern: immer „Nein“ (nur diese).", "choice-ask-again": "Wieder fragen", "image-load": "Laden…", "image-copy": "Vergessen Sie nicht, „{file}“ auf das Gerät nach ~/.raspydarts/{folder}/ (für alle Themen) oder nach ~/.raspydarts/themes/{theme}/{folder}/ (nur dieses Thema) zu kopieren: sonst erscheint das Bild nicht.", "image-missing": "Bild nicht im Thema „{theme}“: „{file}“ auf das Gerät nach ~/.raspydarts/{folder}/ oder ~/.raspydarts/themes/{theme}/{folder}/ kopieren, sonst erscheint es nicht.", "f-space-hint": "Leerer Raum über der Reihe dieser Taste, in Tastenhöhen (0 oder leer: keiner).", "span-columns": "Breite (Spalten)", "span-label": "{c} Sp. × {r} Reihe(n)", "sel-screen-hint": "Eine Taste anklicken, um sie zu ändern, einen Tastenbereich (gestrichelt) für seine Anordnung, die Version, um sie zu platzieren; daneben, um hierher zurückzukehren."});
Object.assign(T.es, {"zone-name": "Zona {n}", "zones-title": "Zonas de botones", "zone-add": "Añadir una zona", "zone-delete": "Borrar esta zona", "zone-delete-confirm": "¿Borrar esta zona? Sus botones pasan a otra zona.", "zone-hint": "Arrastre botones a esta zona (punteada) para colocarlos allí; arrastre su interior para moverla, sus tiradores para cambiar su tamaño.", "zones-hint": "Haga clic en una zona de la vista previa (punteada) para ajustar su disposición.", "zone-count": "{n} botón(es)", "zone-only": "Única zona de la pantalla: para volver al dibujo clásico, use el botón de su disposición.", "version-title": "Versión", "version-hint": "Arrástrela en la vista previa; sus tiradores cambian su tamaño.", "version-reset": "Devolverla a su sitio habitual", "version-hide": "No mostrarla", "version-edit": "Colocar la versión", "remember-choice": "Recordar mi elección y no volver a preguntar", "choice-note-all": "Cambiar el tamaño de un botón de la disposición: siempre «Sí» (todos los botones).", "choice-note-one": "Cambiar el tamaño de un botón de la disposición: siempre «No» (solo él).", "choice-ask-again": "Volver a preguntarme", "image-load": "Cargar…", "image-copy": "No olvide copiar «{file}» en la máquina en ~/.raspydarts/{folder}/ (para todos los temas) o en ~/.raspydarts/themes/{theme}/{folder}/ (solo este tema): si no, la imagen no aparecerá.", "image-missing": "Imagen ausente del tema «{theme}»: copie «{file}» en la máquina en ~/.raspydarts/{folder}/ o ~/.raspydarts/themes/{theme}/{folder}/, si no, no aparecerá.", "f-space-hint": "Espacio vacío encima de la fila de este botón, en alturas de botón (0 o vacío: ninguno).", "span-columns": "Anchura (columnas)", "span-label": "{c} col. × {r} fila(s)", "sel-screen-hint": "Haga clic en un botón para cambiarlo, en una zona de botones (punteada) para su disposición, en la versión para colocarla; al lado para volver aquí."});
Object.assign(T.it, {"zone-name": "Zona {n}", "zones-title": "Zone di pulsanti", "zone-add": "Aggiungere una zona", "zone-delete": "Eliminare questa zona", "zone-delete-confirm": "Eliminare questa zona? I suoi pulsanti passano in un’altra zona.", "zone-hint": "Trascinate pulsanti in questa zona (tratteggiata) per disporli lì; trascinate il suo interno per spostarla, le maniglie per ridimensionarla.", "zones-hint": "Cliccate una zona nell’anteprima (tratteggiata) per regolarne la disposizione.", "zone-count": "{n} pulsante/i", "zone-only": "Unica zona dello schermo: per tornare al disegno classico, usate il pulsante della sua disposizione.", "version-title": "Versione", "version-hint": "Trascinatela nell’anteprima; le maniglie cambiano la dimensione.", "version-reset": "Rimetterla al solito posto", "version-hide": "Non mostrarla più", "version-edit": "Posizionare la versione", "remember-choice": "Ricordare la mia scelta e non chiedere più", "choice-note-all": "Ridimensionare un pulsante della disposizione: sempre «Sì» (tutti i pulsanti).", "choice-note-one": "Ridimensionare un pulsante della disposizione: sempre «No» (solo lui).", "choice-ask-again": "Chiedermelo di nuovo", "image-load": "Caricare…", "image-copy": "Non dimenticate di copiare «{file}» sulla macchina in ~/.raspydarts/{folder}/ (per tutti i temi) o in ~/.raspydarts/themes/{theme}/{folder}/ (solo questo tema): altrimenti l’immagine non apparirà.", "image-missing": "Immagine assente dal tema «{theme}»: copiate «{file}» sulla macchina in ~/.raspydarts/{folder}/ o ~/.raspydarts/themes/{theme}/{folder}/, altrimenti non apparirà.", "f-space-hint": "Spazio vuoto sopra la fila di questo pulsante, in altezze di pulsante (0 o vuoto: nessuno).", "span-columns": "Larghezza (colonne)", "span-label": "{c} col. × {r} fila/e", "sel-screen-hint": "Cliccate un pulsante per modificarlo, una zona di pulsanti (tratteggiata) per la sua disposizione, la versione per posizionarla; accanto per tornare qui."});
// Insertion d'un bouton lache sur une case occupee
Object.assign(T.fr, { 'drop-insert': 'Insérer ici (le reste descend)' });
Object.assign(T.en, { 'drop-insert': 'Insert here (the rest moves down)' });
Object.assign(T.de, { 'drop-insert': 'Hier einfügen (der Rest rückt nach unten)' });
Object.assign(T.es, { 'drop-insert': 'Insertar aquí (el resto baja)' });
Object.assign(T.it, { 'drop-insert': 'Inserire qui (il resto scende)' });
// Mode Basique / Avance, zones copiees, ecarts
Object.assign(T.fr, {"mode-basic": "Basique", "mode-advanced": "Avancé", "zone-compact": "Retirer les lignes vides", "zone-copy": "Copier cette zone", "zone-paste": "Coller la zone copiée ({n} boutons, de « {from} »)", "zone-copied": "Zone copiée ({n} boutons). Ouvrez un autre écran : « Coller la zone copiée » est dans ses zones de boutons.", "f-space-left": "Écart à gauche (en colonnes)", "f-space-left-hint": "Espace vide à gauche de ce bouton, sur sa ligne : 0.25 = un quart de colonne (0 ou vide : aucun).", "f-gap-zone": "Écart entre tous les boutons de la zone", "fav-games": "Aperçu : comme si la borne avait des jeux favoris"});
Object.assign(T.en, {"mode-basic": "Basic", "mode-advanced": "Advanced", "zone-compact": "Remove the empty rows", "zone-copy": "Copy this area", "zone-paste": "Paste the copied area ({n} buttons, from “{from}”)", "zone-copied": "Area copied ({n} buttons). Open another screen: “Paste the copied area” is in its button areas.", "f-space-left": "Space on the left (in columns)", "f-space-left-hint": "Empty space on the left of this button, on its row: 0.25 = a quarter of a column (0 or empty: none).", "f-gap-zone": "Gap between all the buttons of the area", "fav-games": "Preview: as if the cabinet had favourite games"});
Object.assign(T.de, {"mode-basic": "Einfach", "mode-advanced": "Erweitert", "zone-compact": "Leere Zeilen entfernen", "zone-copy": "Diesen Bereich kopieren", "zone-paste": "Kopierten Bereich einfügen ({n} Tasten, aus „{from}“)", "zone-copied": "Bereich kopiert ({n} Tasten). Einen anderen Bildschirm öffnen: „Kopierten Bereich einfügen“ steht bei seinen Tastenbereichen.", "f-space-left": "Abstand links (in Spalten)", "f-space-left-hint": "Leerer Raum links von dieser Taste, in ihrer Reihe: 0.25 = eine Viertelspalte (0 oder leer: keiner).", "f-gap-zone": "Abstand zwischen allen Tasten des Bereichs", "fav-games": "Vorschau: als hätte das Gerät Lieblingsspiele"});
Object.assign(T.es, {"mode-basic": "Básico", "mode-advanced": "Avanzado", "zone-compact": "Quitar las filas vacías", "zone-copy": "Copiar esta zona", "zone-paste": "Pegar la zona copiada ({n} botones, de «{from}»)", "zone-copied": "Zona copiada ({n} botones). Abra otra pantalla: «Pegar la zona copiada» está en sus zonas de botones.", "f-space-left": "Espacio a la izquierda (en columnas)", "f-space-left-hint": "Espacio vacío a la izquierda de este botón, en su fila: 0.25 = un cuarto de columna (0 o vacío: ninguno).", "f-gap-zone": "Espacio entre todos los botones de la zona", "fav-games": "Vista previa: como si la máquina tuviera juegos favoritos"});
Object.assign(T.it, {"mode-basic": "Base", "mode-advanced": "Avanzato", "zone-compact": "Togliere le righe vuote", "zone-copy": "Copiare questa zona", "zone-paste": "Incollare la zona copiata ({n} pulsanti, da «{from}»)", "zone-copied": "Zona copiata ({n} pulsanti). Aprite un altro schermo: «Incollare la zona copiata» è nelle sue zone di pulsanti.", "f-space-left": "Spazio a sinistra (in colonne)", "f-space-left-hint": "Spazio vuoto a sinistra di questo pulsante, nella sua fila: 0.25 = un quarto di colonna (0 o vuoto: nessuno).", "f-gap-zone": "Spazio tra tutti i pulsanti della zona", "fav-games": "Anteprima: come se la macchina avesse giochi preferiti"});
// Ajout d'un bouton (nom et fonction)
Object.assign(T.fr, {"btn-add": "Ajouter un bouton", "new-button-title": "Nouveau bouton", "new-button-name": "Son nom (le texte affiché)"});
Object.assign(T.en, {"btn-add": "Add a button", "new-button-title": "New button", "new-button-name": "Its name (the text shown)"});
Object.assign(T.de, {"btn-add": "Taste hinzufügen", "new-button-title": "Neue Taste", "new-button-name": "Ihr Name (der angezeigte Text)"});
Object.assign(T.es, {"btn-add": "Añadir un botón", "new-button-title": "Botón nuevo", "new-button-name": "Su nombre (el texto mostrado)"});
Object.assign(T.it, {"btn-add": "Aggiungere un pulsante", "new-button-title": "Nuovo pulsante", "new-button-name": "Il suo nome (il testo mostrato)"});
// Menus d'un theme (themes/<theme>/menu/menus.yaml) ; images dans le theme
Object.assign(T.fr, {"theme-title": "Thème de ces menus", "theme-for": "Ces menus sont faits pour ce thème : la borne les lit dans <code>~/.raspydarts/themes/&lt;thème&gt;/menu/menus.yaml</code> quand elle utilise ce thème (« Enregistrer les menus sur la carte » les y met, avec vos images).", "image-copy": "« {file} » ira dans <code>~/.raspydarts/themes/{theme}/images/menus/</code> avec « Enregistrer les menus sur la carte ». Sans la page : copiez-le vous-même à cet endroit, sinon l’image n’apparaîtra pas.", "image-missing": "Image absente du thème « {theme} » : mettez « {file} » sur la borne dans <code>~/.raspydarts/themes/{theme}/{folder}/</code>, sinon elle n’apparaîtra pas."});
Object.assign(T.en, {"theme-title": "Theme of these menus", "theme-for": "These menus are made for this theme: the cabinet reads them in <code>~/.raspydarts/themes/&lt;theme&gt;/menu/menus.yaml</code> when it uses this theme (“Save the menus on the card” puts them there, with your images).", "image-copy": "“{file}” goes into <code>~/.raspydarts/themes/{theme}/images/menus/</code> with “Save the menus on the card”. Without the page: copy it there yourself, otherwise the image will not show.", "image-missing": "Image not in the theme “{theme}”: put “{file}” on the cabinet in <code>~/.raspydarts/themes/{theme}/{folder}/</code>, otherwise it will not show."});
Object.assign(T.de, {"theme-title": "Thema dieser Menüs", "theme-for": "Diese Menüs sind für dieses Thema: das Gerät liest sie in <code>~/.raspydarts/themes/&lt;Thema&gt;/menu/menus.yaml</code>, wenn es dieses Thema verwendet („Menüs auf der Karte speichern“ legt sie dort ab, mit Ihren Bildern).", "image-copy": "„{file}“ kommt mit „Menüs auf der Karte speichern“ nach <code>~/.raspydarts/themes/{theme}/images/menus/</code>. Ohne die Seite: selbst dorthin kopieren, sonst erscheint das Bild nicht.", "image-missing": "Bild nicht im Thema „{theme}“: „{file}“ auf das Gerät nach <code>~/.raspydarts/themes/{theme}/{folder}/</code> legen, sonst erscheint es nicht."});
Object.assign(T.es, {"theme-title": "Tema de estos menús", "theme-for": "Estos menús son para este tema: la máquina los lee en <code>~/.raspydarts/themes/&lt;tema&gt;/menu/menus.yaml</code> cuando usa este tema («Guardar los menús en la tarjeta» los pone allí, con sus imágenes).", "image-copy": "«{file}» irá a <code>~/.raspydarts/themes/{theme}/images/menus/</code> con «Guardar los menús en la tarjeta». Sin la página: cópielo usted mismo allí, si no, la imagen no aparecerá.", "image-missing": "Imagen ausente del tema «{theme}»: ponga «{file}» en la máquina en <code>~/.raspydarts/themes/{theme}/{folder}/</code>, si no, no aparecerá."});
Object.assign(T.it, {"theme-title": "Tema di questi menu", "theme-for": "Questi menu sono fatti per questo tema: la macchina li legge in <code>~/.raspydarts/themes/&lt;tema&gt;/menu/menus.yaml</code> quando usa questo tema («Salvare i menu sulla scheda» li mette lì, con le vostre immagini).", "image-copy": "«{file}» andrà in <code>~/.raspydarts/themes/{theme}/images/menus/</code> con «Salvare i menu sulla scheda». Senza la pagina: copiatelo voi stessi lì, altrimenti l’immagine non apparirà.", "image-missing": "Immagine assente dal tema «{theme}»: mettete «{file}» sulla macchina in <code>~/.raspydarts/themes/{theme}/{folder}/</code>, altrimenti non apparirà."});
// Liens du bandeau (site, Discord, Facebook)
Object.assign(T.fr, {"menu-site": "Le site RaspyDarts", "menu-discord": "RaspyDarts sur Discord", "menu-facebook": "Le groupe RaspyDarts sur Facebook"});
Object.assign(T.en, {"menu-site": "The RaspyDarts website", "menu-discord": "RaspyDarts on Discord", "menu-facebook": "The RaspyDarts group on Facebook"});
Object.assign(T.de, {"menu-site": "Die RaspyDarts-Website", "menu-discord": "RaspyDarts auf Discord", "menu-facebook": "Die RaspyDarts-Gruppe auf Facebook"});
Object.assign(T.es, {"menu-site": "El sitio de RaspyDarts", "menu-discord": "RaspyDarts en Discord", "menu-facebook": "El grupo RaspyDarts en Facebook"});
Object.assign(T.it, {"menu-site": "Il sito RaspyDarts", "menu-discord": "RaspyDarts su Discord", "menu-facebook": "Il gruppo RaspyDarts su Facebook"});
// Bouton fait d'images : une par etat, nom ecrit ou non
Object.assign(T.fr, {"f-button-image": "Image du bouton", "f-button-image-hint": "Pour un bouton fait d’images : une par état. Vide : l’image au repos est gardée.", "f-image-normal": "Au repos", "f-image-selected": "En surbrillance (bouton choisi)", "f-image-pressed": "Appuyé (au moment de valider)", "f-text-show": "Écrire le nom sur le bouton"});
Object.assign(T.en, {"f-button-image": "Button image", "f-button-image-hint": "For a button made of images: one per state. Empty: the image at rest is kept.", "f-image-normal": "At rest", "f-image-selected": "Highlighted (chosen button)", "f-image-pressed": "Pressed (when validated)", "f-text-show": "Write the name on the button"});
Object.assign(T.de, {"f-button-image": "Bild der Schaltfläche", "f-button-image-hint": "Für eine Schaltfläche aus Bildern: eines pro Zustand. Leer: das Bild in Ruhe bleibt.", "f-image-normal": "In Ruhe", "f-image-selected": "Hervorgehoben (gewählte Schaltfläche)", "f-image-pressed": "Gedrückt (beim Bestätigen)", "f-text-show": "Den Namen auf die Schaltfläche schreiben"});
Object.assign(T.es, {"f-button-image": "Imagen del botón", "f-button-image-hint": "Para un botón hecho de imágenes: una por estado. Vacío: se mantiene la imagen en reposo.", "f-image-normal": "En reposo", "f-image-selected": "Resaltado (botón elegido)", "f-image-pressed": "Pulsado (al validar)", "f-text-show": "Escribir el nombre en el botón"});
Object.assign(T.it, {"f-button-image": "Immagine del pulsante", "f-button-image-hint": "Per un pulsante fatto di immagini: una per stato. Vuoto: resta l’immagine a riposo.", "f-image-normal": "A riposo", "f-image-selected": "Evidenziato (pulsante scelto)", "f-image-pressed": "Premuto (al momento di confermare)", "f-text-show": "Scrivere il nome sul pulsante"});
// Fond transparent ; boutons du bas places avec les autres
Object.assign(T.fr, {"f-transparent": "Fond transparent (seulement les images, sans coins arrondis)", "footer-move-hint": "Bouton du bas de l’écran. Glissez-le, ou utilisez le bouton ci-dessous, pour le placer avec les autres boutons : il prend alors l’aspect des boutons de l’écran.", "footer-leave": "Placer avec les autres boutons", "footer-back": "Remettre en bas de l’écran", "look-footer": "Bouton du bas de l’écran : il garde l’aspect du thème tant qu’on ne lui en donne pas un ici."});
Object.assign(T.en, {"f-transparent": "Transparent background (images only, no rounded corners)", "footer-move-hint": "Bottom button of the screen. Drag it, or use the button below, to place it with the other buttons: it then takes the look of the buttons of the screen.", "footer-leave": "Place with the other buttons", "footer-back": "Put back at the bottom of the screen", "look-footer": "Bottom button of the screen: it keeps the look of the theme until it is given one here."});
Object.assign(T.de, {"f-transparent": "Transparenter Hintergrund (nur die Bilder, ohne runde Ecken)", "footer-move-hint": "Untere Taste des Bildschirms. Ziehen Sie sie oder nutzen Sie den Knopf unten, um sie zu den anderen Tasten zu stellen: sie nimmt dann deren Aussehen an.", "footer-leave": "Zu den anderen Tasten stellen", "footer-back": "Wieder unten auf den Bildschirm", "look-footer": "Untere Taste des Bildschirms: sie behält das Aussehen des Themas, bis sie hier ein eigenes bekommt."});
Object.assign(T.es, {"f-transparent": "Fondo transparente (solo las imágenes, sin esquinas redondeadas)", "footer-move-hint": "Botón de abajo de la pantalla. Arrástrelo, o use el botón de abajo, para colocarlo con los demás botones: toma entonces el aspecto de los botones de la pantalla.", "footer-leave": "Colocar con los demás botones", "footer-back": "Volver a ponerlo abajo de la pantalla", "look-footer": "Botón de abajo de la pantalla: conserva el aspecto del tema hasta que se le dé uno aquí."});
Object.assign(T.it, {"f-transparent": "Sfondo trasparente (solo le immagini, senza angoli arrotondati)", "footer-move-hint": "Pulsante in basso dello schermo. Trascinatelo, o usate il pulsante qui sotto, per metterlo con gli altri pulsanti: prende allora l’aspetto dei pulsanti dello schermo.", "footer-leave": "Mettere con gli altri pulsanti", "footer-back": "Rimettere in basso nello schermo", "look-footer": "Pulsante in basso dello schermo: mantiene l’aspetto del tema finché non gliene viene dato uno qui."});
// Menus du theme : point de depart, travail garde par le navigateur
Object.assign(T.fr, {"new-file": "Repartir des menus du thème", "new-confirm": "Effacer vos réglages et repartir des menus du thème choisi ?", "resumed-note": "Vous reprenez les menus modifiés gardés par ce navigateur : ce ne sont pas les menus actuels du thème « {theme} ».", "resumed-theme": "Repartir des menus du thème « {theme} »", "resumed-keep": "Garder mes menus"});
Object.assign(T.en, {"new-file": "Start again from the theme menus", "new-confirm": "Erase your settings and start again from the menus of the chosen theme?", "resumed-note": "You are resuming the changed menus kept by this browser: they are not the current menus of the theme “{theme}”.", "resumed-theme": "Start again from the menus of the theme “{theme}”", "resumed-keep": "Keep my menus"});
Object.assign(T.de, {"new-file": "Von den Menüs des Themas neu beginnen", "new-confirm": "Ihre Einstellungen löschen und von den Menüs des gewählten Themas neu beginnen?", "resumed-note": "Sie setzen die geänderten Menüs fort, die dieser Browser gespeichert hat: es sind nicht die aktuellen Menüs des Themas „{theme}“.", "resumed-theme": "Von den Menüs des Themas „{theme}“ neu beginnen", "resumed-keep": "Meine Menüs behalten"});
Object.assign(T.es, {"new-file": "Volver a los menús del tema", "new-confirm": "¿Borrar sus ajustes y volver a los menús del tema elegido?", "resumed-note": "Retoma los menús modificados que guardó este navegador: no son los menús actuales del tema «{theme}».", "resumed-theme": "Volver a los menús del tema «{theme}»", "resumed-keep": "Conservar mis menús"});
Object.assign(T.it, {"new-file": "Ripartire dai menu del tema", "new-confirm": "Cancellare le vostre impostazioni e ripartire dai menu del tema scelto?", "resumed-note": "Riprendete i menu modificati salvati da questo browser: non sono i menu attuali del tema «{theme}».", "resumed-theme": "Ripartire dai menu del tema «{theme}»", "resumed-keep": "Tenere i miei menu"});
Object.assign(T.fr, {"title-band": "Bandeau du titre", "title-band-hint": "Glissez-le dans l’aperçu ; ses poignées changent sa taille (le texte suit sa hauteur). Déplacé, il garde l’allure du bandeau habituel.", "title-edit": "Placer le bandeau du titre", "title-reset": "Remettre en haut", "title-delete": "Supprimer le bandeau", "title-none": "Cet écran n’a pas de bandeau du titre.", "title-add": "Rajouter le bandeau du titre", "add-what": "Que voulez-vous ajouter ?", "add-g-game": "Boutons du jeu absents de l’écran", "add-g-elements": "Éléments de l’écran", "add-g-new": "Autre", "add-online-panel": "Panneau des joueurs en ligne", "f-no-name": "Bouton sans nom (son image ou son icône seule)"});
Object.assign(T.en, {"title-band": "Title band", "title-band-hint": "Drag it in the preview; its handles change its size (the text follows its height). Moved, it keeps the look of the usual band.", "title-edit": "Place the title band", "title-reset": "Back at the top", "title-delete": "Delete the band", "title-none": "This screen has no title band.", "title-add": "Add the title band again", "add-what": "What do you want to add?", "add-g-game": "Game buttons not on the screen", "add-g-elements": "Elements of the screen", "add-g-new": "Other", "add-online-panel": "Panel of the players online", "f-no-name": "Button without a name (its image or icon only)"});
Object.assign(T.de, {"title-band": "Titelleiste", "title-band-hint": "In der Vorschau ziehen; die Griffe ändern ihre Größe (der Text folgt ihrer Höhe). Verschoben behält sie das Aussehen der üblichen Leiste.", "title-edit": "Titelleiste platzieren", "title-reset": "Wieder nach oben", "title-delete": "Leiste löschen", "title-none": "Dieser Bildschirm hat keine Titelleiste.", "title-add": "Titelleiste wieder hinzufügen", "add-what": "Was möchten Sie hinzufügen?", "add-g-game": "Tasten des Spiels, die nicht auf dem Bildschirm sind", "add-g-elements": "Elemente des Bildschirms", "add-g-new": "Andere", "add-online-panel": "Feld der Online-Spieler", "f-no-name": "Taste ohne Namen (nur ihr Bild oder Symbol)"});
Object.assign(T.es, {"title-band": "Banda del título", "title-band-hint": "Arrástrela en la vista previa; sus tiradores cambian su tamaño (el texto sigue su altura). Movida, conserva el aspecto de la banda habitual.", "title-edit": "Colocar la banda del título", "title-reset": "Volver arriba", "title-delete": "Borrar la banda", "title-none": "Esta pantalla no tiene banda del título.", "title-add": "Volver a añadir la banda del título", "add-what": "¿Qué quiere añadir?", "add-g-game": "Botones del juego ausentes de la pantalla", "add-g-elements": "Elementos de la pantalla", "add-g-new": "Otro", "add-online-panel": "Panel de los jugadores en línea", "f-no-name": "Botón sin nombre (solo su imagen o su icono)"});
Object.assign(T.it, {"title-band": "Banda del titolo", "title-band-hint": "Trascinatela nell’anteprima; le maniglie cambiano la dimensione (il testo segue l’altezza). Spostata, mantiene l’aspetto della banda abituale.", "title-edit": "Posizionare la banda del titolo", "title-reset": "Rimettere in alto", "title-delete": "Eliminare la banda", "title-none": "Questo schermo non ha banda del titolo.", "title-add": "Riaggiungere la banda del titolo", "add-what": "Che cosa volete aggiungere?", "add-g-game": "Pulsanti del gioco assenti dallo schermo", "add-g-elements": "Elementi dello schermo", "add-g-new": "Altro", "add-online-panel": "Pannello dei giocatori online", "f-no-name": "Pulsante senza nome (solo la sua immagine o icona)"});
// Les écrans sous les noms de l'éditeur du jeu (editor-screen-main, -miscellaneous, -settings)
Object.assign(T.fr, {"screen-main": "Écran principal", "screen-miscellaneous": "Paramètres", "screen-settings": "Paramétrage"});
Object.assign(T.en, {"screen-main": "Main screen", "screen-miscellaneous": "Settings", "screen-settings": "Setup"});
Object.assign(T.de, {"screen-main": "Hauptbildschirm", "screen-miscellaneous": "Einstellungen", "screen-settings": "Konfiguration"});
Object.assign(T.es, {"screen-main": "Pantalla principal", "screen-miscellaneous": "Ajustes", "screen-settings": "Configuración"});
Object.assign(T.it, {"screen-main": "Schermo principale", "screen-miscellaneous": "Impostazioni", "screen-settings": "Configurazione"});

// Nederlands
T.nl = {"menu-install": "Installatie", "menu-custom": "Menu's aanpassen", "menu-site": "De RaspyDarts-website", "intro-title": "De menu's van de kast aanpassen", "intro": "Stel de menu's en hun uiterlijk in: het voorbeeld toont de kast zoals ze zal zijn. Kopieer het verkregen <code>menus.yaml</code> naar de map <code>~/.raspydarts</code> van de kast. Er wordt niets via internet verstuurd; uw werk blijft in deze browser.", "new-file": "Opnieuw beginnen vanaf de menu's van het thema", "open-file": "Een menus.yaml openen", "download": "menus.yaml downloaden", "new-confirm": "Uw instellingen wissen en opnieuw beginnen vanaf de menu's van het gekozen thema?", "screen-title": "Scherm en eerste menu", "resolution-mode": "Resolutie van het scherm van de kast", "res-auto": "Automatische plaatsing (past op elk scherm)", "res-known": "Ik ken mijn resolutie", "res-other": "Andere…", "res-auto-hint": "Posities en afmetingen in % van het scherm: wijzig de grootte van het voorbeeld om te controleren dat alles past.", "res-known-hint": "Posities en afmetingen in pixels van {w} × {h}. Op een ander scherm worden ze geschaald.", "start": "Eerste scherm", "start-hint": "De opties van de kast „Het hoofdmenu niet tonen” en „Alleen favoriete spellen tonen” gaan voor.", "start-main": "Het hoofdmenu", "start-local": "De keuze van de spelers (lokaal spel)", "start-category": "De spelers, dan de categorie", "start-game": "De spelers, dan het spel", "theme-title": "Thema van deze menu's", "theme-own": "Mijn thema (map om te laden)", "own-theme-load": "Map van uw thema", "own-theme-info": "Thema „{name}”: {images} afbeeldingen, {colors} kleuren.", "theme-note": "Het bestand bevat het thema niet. Een thema komt in <code>~/.raspydarts/themes/&lt;naam&gt;</code> op de kast (willekeurige naam) en wordt dan in de instellingen van de kast gekozen. De voorbeeldmap (<code>.raspydarts</code>) staat in de release „Dossier .raspydarts exemple” van de GitHub-repository.", "menu-title": "Menu", "screen-main": "Hoofdscherm", "screen-miscellaneous": "Instellingen", "screen-settings": "Configuratie", "screen-categories": "Categorieën", "screen-games": "Lijst van spellen", "screen-options": "Spelopties", "screen-players": "Spelers", "f-title": "Titel", "f-subtitle": "Ondertitel", "f-text": "Tekst", "f-text-hint": "Een vertaalsleutel van het spel (game-type-menu…) of uw tekst. Leeg: die van het spel.", "f-size": "Grootte (% van de hoogte)", "f-size-px": "Grootte (pixels)", "f-font": "Lettertype", "f-color": "Kleur", "f-band": "Band erachter", "f-bold": "Vet", "f-background": "Achtergrond", "f-menu-background": "Achtergrond van het scherm", "f-image": "Afbeelding", "f-fit": "Vulling", "f-position": "Positie", "f-opacity": "Dekking (0 tot 1)", "f-slice": "Behouden randen (9-slice)", "fit-stretch": "Uitgerekt", "fit-cover": "Bedekkend (bijgesneden)", "fit-contain": "Volledig", "fit-center": "Gekozen grootte", "fit-tile": "Herhaald", "fit-slice": "9-slice", "pos-center": "Midden", "pos-top": "Boven", "pos-bottom": "Onder", "pos-left": "Links", "pos-right": "Rechts", "pos-top_left": "Linksboven", "pos-top_right": "Rechtsboven", "pos-bottom_left": "Linksonder", "pos-bottom_right": "Rechtsonder", "f-style": "Stijl van de knoppen", "f-style-hint": "„classic”: de gewone knoppen. Maak een stijl in „Knopstijlen”.", "f-style-hint-game": "Een andere stijl dan „classic” geeft zijn kleuren, vorm en lettertype aan dit scherm (en tegels aan de lijst van spellen).", "f-layout-title": "Indeling", "f-layout": "Schikking", "layout-list": "Lijst", "layout-grid": "Raster", "layout-tiles": "Tegels", "f-columns": "Kolommen", "f-overflow": "Te veel knoppen", "overflow-pages": "Pagina's", "overflow-scroll": "Scrollen", "f-align": "Verticale uitlijning", "align-center": "Gecentreerd", "align-top": "Boven", "f-area": "Gebied van de knoppen", "f-button-size": "Grootte van de knoppen", "f-size-width": "Breedte (deel van de kolom)", "f-gap": "Ruimte tussen de knoppen", "u-x": "X", "u-y": "Y", "u-width": "Breedte", "u-height": "Hoogte", "f-shortcuts": "Sneltoetsen (F1…)", "f-sc-hide": "Niet tonen (ze werken nog)", "f-sc-format": "Opmaak ({key}: de toets)", "f-size-part": "Grootte (deel van de knop)", "f-info": "Informatie en geheugen", "f-show-version": "Versie rechtsonder", "info-version": "Volledige versie (linksboven)", "info-rpi_version": "Raspberry-model", "info-ips": "IP-adressen", "f-remember": "Terugkeren naar de laatst gekozen knop", "buttons-title": "Knoppen van het menu", "btn-add": "Een knop toevoegen", "btn-del": "Verwijderen", "btn-reset": "Terug naar het scherm van het spel", "reset-confirm": "Dit menu terugzetten zoals het spel het levert?", "new-button": "Nieuwe knop", "tag-hidden": "verborgen", "tag-footer": "onderaan", "tag-placed": "geplaatst", "f-action": "Actie", "g-actions": "Schermen van het spel", "g-menus": "Menu's", "g-categories": "Categorie van spellen", "g-games": "Een spel (spelers, dan de opties)", "g-favorites": "Genummerde favoriet", "favorite": "Favoriet", "cat-classic": "Klassiekers", "cat-fun": "Fun", "cat-sport": "Sport", "cat-favorites": "Favorieten", "f-id": "Naam van de knop", "f-id-hint": "Optioneel: gebruikt door de tentoonstellingsmodus en om één knop te wijzigen.", "f-button-text-hint": "Leeg: de tekst van het spel voor deze actie.", "f-shortcut": "Sneltoetsen", "f-shortcut-hint": "F1…F12, een letter, enter, escape, btn:validate, dart:S20… Meerdere: gescheiden door komma's.", "f-visible": "Zichtbaar (verborgen: nog bereikbaar met de sneltoets)", "f-exhibition": "Zichtbaar in tentoonstellingsmodus", "f-confirm": "Bevestiging", "f-confirm-hint": "Tekst van een Ja/Nee-vraag vóór de actie (leeg: geen).", "f-space-before": "Ruimte erboven (in knoppen)", "f-footer": "Knop onderaan", "f-logo": "Logo (klassieke tegels)", "f-logo-hint": "Een afbeelding uit logos_menu van het thema (menu_classic…).", "f-icon": "Pictogram (afbeelding)", "f-place": "Vrije plaatsing", "f-place-on": "Deze knop vrij plaatsen", "f-anchor": "Plaatsingspunt", "f-place-hint": "Tip: sleep de knop in het voorbeeld.", "f-button-look": "Uiterlijk van alleen deze knop", "f-button-color-hint": "Achtergrondkleur van deze knop.", "f-shape": "Vorm", "shape-rounded": "Afgerond", "shape-rectangle": "Rechthoek", "shape-pill": "Pil", "shape-none": "Alleen tekst", "styles-title": "Knopstijlen", "styles-hint": "Een stijl beschrijft het uiterlijk van knoppen; een menu of een knop kiest hem bij zijn naam.", "style-add": "Nieuwe stijl", "styles-none": "Geen stijl: de menu's houden de gewone knoppen.", "style-name-ask": "Naam van de nieuwe stijl:", "style-del-confirm": "De stijl „{name}” verwijderen?", "f-radius": "Afronding (deel van de hoogte)", "f-border-width": "Rand (dikte)", "f-border-color": "Randkleur", "f-shadow": "Schaduw", "f-text-look": "Tekst", "f-text-align": "Uitlijning", "f-text-shadow": "Tekstschaduw", "f-icon-look": "Pictogram", "state-selected": "Gekozen knop", "state-disabled": "Inactieve knop", "state-pressed": "Ingedrukte knop", "f-text-color": "Tekstkleur", "f-scale": "Vergroting (1 = geen)", "images-title": "Uw afbeeldingen", "images-hint": "Ze blijven op uw computer. Kopieer ze naar de kast in <code>~/.raspydarts/images/menus/</code>.", "yaml-title": "Bestand menus.yaml", "yaml-hint": "Wat het bestand zal bevatten: alleen wat verschilt van de menu's van het spel.", "yaml-header": "RaspyDarts-menu's, gemaakt met de pagina „Menu's aanpassen”", "download-images": "Kopieer deze afbeeldingen ook naar ~/.raspydarts op de kast, met hun pad:\n{list}", "not-menus": "dit is geen menubestand", "open-error": "Onleesbaar bestand:", "draw-error": "Voorbeeld onmogelijk:", "preview-size": "Voorbeeld in", "fav-games": "Voorbeeld: alsof de kast favoriete spellen had", "preview-hint": "Klik op een knop om hem te selecteren, sleep hem om hem te verplaatsen, trek aan zijn grepen om de grootte te wijzigen. Ctrl+Z: ongedaan maken.", "footer": "RaspyDarts — het menubestand wordt beschreven in docs/menu/menus.md van de repository.", "tab-edit": "Scherm en knoppen", "tab-file": "Bestand en instellingen", "undo": "↶ Ongedaan maken", "sel-screen": "Scherm: {name}", "sel-screen-hint": "Klik op een knop om hem te wijzigen, op een knoppengebied (gestippeld) voor de indeling, op de versie om hem te plaatsen; ernaast om hier terug te komen.", "sel-button": "Knop: {name}", "back-screen": "← Terug naar het scherm", "drawing-classic": "Klassieke tekening van het thema. De indeling wijzigen, of een knop verplaatsen, schakelt over naar de tekening volgens de indeling.", "f-rows": "Rijen", "fit-area": "Het gebied vullen", "fit-notice": "De knoppen zijn verkleind om op één scherm te passen.", "area-hint": "Of sleep het gestippelde gebied (de rand) en zijn grepen in het voorbeeld.", "layout-remove": "Terug naar de klassieke tekening", "layout-remove-confirm": "De indeling en de vrije plaatsingen van dit scherm verwijderen?", "sc-box": "Kleur van het vak", "sc-text": "Kleur van de toets", "sc-nobox": "Geen vak (alleen de toets)", "pos-title": "Positie en grootte", "pos-free-hint": "Vrij geplaatst: sleep hem, en zijn grepen om de grootte te wijzigen.", "pos-grid-hint": "Geschikt volgens de indeling van het scherm. Sleep hem op een vak van het gebied (in het groen) om hem daar vast te zetten, of buiten het gebied om hem te plaatsen waar u wilt; zijn grepen wijzigen de grootte.", "pos-back-grid": "Terugzetten in de indeling", "order": "Volgorde", "look-title": "Uiterlijk", "scope-one": "Deze knop", "scope-all": "Alle knoppen van het scherm", "scope-hint-one": "Wijzigingen gelden alleen voor deze knop.", "scope-hint-all": "Wijzigingen gelden voor alle knoppen van het scherm (stijl „{style}”).", "scope-shared": "Deze stijl wordt ook gebruikt door: {list}.", "look-footer": "Knop onderaan het scherm: hij houdt het uiterlijk van het thema tot hij hier een eigen uiterlijk krijgt.", "more": "Meer instellingen", "ask-resize": "Deze grootte toepassen op alle knoppen van de indeling?", "ask-resize-sub": "Nee: alleen deze knop krijgt deze grootte, in hele vakken van de indeling; de andere knoppen schikken zich eromheen.", "yes": "Ja", "no": "Nee", "cancel": "Annuleren", "game-screen-hint": "Scherm van het spel: de knoppen zijn die van het spel. Stel de stijl, de titel en de achtergrond in.", "f-screen-style": "Stijl van de knoppen van dit scherm", "f-sc-show": "Sneltoetsen tonen (standaard: zoals het thema)", "f-text-auto": "Grootte volgens de knop (zoals de klassieke knoppen)", "f-span": "Vakken ingenomen in de indeling", "span-columns": "Breedte (kolommen)", "span-rows": "Rijen", "span-label": "{c} kol. × {r} rij(en)", "cell-title": "Vast vak in de indeling", "cell-row": "Rij", "cell-column": "Kolom", "cell-free": "Laten meeschuiven met de andere", "guide-center": "midden", "zone-name": "Gebied {n}", "zones-title": "Knoppengebieden", "zone-add": "Een gebied toevoegen", "zone-delete": "Dit gebied verwijderen", "zone-delete-confirm": "Dit gebied verwijderen? De knoppen gaan naar een ander gebied.", "zone-hint": "Sleep knoppen naar dit gebied (gestippeld) om ze daar te schikken; sleep de binnenkant om het te verplaatsen, de grepen om de grootte te wijzigen.", "zones-hint": "Klik op een gebied in het voorbeeld (gestippeld) om de indeling in te stellen.", "zone-count": "{n} knop(pen)", "zone-only": "Enig gebied van het scherm: gebruik de knop van de indeling om terug te gaan naar de klassieke tekening.", "version-title": "Versie", "version-hint": "Sleep hem in het voorbeeld; de grepen wijzigen de grootte.", "version-reset": "Terug naar de gewone plaats", "version-hide": "Niet meer tonen", "version-edit": "De versie plaatsen", "remember-choice": "Mijn keuze onthouden en het niet meer vragen", "choice-note-all": "Grootte van een knop van de indeling wijzigen: altijd „Ja” (alle knoppen).", "choice-note-one": "Grootte van een knop van de indeling wijzigen: altijd „Nee” (alleen deze).", "choice-ask-again": "Het mij opnieuw vragen", "image-load": "Laden…", "image-copy": "„{file}” gaat naar <code>~/.raspydarts/themes/{theme}/images/menus/</code> met „De menu's op de kaart opslaan”. Zonder de pagina: kopieer het er zelf naartoe, anders verschijnt de afbeelding niet.", "image-missing": "Afbeelding niet in het thema „{theme}”: zet „{file}” op de kast in <code>~/.raspydarts/themes/{theme}/{folder}/</code>, anders verschijnt ze niet.", "f-space-hint": "Lege ruimte boven de rij van deze knop, in knophoogtes (0 of leeg: geen).", "drop-insert": "Hier invoegen (de rest schuift omlaag)", "mode-basic": "Basis", "mode-advanced": "Geavanceerd", "zone-compact": "De lege rijen verwijderen", "zone-copy": "Dit gebied kopiëren", "zone-paste": "Het gekopieerde gebied plakken ({n} knoppen, uit „{from}”)", "zone-copied": "Gebied gekopieerd ({n} knoppen). Open een ander scherm: „Het gekopieerde gebied plakken” staat bij de knoppengebieden.", "f-space-left": "Ruimte links (in kolommen)", "f-space-left-hint": "Lege ruimte links van deze knop, op zijn rij: 0,25 = een kwart kolom (0 of leeg: geen).", "f-gap-zone": "Ruimte tussen alle knoppen van het gebied", "new-button-title": "Nieuwe knop", "new-button-name": "De naam (de getoonde tekst)", "theme-for": "Deze menu's zijn gemaakt voor dit thema: de kast leest ze in <code>~/.raspydarts/themes/&lt;thema&gt;/menu/menus.yaml</code> wanneer ze dit thema gebruikt („De menu's op de kaart opslaan” zet ze daar, met uw afbeeldingen).", "menu-discord": "RaspyDarts op Discord", "menu-facebook": "De RaspyDarts-groep op Facebook", "f-button-image": "Afbeelding van de knop", "f-button-image-hint": "Voor een knop uit afbeeldingen: één per toestand. Leeg: de afbeelding in rust blijft.", "f-image-normal": "In rust", "f-image-selected": "Gemarkeerd (gekozen knop)", "f-image-pressed": "Ingedrukt (bij bevestigen)", "f-text-show": "De naam op de knop schrijven", "f-transparent": "Transparante achtergrond (alleen afbeeldingen, geen afgeronde hoeken)", "footer-move-hint": "Knop onderaan het scherm. Sleep hem, of gebruik de knop hieronder, om hem bij de andere knoppen te plaatsen: hij krijgt dan het uiterlijk van de knoppen van het scherm.", "footer-leave": "Bij de andere knoppen plaatsen", "footer-back": "Terugzetten onderaan het scherm", "resumed-note": "U gaat verder met de gewijzigde menu's die deze browser bewaarde: het zijn niet de huidige menu's van het thema „{theme}”.", "resumed-theme": "Opnieuw beginnen vanaf de menu's van het thema „{theme}”", "resumed-keep": "Mijn menu's houden", "title-band": "Titelband", "title-band-hint": "Sleep hem in het voorbeeld; de grepen wijzigen de grootte (de tekst volgt de hoogte). Verplaatst houdt hij het uiterlijk van de gewone band.", "title-edit": "De titelband plaatsen", "title-reset": "Terug naar boven", "title-delete": "De band verwijderen", "title-none": "Dit scherm heeft geen titelband.", "title-add": "De titelband opnieuw toevoegen", "add-what": "Wat wilt u toevoegen?", "add-g-game": "Knoppen van het spel die niet op het scherm staan", "add-g-elements": "Elementen van het scherm", "add-g-new": "Andere", "add-online-panel": "Paneel van de online spelers", "f-no-name": "Knop zonder naam (alleen de afbeelding of het pictogram)"};
// Onglet Couleurs du thème (Personnaliser le thème, comme dans le jeu)
Object.assign(T.fr, {"tab-theme": "Couleurs du thème", "perso-title": "Personnaliser le thème", "perso-intro": "Les couleurs du thème « {theme} » changées comme dans le jeu (Modifier les écrans > Personnaliser le thème). L’aperçu les montre ; le fichier {file} les garde par-dessus celles du thème.", "perso-download": "Télécharger {file}", "perso-open": "Ouvrir un Colorset_perso.cfg", "perso-reset-all": "Tout remettre comme le thème", "perso-reset-confirm": "Remettre toutes les couleurs du thème ?", "perso-count": "{n} réglage(s) changé(s).", "perso-where": "Sur la borne : ~/.raspydarts/themes/{theme}/other/{file} (sur la carte : dossier .raspydarts/themes/{theme}/other/ de la partition de démarrage).", "perso-none": "Aucune", "perso-round": "Rond", "perso-back": "Remettre la valeur du thème", "perso-margin-left": "Marge à gauche (%)", "perso-margin-right": "Marge à droite (%)", "perso-margin-top": "Marge en haut (%)", "perso-margin-bottom": "Marge en bas (%)"});
Object.assign(T.en, {"tab-theme": "Theme colours", "perso-title": "Customise the theme", "perso-intro": "The colours of the theme “{theme}” changed as in the game (Edit screens > Customise the theme). The preview shows them; the file {file} keeps them over those of the theme.", "perso-download": "Download {file}", "perso-open": "Open a Colorset_perso.cfg", "perso-reset-all": "Put everything back as the theme", "perso-reset-confirm": "Put back all the colours of the theme?", "perso-count": "{n} setting(s) changed.", "perso-where": "On the cabinet: ~/.raspydarts/themes/{theme}/other/{file} (on the card: folder .raspydarts/themes/{theme}/other/ of the boot partition).", "perso-none": "None", "perso-round": "Round", "perso-back": "Back to the value of the theme", "perso-margin-left": "Left margin (%)", "perso-margin-right": "Right margin (%)", "perso-margin-top": "Top margin (%)", "perso-margin-bottom": "Bottom margin (%)"});
Object.assign(T.de, {"tab-theme": "Farben des Themas", "perso-title": "Thema anpassen", "perso-intro": "Die Farben des Themas „{theme}“ wie im Spiel geändert (Bildschirme bearbeiten > Thema anpassen). Die Vorschau zeigt sie; die Datei {file} legt sie über die des Themas.", "perso-download": "{file} herunterladen", "perso-open": "Eine Colorset_perso.cfg öffnen", "perso-reset-all": "Alles wie im Thema zurücksetzen", "perso-reset-confirm": "Alle Farben des Themas wiederherstellen?", "perso-count": "{n} Einstellung(en) geändert.", "perso-where": "Auf dem Gerät: ~/.raspydarts/themes/{theme}/other/{file} (auf der Karte: Ordner .raspydarts/themes/{theme}/other/ der Boot-Partition).", "perso-none": "Keine", "perso-round": "Rund", "perso-back": "Wert des Themas wiederherstellen", "perso-margin-left": "Rand links (%)", "perso-margin-right": "Rand rechts (%)", "perso-margin-top": "Rand oben (%)", "perso-margin-bottom": "Rand unten (%)"});
Object.assign(T.es, {"tab-theme": "Colores del tema", "perso-title": "Personalizar el tema", "perso-intro": "Los colores del tema «{theme}» cambiados como en el juego (Editar pantallas > Personalizar el tema). La vista previa los muestra; el archivo {file} los guarda sobre los del tema.", "perso-download": "Descargar {file}", "perso-open": "Abrir un Colorset_perso.cfg", "perso-reset-all": "Volver a todo como el tema", "perso-reset-confirm": "¿Restablecer todos los colores del tema?", "perso-count": "{n} ajuste(s) cambiado(s).", "perso-where": "En la máquina: ~/.raspydarts/themes/{theme}/other/{file} (en la tarjeta: carpeta .raspydarts/themes/{theme}/other/ de la partición de arranque).", "perso-none": "Ninguno", "perso-round": "Redondo", "perso-back": "Volver al valor del tema", "perso-margin-left": "Margen izquierdo (%)", "perso-margin-right": "Margen derecho (%)", "perso-margin-top": "Margen superior (%)", "perso-margin-bottom": "Margen inferior (%)"});
Object.assign(T.it, {"tab-theme": "Colori del tema", "perso-title": "Personalizzare il tema", "perso-intro": "I colori del tema «{theme}» cambiati come nel gioco (Modifica schermi > Personalizzare il tema). L’anteprima li mostra; il file {file} li tiene sopra quelli del tema.", "perso-download": "Scaricare {file}", "perso-open": "Aprire un Colorset_perso.cfg", "perso-reset-all": "Rimettere tutto come il tema", "perso-reset-confirm": "Ripristinare tutti i colori del tema?", "perso-count": "{n} impostazione/i cambiata/e.", "perso-where": "Sulla macchina: ~/.raspydarts/themes/{theme}/other/{file} (sulla scheda: cartella .raspydarts/themes/{theme}/other/ della partizione di avvio).", "perso-none": "Nessuno", "perso-round": "Rotondo", "perso-back": "Tornare al valore del tema", "perso-margin-left": "Margine sinistro (%)", "perso-margin-right": "Margine destro (%)", "perso-margin-top": "Margine superiore (%)", "perso-margin-bottom": "Margine inferiore (%)"});
Object.assign(T.nl, {"tab-theme": "Kleuren van het thema", "perso-title": "Het thema aanpassen", "perso-intro": "De kleuren van het thema „{theme}” gewijzigd zoals in het spel (Schermen bewerken > Thema aanpassen). Het voorbeeld toont ze; het bestand {file} legt ze over die van het thema.", "perso-download": "{file} downloaden", "perso-open": "Een Colorset_perso.cfg openen", "perso-reset-all": "Alles terugzetten zoals het thema", "perso-reset-confirm": "Alle kleuren van het thema terugzetten?", "perso-count": "{n} instelling(en) gewijzigd.", "perso-where": "Op de kast: ~/.raspydarts/themes/{theme}/other/{file} (op de kaart: map .raspydarts/themes/{theme}/other/ van de opstartpartitie).", "perso-none": "Geen", "perso-round": "Rond", "perso-back": "Terug naar de waarde van het thema", "perso-margin-left": "Marge links (%)", "perso-margin-right": "Marge rechts (%)", "perso-margin-top": "Marge boven (%)", "perso-margin-bottom": "Marge onder (%)"});
// Ce qui est choisi pour le theme (onglet Couleurs du theme, ou sur la borne) passe avant les styles
Object.assign(T.fr, {"like-theme": "Comme le thème", "f-chosen-first": "« Comme le thème » suit le thème. Ce qui est choisi pour le thème (onglet Couleurs du thème, ou sur la borne : Police, Personnaliser le thème) passe avant les police, couleurs et alignement réglés ici.", "perso-font": "Police", "perso-font-hint": "La police de tous les textes du jeu, menus compris. Sur la borne, Modifier les écrans > Police passe avant."});
Object.assign(T.en, {"like-theme": "As the theme", "f-chosen-first": "“As the theme” follows the theme. What is chosen for the theme (Theme colours tab, or on the cabinet: Font, Customise the theme) comes before the font, colours and alignment set here.", "perso-font": "Font", "perso-font-hint": "The font of every text of the game, menus included. On the cabinet, Edit screens > Font comes first."});
Object.assign(T.de, {"like-theme": "Wie das Thema", "f-chosen-first": "„Wie das Thema“ folgt dem Thema. Was für das Thema gewählt ist (Reiter Farben des Themas, oder am Gerät: Schriftart, Thema anpassen), geht vor Schriftart, Farben und Ausrichtung von hier.", "perso-font": "Schriftart", "perso-font-hint": "Die Schriftart aller Texte des Spiels, Menüs inbegriffen. Am Gerät geht Bildschirme bearbeiten > Schriftart vor."});
Object.assign(T.es, {"like-theme": "Como el tema", "f-chosen-first": "«Como el tema» sigue el tema. Lo que se elige para el tema (pestaña Colores del tema, o en la máquina: Fuente, Personalizar el tema) pasa antes que la fuente, los colores y la alineación ajustados aquí.", "perso-font": "Fuente", "perso-font-hint": "La fuente de todos los textos del juego, menús incluidos. En la máquina, Editar pantallas > Fuente pasa antes."});
Object.assign(T.it, {"like-theme": "Come il tema", "f-chosen-first": "«Come il tema» segue il tema. Ciò che è scelto per il tema (scheda Colori del tema, o sulla macchina: Carattere, Personalizzare il tema) passa prima di carattere, colori e allineamento impostati qui.", "perso-font": "Carattere", "perso-font-hint": "Il carattere di tutti i testi del gioco, menu compresi. Sulla macchina, Modifica schermi > Carattere passa prima."});
Object.assign(T.nl, {"like-theme": "Zoals het thema", "f-chosen-first": "„Zoals het thema” volgt het thema. Wat voor het thema gekozen is (tabblad Kleuren van het thema, of op de kast: Lettertype, Thema aanpassen) gaat voor het lettertype, de kleuren en de uitlijning die hier staan.", "perso-font": "Lettertype", "perso-font-hint": "Het lettertype van alle teksten van het spel, menu's inbegrepen. Op de kast gaat Schermen bewerken > Lettertype voor."});
// L'ecart entre la bordure et le fond d'un bouton (border: gap)
Object.assign(T.fr, {"f-border-gap": "Écart bordure-fond (px)"});
Object.assign(T.en, {"f-border-gap": "Border-to-background gap (px)"});
Object.assign(T.de, {"f-border-gap": "Abstand Rand–Hintergrund (px)"});
Object.assign(T.es, {"f-border-gap": "Separación borde-fondo (px)"});
Object.assign(T.it, {"f-border-gap": "Distanza bordo-sfondo (px)"});
Object.assign(T.nl, {"f-border-gap": "Afstand rand–achtergrond (px)"});
Object.assign(T.fr, {"info-hint": "Cliquez dessus dans l’aperçu pour la déplacer ou tirez ses poignées pour l’agrandir : elle s’écrit depuis la gauche de sa case, comme sur la borne.", "info-reset": "Remettre à sa place", "info-hide": "Ne plus l’afficher"});
Object.assign(T.en, {"info-hint": "Click it in the preview to move it, or drag its handles to resize it: it is written from the left of its box, as on the machine.", "info-reset": "Put it back in its place", "info-hide": "Stop showing it"});
Object.assign(T.de, {"info-hint": "Klicken Sie in der Vorschau darauf, um sie zu verschieben, oder ziehen Sie an den Griffen: Sie wird wie am Automaten ab dem linken Rand ihres Felds geschrieben.", "info-reset": "An ihren Platz zurück", "info-hide": "Nicht mehr anzeigen"});
Object.assign(T.es, {"info-hint": "Haga clic en ella en la vista previa para moverla o tire de sus asas para agrandarla: se escribe desde la izquierda de su recuadro, como en la máquina.", "info-reset": "Devolverla a su sitio", "info-hide": "Dejar de mostrarla"});
Object.assign(T.it, {"info-hint": "Cliccala nell’anteprima per spostarla o trascina le maniglie per ingrandirla: si scrive dalla sinistra della sua casella, come sulla macchina.", "info-reset": "Rimetterla al suo posto", "info-hide": "Non mostrarla più"});
Object.assign(T.nl, {"info-hint": "Klik erop in het voorbeeld om het te verplaatsen, of sleep aan de grepen om het te vergroten: het wordt vanaf de linkerkant van zijn vak geschreven, zoals op de kast.", "info-reset": "Terug op zijn plaats", "info-hide": "Niet meer tonen"});
Object.assign(T.fr, {"bg-kind": "Fond de cet écran", "bg-common": "Fond de tous les écrans : {name}", "bg-follow-common": "Celui de tous les écrans", "bg-rate-auto": "Automatique (selon le Raspberry)", "bg-video-hint": "La vidéo doit être sur la borne : copiez-la dans le dossier .raspydarts/images/fond_anime de bootfs (elle ira dans ~/.raspydarts/images/fond_anime), puis écrivez ici son nom.", "bg-animated-preview": "L’aperçu montre une image fixe ; sur la borne, le fond est animé."});
Object.assign(T.en, {"bg-kind": "Background of this screen", "bg-common": "Background of all the screens: {name}", "bg-follow-common": "The one of all the screens", "bg-rate-auto": "Automatic (depending on the Raspberry)", "bg-video-hint": "The video must be on the machine: copy it into the .raspydarts/images/fond_anime folder of bootfs (it goes to ~/.raspydarts/images/fond_anime), then type its name here.", "bg-animated-preview": "The preview shows a still picture; on the machine the background moves."});
Object.assign(T.de, {"bg-kind": "Hintergrund dieses Bildschirms", "bg-common": "Hintergrund aller Bildschirme: {name}", "bg-follow-common": "Der aller Bildschirme", "bg-rate-auto": "Automatisch (je nach Raspberry)", "bg-video-hint": "Das Video muss auf dem Automaten sein: Kopieren Sie es in den Ordner .raspydarts/images/fond_anime von bootfs (es kommt nach ~/.raspydarts/images/fond_anime) und geben Sie hier seinen Namen ein.", "bg-animated-preview": "Die Vorschau zeigt ein Standbild; am Automaten ist der Hintergrund animiert."});
Object.assign(T.es, {"bg-kind": "Fondo de esta pantalla", "bg-common": "Fondo de todas las pantallas: {name}", "bg-follow-common": "El de todas las pantallas", "bg-rate-auto": "Automático (según la Raspberry)", "bg-video-hint": "El vídeo debe estar en la máquina: cópielo en la carpeta .raspydarts/images/fond_anime de bootfs (irá a ~/.raspydarts/images/fond_anime) y escriba aquí su nombre.", "bg-animated-preview": "La vista previa muestra una imagen fija; en la máquina el fondo está animado."});
Object.assign(T.it, {"bg-kind": "Sfondo di questa schermata", "bg-common": "Sfondo di tutte le schermate: {name}", "bg-follow-common": "Quello di tutte le schermate", "bg-rate-auto": "Automatico (secondo il Raspberry)", "bg-video-hint": "Il video deve essere sulla macchina: copialo nella cartella .raspydarts/images/fond_anime di bootfs (andrà in ~/.raspydarts/images/fond_anime), poi scrivi qui il suo nome.", "bg-animated-preview": "L’anteprima mostra un’immagine fissa; sulla macchina lo sfondo è animato."});
Object.assign(T.nl, {"bg-kind": "Achtergrond van dit scherm", "bg-common": "Achtergrond van alle schermen: {name}", "bg-follow-common": "Die van alle schermen", "bg-rate-auto": "Automatisch (afhankelijk van de Raspberry)", "bg-video-hint": "De video moet op de kast staan: kopieer hem naar de map .raspydarts/images/fond_anime van bootfs (hij gaat naar ~/.raspydarts/images/fond_anime) en typ hier zijn naam.", "bg-animated-preview": "Het voorbeeld toont een stilstaand beeld; op de kast beweegt de achtergrond."});
Object.assign(T.fr, {"pel-hint": "Glissez-le dans l’aperçu pour le déplacer, tirez ses poignées pour le redimensionner (flèches : au pixel, Maj : 10 fois plus).", "players-screen-hint": "Cliquez un élément dans l’aperçu (pointillés) pour le déplacer ou le redimensionner. Les couleurs et les formes des tuiles : onglet Couleurs du thème, planche Tuiles des joueurs.", "players-elements": "Éléments de l’écran", "players-put-back": "Remettre", "players-images": "Images", "players-images-hint": "Vide : l’image du jeu. Une image chargée ici va dans le thème avec « Enregistrer les menus sur la carte ».", "players-reset-all": "Tout remettre comme le jeu", "players-reset-confirm": "Remettre les places, les éléments et les images de cet écran comme le jeu ?"});
Object.assign(T.en, {"pel-hint": "Drag it in the preview to move it, drag its handles to resize it (arrows: one pixel, Shift: 10 times more).", "players-screen-hint": "Click an element in the preview (dotted) to move or resize it. The colours and shapes of the tiles: Theme colours tab, Players' tiles plate.", "players-elements": "Elements of the screen", "players-put-back": "Put back", "players-images": "Images", "players-images-hint": "Empty: the game's image. An image loaded here goes into the theme with “Save the menus on the card”.", "players-reset-all": "Put everything back as the game", "players-reset-confirm": "Put the places, elements and images of this screen back as the game?"});
Object.assign(T.de, {"pel-hint": "Ziehen Sie es in der Vorschau, um es zu verschieben, ziehen Sie an den Griffen für die Größe (Pfeile: ein Pixel, Umschalt: zehnmal mehr).", "players-screen-hint": "Klicken Sie in der Vorschau auf ein Element (gestrichelt), um es zu verschieben oder zu vergrößern. Farben und Formen der Kacheln: Reiter Themenfarben, Tafel Spielerkacheln.", "players-elements": "Elemente des Bildschirms", "players-put-back": "Zurücksetzen", "players-images": "Bilder", "players-images-hint": "Leer: das Bild des Spiels. Ein hier geladenes Bild kommt mit „Menüs auf der Karte speichern“ ins Thema.", "players-reset-all": "Alles wie im Spiel zurücksetzen", "players-reset-confirm": "Plätze, Elemente und Bilder dieses Bildschirms wie im Spiel zurücksetzen?"});
Object.assign(T.es, {"pel-hint": "Arrástrelo en la vista previa para moverlo, tire de sus asas para cambiar su tamaño (flechas: un píxel, Mayús: 10 veces más).", "players-screen-hint": "Haga clic en un elemento de la vista previa (punteado) para moverlo o cambiar su tamaño. Los colores y formas de las fichas: pestaña Colores del tema, lámina Fichas de los jugadores.", "players-elements": "Elementos de la pantalla", "players-put-back": "Volver a poner", "players-images": "Imágenes", "players-images-hint": "Vacío: la imagen del juego. Una imagen cargada aquí va al tema con «Guardar los menús en la tarjeta».", "players-reset-all": "Dejar todo como el juego", "players-reset-confirm": "¿Dejar los lugares, elementos e imágenes de esta pantalla como el juego?"});
Object.assign(T.it, {"pel-hint": "Trascinalo nell’anteprima per spostarlo, trascina le maniglie per ridimensionarlo (frecce: un pixel, Maiusc: 10 volte di più).", "players-screen-hint": "Clicca un elemento nell’anteprima (tratteggiato) per spostarlo o ridimensionarlo. Colori e forme delle tessere: scheda Colori del tema, tavola Tessere dei giocatori.", "players-elements": "Elementi della schermata", "players-put-back": "Rimettere", "players-images": "Immagini", "players-images-hint": "Vuoto: l’immagine del gioco. Un’immagine caricata qui va nel tema con «Salva i menu sulla scheda».", "players-reset-all": "Rimettere tutto come il gioco", "players-reset-confirm": "Rimettere posti, elementi e immagini di questa schermata come il gioco?"});
Object.assign(T.nl, {"pel-hint": "Sleep het in het voorbeeld om het te verplaatsen, sleep aan de grepen om de grootte te wijzigen (pijlen: één pixel, Shift: 10 keer meer).", "players-screen-hint": "Klik op een element in het voorbeeld (gestippeld) om het te verplaatsen of te vergroten. Kleuren en vormen van de tegels: tabblad Kleuren van het thema, plaat Tegels van de spelers.", "players-elements": "Elementen van het scherm", "players-put-back": "Terugzetten", "players-images": "Afbeeldingen", "players-images-hint": "Leeg: de afbeelding van het spel. Een hier geladen afbeelding gaat met „De menu's op de kaart opslaan” in het thema.", "players-reset-all": "Alles terugzetten zoals het spel", "players-reset-confirm": "Plaatsen, elementen en afbeeldingen van dit scherm terugzetten zoals het spel?"});
