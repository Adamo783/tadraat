---
name: taddart-environment-art
description: "Création des environnements de TADDART dans Unreal Engine 5.9 : villages et kasbahs amazighs, architecture marocaine, terrain, matériaux de terre et de pierre, éclairage, végétation, PCG et budget graphique. À utiliser pour concevoir, assembler, éclairer, peupler ou optimiser un lieu ou un niveau du jeu."
---

# Environnements de TADDART

## Commencer par une référence précise

« Marocain » n'est pas une direction artistique. Fixer une région, une époque et un statut social, réunir au moins cinq photos de référence, et noter leur source. Ne pas mélanger les régions sans raison dans le récit.

| Région | Construction dominante | Silhouette |
|---|---|---|
| Vallées du Drâa et du Dadès | Pisé, décor en briques crues en haut des tours | Ksour et kasbahs à tours d'angle |
| Haut Atlas | Pierre en bas, terre au-dessus, toits plats | Maisons en gradins sur la pente |
| Anti-Atlas | Pierre sèche ou maçonnée | Volumes bas, greniers fortifiés (agadirs) |
| Villes impériales | Brique, plâtre sculpté, zellige, cèdre | Murs aveugles, patios, riads |

Zellige, plâtre sculpté et grands riads sont surtout urbains : ne pas en couvrir un village de montagne. Les motifs, les inscriptions en tifinagh et les lieux religieux se vérifient avec une source ou une personne compétente, et ne s'inventent pas.

## Kit modulaire

Dimensions de départ, à corriger avec les références :

- Grille de 50 cm, étage de 300 cm, mur en pisé de 50 à 80 cm d'épaisseur à la base.
- Fruit du mur (murs plus étroits en haut) : il fait la silhouette, une boîte verticale paraît fausse.
- Lits de coffrage du pisé visibles tous les 80 à 90 cm, avec trous de boulins.
- Ouvertures petites et rares en bas, plus nombreuses en haut. Portes de 90 à 110 cm.
- Toit-terrasse : poutres, roseaux, terre ; débords et gargouilles visibles.

Pièces : mur droit, angle, tour, acrotère, ouverture, porte, escalier, toit, ruine. Assembler en Level Instances ou Packed Level Actors. Valider le kit en volumes gris, avec le personnage à l'échelle, avant tout détail.

## Matériaux

- Un matériau maître de terre avec paramètres : teinte, paille, humidité à la base, érosion en haut, poussière sur les faces horizontales. Décliner en instances.
- Casser la répétition par variation en coordonnées monde et vertex paint, pas par davantage de textures.
- Albédo de la terre sèche ni trop sombre ni trop saturé, rugosité élevée. Contrôler avec la vue Buffer Visualization. Le soleil rasant révèle le relief : vérifier matin et soir.

## Éclairage

- Base : Directional Light, Sky Atmosphere, Sky Light en capture temps réel, Exponential Height Fog, une seule Post Process Volume globale.
- Régler l'exposition d'abord, en bornant l'auto-exposition, puis l'éclairage. Sinon chaque réglage corrige le précédent.
- Le contraste extérieur brûlant et intérieur sombre fait partie du lieu. L'éclairer par les ouvertures et le rebond Lumen avant d'ajouter des lumières.
- Lumen gère mal les murs trop fins et les meshes d'un seul tenant : murs épais, pièces séparées. Contrôler avec les vues Lumen Scene et Surface Cache.

## Terrain, végétation et PCG

- Landscape avec World Partition ; choisir la taille avant de sculpter.
- Végétation selon le milieu : palmiers et cultures irriguées en fond de vallée, amandiers et noyers en altitude, arganiers au sud-ouest, steppe basse ailleurs. L'eau explique où sont les arbres et les villages.
- PCG pour ce qui suit une règle (champs en terrasses, palmeraies, pierres, touffes) ; placement à la main pour ce que le joueur regarde de près.
- Graphes PCG déterministes : graine exposée, entrées par splines ou volumes, exclusion des chemins et des bâtiments. Générer dans l'éditeur par défaut ; à l'exécution seulement si c'est mesuré utile.
- Feuillage Nanite : géométrie pleine plutôt que cartes alpha. Nanite Foliage et Dynamic Wind ont un statut à vérifier : garder un repli en feuillage classique.

## Budget

Fixer la machine cible, puis partir de 16,6 ms par image à 60 i/s ou 33,3 ms à 30 i/s. Mesurer avec `stat unit`, `stat gpu` et Unreal Insights, sur un point de vue fixe et dans une version packagée.

Ordre de recherche quand le GPU dépasse : ombres virtuelles invalidées par du feuillage animé, overdraw, lumières qui se chevauchent, Lumen, puis densité. Changer une chose à la fois et noter avant/après.

## Terminé quand

Capture prise aux mêmes caméras que les références, à trois heures du jour ; échelle vérifiée avec le personnage ; collisions et navigation vérifiées ; budget mesuré.
