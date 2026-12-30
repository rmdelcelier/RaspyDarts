# Enceintes Bluetooth et réglage des voix

Associez puis connectez votre enceinte dans les paramètres Bluetooth de Linux.
Dans **Paramétrage du jeu → Son → Sortie du son → Bluetooth**, choisissez son nom et sauvegardez.
**Actualiser** relit les sorties audio de Linux. Deux noms identiques sont distingués par les derniers caractères de leur adresse.

- **Bluetooth automatique** choisit la sortie Bluetooth par défaut, sinon la première sortie Bluetooth disponible.
- Un choix explicite mémorise l’identifiant local de l’enceinte dans `sound_output`. Si elle se déconnecte, le mélangeur laisse Linux gérer la sortie en attendant son retour.
- **Basses des voix** vaut 100 % par défaut, sans correction. Diminuez-le pour atténuer les graves des annonces, impacts et voix. La musique externe garde son timbre.
- **RaspyDarts / Spotify** règle la part de chaque flux en mode Bluetooth. Gauche pour le jeu, droite pour la musique. 50/50 donne la même pondération aux deux flux. Le volume de départ de chaque application limite son niveau.
- **Écouter** joue le triple 20 sur la sortie choisie. Le volume du système reste un réglage distinct.

Le pilotage utilise `pactl` avec PulseAudio ou PipeWire-Pulse. La préécoute utilise `pacat`.
Le client Spotify actif est prioritaire. À défaut, **tous les flux Firefox actifs** sont concernés, même si un autre onglet diffuse autre chose. Le jeu ne lit pas le contenu des onglets.
Le mélangeur cible le processus de jeu. Les lecteurs vidéo et processus audio externes peuvent suivre la sortie système.
Le premier appairage, la connexion Bluetooth et la vidéo de démarrage avant la session Linux restent gérés en dehors de ce menu.

## Vérification

Exécuter `python3 -m unittest discover -s tests -p test_audio_mix.py`.
Sur borne, contrôler la sélection entre deux appareils, la reconnexion, les deux curseurs, la sauvegarde et le retour à une sortie filaire.
