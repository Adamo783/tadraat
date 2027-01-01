# Architecture de TADDART (proposition)

Statut : proposition à valider à la création du projet Unreal. Rien n'est encore implémenté ni testé.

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
  Source/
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

## Ordre de mise en place sur le PC

1. Installer Unreal Engine 5.9, Visual Studio et Git pour Windows (avec Git LFS).
2. Créer le projet C++ vide `Taddart` à la racine du dépôt.
3. Ajouter `.gitignore`, `.gitattributes` et Git LFS **avant** le premier asset binaire.
4. Activer `ModelContextProtocol` et `AllToolsets`, générer `.mcp.json`.
5. Lancer `check-env.ps1`, puis la recette de mise en service de la skill `taddart-quality-assurance`.
6. Seulement ensuite, commencer le jeu.

## Décisions à prendre par le porteur du projet

- Solo ou multijoueur : à trancher avant le premier système, car la réplication ne s'ajoute pas après coup.
- Plateformes et machine minimale : elles fixent le budget graphique.
- Nombre de PNJ visibles en même temps : il décide entre Actors et Mass.
- Région et époque de référence pour l'architecture.
