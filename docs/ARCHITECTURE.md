# Architecture de TADDART (proposition)

Statut : projet Blueprint créé (`Taddart.uproject`), premier village en volumes construit par `Content/Python/taddart_village`. Pas encore exécuté dans Unreal.

## Principe

Unreal Engine 5.9 est le moteur du jeu. Le code de TADDART ne contient que ce qui est propre au jeu. Rendu, physique, navigation, animation, son, streaming et interface viennent du moteur.

| Besoin | Solution Unreal |
|---|---|
| Grand monde extérieur | World Partition, Data Layers, HLOD |
| Placement procédural | PCG |
| Éclairage et géométrie | Lumen, Nanite, Virtual Shadow Maps |
| Décisions des PNJ | StateTree (sélection par utilité) |
| Interactions avec les lieux | Smart Objects |
| Déplacement | NavMesh (Recast), navigation invokers |
| Entrées du joueur | Enhanced Input |
| Interface | UMG, CommonUI si manette |
| Étiquettes et états | Gameplay Tags |
| Données de conception | Data Assets, Data Tables |
| Sauvegarde | USaveGame avec numéro de version |
| Tests | Automation Framework, Functional Tests |

Gameplay Ability System et Mass ne sont pas retenus par défaut. GAS se justifie si le jeu a des capacités, coûts et effets nombreux ; Mass si des centaines de PNJ doivent vivre en même temps.

## Arborescence prévue

```
<racine du dépôt>/
  Taddart.uproject
  Config/
  Tools/              scripts Windows
  Source/             seulement si le C++ devient nécessaire
    Taddart/          module runtime : règles du jeu
    TaddartEditor/    module éditeur : validateurs, outils
    TaddartTests/     tests automatisés (jamais livré)
  Content/
    Taddart/          tout le contenu propre au jeu
      Core/  Characters/  Environment/  Materials/  AI/  UI/  Maps/
    Developers/       essais personnels, jamais référencés par le jeu
  docs/
  .claude/skills/
```

## Dépendances

- `TaddartEditor` et `TaddartTests` dépendent de `Taddart`. Jamais l'inverse.
- Un Blueprint hérite d'une classe C++ de TADDART quand il porte une règle du jeu. Le C++ ne référence jamais un Blueprint par son chemin.
- Les systèmes globaux sont des Subsystems, pas des singletons ni des managers posés dans le niveau.

## Mise en place sur le PC

1. Installer Unreal Engine 5.9 (avec Templates and Feature Packs) et Git pour Windows. Visual Studio est inutile tant que le projet n'a pas de C++.
2. Cloner le dépôt et lancer `Tools/Setup-Taddart.ps1`.
3. Suivre la mise en service de la skill `taddart-quality-assurance`.

Le personnage jouable vient du modèle Third Person d'Epic, copié depuis le moteur local et exclu de Git. Il sera remplacé par le personnage de TADDART.

`L_Village` n'est construit qu'une fois. Ensuite le niveau se modifie dans l'éditeur, pas dans `layout.py`.

## Décisions à prendre par le porteur du projet

- Solo ou multijoueur : à trancher avant le premier système, car la réplication ne s'ajoute pas après coup.
- Plateformes et machine minimale : elles fixent le budget graphique.
- Nombre de PNJ visibles en même temps : il décide entre Actors et Mass.
- Région et époque de référence pour l'architecture.
