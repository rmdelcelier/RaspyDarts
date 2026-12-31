# Carrousel horizontal ou vertical

Dans le fichier `menu/menus.yaml` du thème, ajouter les options aux menus existants.
Conserver leurs listes de boutons et leurs raccourcis.

```yaml
version: 1
menus:
  main:
    layout: carousel
    carousel_orientation: horizontal
  miscellaneous:
    layout: carousel
    carousel_orientation: vertical
    carousel_animation: true
```

Le choix est indépendant pour chaque menu. Le carrousel est facultatif. Sans activation,
le jeu garde son affichage habituel. Les menus compatibles sont `main`, `miscellaneous`
et `settings`. Activer le carrousel dans `settings` rassemble les réglages sur une roue
unique. Omettre ce réglage pour conserver les onglets.

| Commande | Horizontal | Vertical |
|---|---|---|
| Défilement en boucle | Gauche / Droite | Haut / Bas |
| Rejoindre la barre fixe | Haut / Bas | Gauche / Droite |
| Se déplacer dans la barre | Gauche / Droite | Gauche / Droite |
| Revenir aux cartes | Haut / Bas | Haut / Bas |
| Ouvrir la sélection | Valider | Valider |

Cliquer sur une carte voisine la centre. Cliquer sur la carte centrale ou un bouton
de la barre active son action. Les raccourcis et les confirmations restent en vigueur.
Les commandes suivant/précédent parcourent les cartes puis la barre.

## Apparence

- L’orientation par défaut est horizontale. Une orientation inconnue désactive le carrousel.
- Les cartes verticales du menu horizontal utilisent des visuels en portrait. Pour
  le défilement vertical, privilégier les cartes paysage au format 3,2:1.
- Utiliser des visuels complets, libellé inclus, dans `background.image` et
  `selected.background.image` de chaque bouton. Les chemins partent du dossier du thème.
  Les proportions sont conservées. Sans visuel, le jeu dessine le libellé.
- Le fond vient de `background.image` du menu ou de `images/background.jpg`.
  Un bouton avec un `footer` actif reste en bas. Les actions de retour, réglages,
  redémarrage, sortie, informations, activité, mise à jour et réinitialisation aussi.
  En vertical, le bouton d’accès à Divers rejoint cette barre.
- `carousel_animation: false` permet un changement instantané sur une borne moins rapide.
  `remember: false` désactive la mémorisation de la dernière carte.
- Les thèmes historiques avec `neon_carrousel: true` restent reconnus. Le mode horizontal
  utilise alors les illustrations numérotées de `carrousel/` et les anciens libellés français
  quand le texte du bouton est vide. En vertical, les visuels de barre sont aussi cherchés
  dans `bandeaux/normal/` et `bandeaux/survol/`. Aucun module Python de thème n’est requis.
