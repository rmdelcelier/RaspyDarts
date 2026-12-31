# Kit « thème par IA » de RaspyDarts

Ce kit permet de demander un thème à une IA (ChatGPT, Claude, Gemini…) : couleurs, place et forme des boutons, images de boutons et pictogrammes, icônes des jeux, images de « Quel type de jeu ? », tuiles des joueurs, fond fixe ou animé, musique des menus. Les écrans sont réglés pour un affichage en paysage.

1. Ouvrir `PROMPT.md` et remplir « Mes envies ».
2. Envoyer le zip entier à l'IA, avec le texte de `PROMPT.md` comme message. Pour avoir de la musique dans les menus, joindre aussi ses fichiers (MP3, OGG, WAV ou FLAC).
3. Récupérer le zip du thème qu'elle fabrique, sans l'ouvrir. Le copier sur une clé USB, ou l'envoyer par le réseau avec FileZilla ou WinSCP dans le dossier personnel de la borne (SFTP, hôte `raspydarts.local`, port 22, identifiant et mot de passe de la borne, dossier `/home/raspydarts`).
4. Sur la borne : Paramètres > Modifier les écrans > Importer un thème, puis ouvrir la clé USB ou « Dossier personnel » et choisir le zip.
5. Pour des retouches, montrer à l'IA des photos ou des captures de la borne.

Il faut RaspyDarts @VERSION@ ou plus récent, avec le thème « sombre » (installé d'origine) : le nouveau thème y prend ses sons, ses vidéos, et les images qu'il ne refait pas.

Pour contrôler un thème soi-même : `python outils/verifier.py <dossier du thème>` (Python, PyYAML et Pillow).
