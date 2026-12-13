# RaspyVoice V4.1 (proposition expérimentale)

Reconnaissance française locale avec Vosk, sous Linux/X11. Aucun audio envoyé sur Internet. Installation facultative depuis le compte du jeu : `bash scripts/install_raspyvoice.sh`. Internet nécessaire pour les dépendances et le modèle. Réouvrir la session, puis Divers > RaspyVoice pour activer, choisir le micro et associer les quatre jeux aux favoris existants. Le moteur reste inactif tant que désactivé. Ne pas utiliser cet installateur sur une ancienne installation RaspyVoice sans migration préalable.

Dire « Fléchettes » suivi de : joueur suivant, annule le dernier tir, tir manqué, menu principal, monte le son, baisse le son, coupe le son, lance un Mickey, lance trois cent un, lance un entraînement, lance un cricket, change de thème, relance le logiciel. Les favoris et le thème sont traités au menu principal. Les commandes clavier exigent une fenêtre RaspyDarts active.

Désactivation : Divers > RaspyVoice > Reconnaissance > Enregistrer. Pour supprimer le démarrage automatique, retirer `~/.config/autostart/raspyvoice.desktop` puis fermer la session. Aucun mécanisme de réparation automatique ni modification du programme installé par l'installateur vocal.

Validation : la version locale antérieure a été testée sur Pi 3B avec V4.6.11. Cette adaptation au dernier code officiel et son installateur restent à tester sur une installation séparée, notamment sans micro, désactivée, et après changement de configuration. X11 requis pour xdotool.
