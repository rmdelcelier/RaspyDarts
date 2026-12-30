<p align="center">
  <img src="images/background_clear.png" alt="RaspyDarts" width="100%">
</p>

<h1 align="center">RaspyDarts</h1>

<p align="center">
  <strong>Transformez votre cible électronique en véritable borne de fléchettes, avec un Raspberry Pi.</strong>
</p>

<p align="center">
  <a href="https://github.com/rmdelcelier/RaspyDarts/releases/latest"><img src="https://img.shields.io/github/v/release/rmdelcelier/RaspyDarts?display_name=release&label=version&color=brightgreen" alt="Dernière version"></a>
  <a href="licence/glpv3.txt"><img src="https://img.shields.io/badge/licence-GPLv3-blue" alt="Licence GPLv3"></a>
  <img src="https://img.shields.io/badge/langues-FR%20%7C%20EN%20%7C%20DE%20%7C%20ES%20%7C%20IT%20%7C%20NL-green" alt="Langues : français, anglais, allemand, espagnol, italien, néerlandais">
  <img src="https://img.shields.io/badge/jeux-63-orange" alt="63 jeux">
  <img src="https://img.shields.io/badge/Raspberry%20Pi%20OS-Trixie%2032%20%2F%2064%20bits-c51a4a" alt="Raspberry Pi OS Trixie, 32 ou 64 bits">
  <a href="https://raspyhub.fr/"><img src="https://img.shields.io/badge/site-raspyhub.fr-lightgrey" alt="Site officiel"></a>
  <a href="https://raspydarts.raspyhub.fr/installation.html"><img src="https://img.shields.io/badge/installation-pas%20%C3%A0%20pas-c51a4a" alt="Page d'installation"></a>
</p>

---

RaspyDarts est un logiciel complet de borne de fléchettes électronique pour Raspberry Pi.
Il pilote l'affichage, le son, les rubans de LED, les jeux de lumière et les parties en ligne,
et transforme une cible du commerce en borne digne d'une salle de jeux.

<p align="center">
  <img src="docs/images/readme/joueurs.webp" alt="Choix des joueurs" width="49%">
  <img src="docs/images/readme/type-de-jeu.webp" alt="Choix du type de jeu" width="49%">
  <img src="docs/images/readme/choix-du-jeu.webp" alt="Choix du jeu" width="49%">
  <img src="docs/images/readme/cricket.webp" alt="Une partie de Cricket" width="49%">
</p>

**Site officiel : [raspyhub.fr](https://raspyhub.fr/)** ·
**[Tutoriels et règles des jeux](https://raspydarts.raspyhub.fr/tutoriels.html)**

**Installer sa borne pas à pas : [la page d'installation](https://raspydarts.raspyhub.fr/installation.html)**
(carte SD, configuration du matériel, personnalisation des menus)

## Fonctionnalités

- **63 jeux** en trois familles : classiques, fun et sport, avec un affichage moderne, en paysage
  ou en portrait
- **6 langues** : français, anglais, allemand, espagnol, italien et néerlandais
- **Robots** de 5 niveaux pour jouer seul ou compléter une partie
- **Parties en ligne** entre bornes, avec webcam, micro et émoticônes
- **[Compte RaspyHub](https://compte.raspyhub.fr/)** (facultatif) : statistiques, classement et
  [tournois](https://raspydarts.raspyhub.fr/tournois.html)
- **176 trophées** à débloquer, statistiques par joueur, scores et records sauvegardés
- **Thèmes** : couleurs, polices, images, sons, vidéos et fonds animés, à modifier sur la borne
  ou à choisir dans le [catalogue](https://raspydarts.raspyhub.fr/themes.html)
- **Lumières** : rubans WS281x, cible rétroéclairée, DMX, Philips Hue, LED des boutons
- **Effets sur événements** : 180, Hat Trick, Bull, White Horse, et bien d'autres
- **Afficheur DMD** : scores et animations sur des panneaux LED avec Raspy2DMD
- **Webcam** : photos et vidéos des moments marquants
- **Commandes** : écran tactile, boutons, clavier, manettes et encodeurs USB, voix ; monnayeur

## Matériel

**Raspberry Pi** — Pi Zero 2 W, Pi 3, Pi 4 ou Pi 5, sous **Raspberry Pi OS 13 (Trixie)** avec
bureau, en 32 ou 64 bits (64 bits pour le Pi 5).

**PC sous Linux** — possible avec Autodarts, une cible Bluetooth ou une cible USB : les broches (cible
câblée, LED) sont réservées au Raspberry.

**Cible** — au choix :

- une cible électronique câblée sur le Raspberry (Décathlon ED110, VDarts...), directement ou avec
  une carte d'extension MCP23017 si elle demande plus d'entrées que le Pi n'en offre ;
- une cible **Bluetooth** : **GranBoard**, et à l'essai Decathlon ED900, SDB-C1 et Lit Board V2 ;
- une cible classique lue par les caméras d'**Autodarts**.

**En option**, selon les effets souhaités : rubans de LED WS281x, panneaux LED avec Raspy2DMD,
interface DMX, ampoules Philips Hue, webcam USB, écran tactile, capteur de choc, monnayeur.

## Installation

La [page d'installation](https://raspydarts.raspyhub.fr/installation.html) guide chaque étape :
écriture de la carte SD, fichier de configuration de votre matériel, personnalisation des
menus, puis dépôt de ces fichiers sur la carte. Les étapes ci-dessous en sont le résumé.

### Avec l'image RaspyDarts (recommandé)

1. Installez [Raspberry Pi Imager](https://www.raspberrypi.com/software/).
2. Dans ses options (*App Options* → *Content Repository* → *Use custom*), indiquez :
   ```
   https://raw.githubusercontent.com/rmdelcelier/RaspyDarts/main/rpi-imager.json
   ```
3. Choisissez votre modèle de Pi puis l'image **RaspyDarts** (32 ou 64 bits), personnalisez le Wi-Fi, le nom de
   la borne et l'utilisateur (`raspydarts` conseillé), et écrivez la carte SD.
4. Au premier démarrage, la borne s'adapte à l'écran branché (elle redémarre une fois si
   l'écran a une résolution particulière, comme les écrans 7 pouces en 1024x600), puis lance
   le jeu. Un assistant vous guide alors pour la langue, la cible, les LED et les boutons.

Le jeu est installé dans `/raspydarts` ; la configuration, les thèmes, les scores et les
trophées sont dans `~/.raspydarts`.

### Sur un Raspberry Pi OS neuf ou un PC sous Linux (dernière version publiée)

Sur une carte Raspberry Pi OS 13 (Trixie) **avec bureau** écrite par Raspberry Pi Imager,
ou sur un PC sous Linux (Ubuntu, Debian), connectez-vous avec le compte qui fera tourner le jeu
(`raspydarts` conseillé, pas root) et lancez :

```
curl -fsSL https://raw.githubusercontent.com/rmdelcelier/RaspyDarts/main/install.sh | sudo bash
```

Le script télécharge le code de la dernière version (environ 1 Go) et la configuration
d'exemple (environ 400 Mo), installe les paquets nécessaires puis configure le démarrage ;
prévoyez 6 Go libres. Un téléchargement coupé (connexion instable) reprend là où il s'était
arrêté. Redémarrez à la fin. Options, après `sudo bash -s --` : `--oui` (aucune
question), `--sans-exemple` (garder `~/.raspydarts` tel quel), `--version <étiquette, branche
ou commit>` (par exemple `--version main` pour le code du dépôt, sans reprise possible du
téléchargement).

### Venir d'une borne en 4.5 (Raspberry Pi OS Buster)

La 4.6 change de système : elle s'installe avec la nouvelle image, pas par une mise à jour.
Les bornes en 4.5 ne se voient d'ailleurs jamais proposer la 4.6 par le menu de mise à jour.

Pour garder vos réglages :

- **La configuration** : copiez votre `pydarts.cfg` à la racine de la carte SD juste après
  l'avoir écrite (la partition visible depuis Windows). La borne le récupère et le convertit
  en `raspydarts.cfg` au premier démarrage.
- **Vos thèmes, sons et vidéos** (souvent plusieurs centaines de Mo, trop pour cette petite
  partition) : après le premier démarrage, copiez le contenu de votre ancien dossier
  `.pydarts` dans le partage réseau **Personnalisation Raspydarts** de la borne (son dossier
  `~/.raspydarts`), depuis l'explorateur de fichiers de votre ordinateur.

### Mises à jour

Depuis le menu *Paramètres* → *Vérifier les mises à jour*. Elles sont publiées dans les
[Releases](https://github.com/rmdelcelier/RaspyDarts/releases) nommées `_vX.Y.Z` (version
pour Trixie) ; les releases `vX.Y.Z` sont celles des bornes sous Buster.

### Lancer le jeu à la main

```bash
/raspydarts/RaspyDarts.sh
```

## Les jeux

<details>
<summary><strong>Classiques (25)</strong></summary>

321_Zlip · Batard · Bermuda_Triangle · Big6 · Bob27 · By_Fives · Chti_501 · Color · Cricket · Duel ·
High_Score · Ho_One · Kapital · Killer · Kinito · Low_Score · Mickey · Practice ·
Round_the_clock · Routine · Scram_Cricket · Shanghai · Shoot-out · Slider · Up_Down_Count_Up

</details>

<details>
<summary><strong>Fun (27)</strong></summary>

Bingo · Bulls · Castle · Challenge · Chaos · Conquer · Dragon · Dungeon · Fiesta · GameOfGoose ·
Hangman · Incendie · Morpion · Othello · Puissance4 · Pursuit · Risk · Robin_Drink ·
Robin_Strip · Sabotage · Simon · Switch · Target · Tower · Treasure · Voleur · Yahtzydarts

</details>

<details>
<summary><strong>Sport (11)</strong></summary>

Balltrap · Baseball · Bowling · Fighters · Football · Golf · Horse · Pingpong ·
Punch-Out · Snooker · Tennis

</details>

## Créer son propre jeu

Un jeu tient dans un seul fichier `.py` déposé dans `games/classic`, `games/fun` ou `games/sport`. La structure attendue,
les codes de retour et les méthodes à implémenter (`pre_dart_check`, `post_dart_check`,
`early_player_button`, `miss_button`, `post_round_check`) se lisent dans la classe `Game` de
**[include/cgame.py](include/cgame.py)**, dont chaque jeu hérite.

Le plus simple reste de partir d'un jeu existant proche de votre idée et de l'adapter.

## Contribuer

Les contributions sont les bienvenues, quel que soit votre niveau : un nouveau jeu,
une traduction, une correction de bug ou une simple remarque.

**Pour proposer du code :**

1. Forkez le dépôt
2. Créez une branche pour votre modification (`git checkout -b mon-nouveau-jeu`)
3. Committez votre travail
4. Ouvrez une Pull Request

Toute Pull Request est relue et validée avant fusion. La branche `main` est protégée :
elle n'accepte aucune modification directe.

**Pour discuter**, poser une question ou proposer une idée sans écrire de code, rendez-vous
dans l'onglet [Discussions](https://github.com/rmdelcelier/RaspyDarts/discussions).
Les règles et l'aide sont dans les [tutoriels](https://raspydarts.raspyhub.fr/tutoriels.html).
Pour signaler un bug, ouvrez une [Issue](https://github.com/rmdelcelier/RaspyDarts/issues).

## Licence

RaspyDarts est distribué sous licence **GNU General Public License v3**.
Voir le fichier [LICENSE](LICENSE).
