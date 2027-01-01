---
name: taddart-technical-art
description: "Direction technique artistique de TADDART sous Unreal Engine 5.9 : matériaux et shaders, personnages, vêtements amples, animation, import d'assets, LOD et optimisation. À utiliser pour créer ou corriger un matériau, importer un mesh, une texture ou une animation, monter un personnage, simuler un tissu ou réduire le coût d'un asset."
---

# Technical art de TADDART

Composition des lieux et éclairage : `taddart-environment-art`.

## Import

- Centimètres, Z vers le haut, pivot au point de pose (au sol pour un objet, au gond pour une porte), transformations appliquées avant export.
- Via Interchange, avec un preset de projet partagé plutôt que des réglages refaits à chaque import.
- Garder le fichier source et la licence de chaque asset. Aucun asset sans provenance connue.
- Textures : puissances de deux ; sRGB seulement pour la couleur ; normales en compression Normalmap et format DirectX ; AO, rugosité et métal regroupés dans une texture masque sans sRGB.
- Après import : échelle face au mannequin, collision, slots de matériaux, Nanite, densité de texels.

## Matériaux

- Peu de matériaux maîtres (opaque, feuillage, tissu, peau, décal), beaucoup d'instances.
- Chaque Static Switch multiplie les permutations : réserver aux vraies différences de coût. Un simple réglage est un paramètre scalaire.
- Logique commune en Material Functions. Custom HLSL en dernier recours, commenté.
- Opaque par défaut. Masked coûte sur Nanite, translucide coûte partout.
- Paramètres globaux (vent, humidité, heure) en Material Parameter Collection ; valeurs par objet en Custom Primitive Data, pour éviter les instances dynamiques en masse.
- Substrate : décider une fois pour tout le projet, avant la bibliothèque de matériaux.

## Personnages

- Un squelette commun par famille de corps ; adapter les animations avec IK Rig et IK Retargeter.
- MetaHuman pour les visages proches, sous réserve de coût mesuré ; versions allégées pour la foule.
- Variété par pièces (tête, vêtement, coiffe, accessoire) et teintes, pas par personnages uniques. Évaluer Mutable si les combinaisons deviennent coûteuses.

## Vêtements amples

Djellaba, burnous, haïk, tissages : le tissu est au cœur du rendu et du coût.

- Trois niveaux : simulation Chaos Cloth pour les personnages proches, os secondaires ou Rigid Body pour la distance moyenne, animation simple au loin.
- Simuler un mesh basse résolution qui pilote le mesh affiché. Peindre à zéro épaules et ceinture.
- Capsules de collision ajustées aux cuisses et aux mollets ; tester marche, course, assis et accroupi avant de valider.
- Supprimer le corps caché sous le vêtement : moins de traversées, moins de coût.
- Motifs et bijoux selon une région et une source documentées, pas un motif générique.

## Animation

- Logique dans `NativeThreadSafeUpdateAnimation` ou des fonctions thread-safe ; rien de lourd dans l'Event Graph.
- Locomotion du joueur : Motion Matching si une base de mouvements suffisante et sous licence existe, sinon blend spaces. Ne pas le choisir sans données.
- Interactions : montages et Motion Warping pour s'aligner sur les Smart Objects.
- Foule : Animation Budget Allocator, fréquence réduite avec la distance, plugin Animation Sharing pour les poses communes. Leader Pose sert aux pièces d'un même personnage, pas à la foule.

## Optimiser

1. Mesurer et dire ce qui limite : Game, Draw, RHI ou GPU (`stat unit`).
2. Détailler : `stat gpu`, Unreal Insights, vues Nanite, Shader Complexity, Size Map pour la mémoire.
3. Corriger la première cause, remesurer au même endroit, noter l'écart.

Nanite pour les meshes opaques denses. Skeletal Meshes non Nanite, translucides et replis gardent des LOD. Ne jamais annoncer un gain sans mesure avant/après.

## Terminé quand

Asset bien nommé et placé, références vérifiées (Reference Viewer), aucun avertissement à l'import, aspect contrôlé de jour et en intérieur, coût mesuré s'il est répété ou proche de la caméra.
