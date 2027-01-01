---
name: taddart-unreal-development
description: "Conventions C++, Blueprints et organisation du projet TADDART sous Unreal Engine 5.9. À utiliser pour créer ou modifier un module, une classe, un composant, un Subsystem, un Blueprint, un .uproject, un Build.cs ou une configuration de TADDART, et pour choisir entre C++ et Blueprint. Pour agir dans l'éditeur ouvert, combiner avec unreal-mcp."
---

# Développement Unreal de TADDART

Lire `docs/ARCHITECTURE.md` avant d'ajouter un module ou un système. Pour une fonction récente du moteur, lire `references/ue59-notes.md`.

## Avant de coder

1. Chercher si Unreal le fait déjà (module, plugin, Subsystem). Si oui, l'utiliser ou l'étendre.
2. Vérifier l'API dans les en-têtes du moteur installé (`Engine/Source`, `Engine/Plugins`), pas de mémoire : les signatures changent entre versions.
3. Annoncer le statut des plugins Experimental ou Beta nécessaires et prévoir un repli.

## C++ ou Blueprint

Le projet commence **sans C++**. Le tableau dit où irait chaque chose une fois le C++ adopté ; d'ici là, tout se fait en Blueprint, avec des composants et des interfaces petits, faciles à migrer. Les règles C++ ci-dessous ne s'appliquent qu'ensuite.

| En C++ | En Blueprint |
|---|---|
| Règles du jeu, état sauvegardé ou répliqué | Assemblage de composants, réglages |
| Boucles sur beaucoup d'objets, tout Tick | Réactions visuelles et sonores |
| Types partagés (structs, enums, interfaces) | Interface UMG, séquences scriptées |
| Ce qui doit être testé unitairement | Variantes d'un même objet |

Modèle courant : classe C++ abstraite `UCLASS(Abstract, Blueprintable)`, enfant `BP_` pour les données, `BlueprintImplementableEvent` pour l'habillage. Un graphe qui contient une règle du jeu ou ne tient plus à l'écran passe en C++.

## Règles C++

- Membres UObject en `UPROPERTY()` avec `TObjectPtr`. Sans `UPROPERTY`, le ramasse-miettes peut détruire l'objet. Référence non possédante : `TWeakObjectPtr`.
- Références d'assets lourds en `TSoftObjectPtr`, chargées en asynchrone. Une référence dure dans une classe centrale charge tout le graphe d'assets.
- `PrimaryActorTick.bCanEverTick = false` par défaut. Préférer timers, délégués ou événements ; justifier tout Tick.
- Un comportement réutilisable est un `UActorComponent`, pas une nouvelle classe de base.
- Services : `UWorldSubsystem` (vie du niveau), `UGameInstanceSubsystem` (vie de la partie).
- `check` pour un invariant de programmation, `ensureMsgf` pour une erreur récupérable, log dans une catégorie `LogTaddart*` pour les données.
- Jamais de modification des sources du moteur.
- Dépendances de module en `PrivateDependencyModuleNames`, sauf type exposé dans un en-tête public.

## Compiler

- Corps de fonction modifié : Live Coding.
- En-tête, `UPROPERTY`, `UFUNCTION`, constructeur ou `Build.cs` modifié : fermer l'éditeur et compiler complètement. Live Coding peut laisser des instances incohérentes, puis sauvegardées dans les assets.
- Renommer une classe ou une propriété utilisée par des assets : ajouter un `CoreRedirects` dans `Config/DefaultEngine.ini` dans le même commit, sinon les Blueprints perdent leurs données.

## Nommage

`BP_` Blueprint, `WBP_` widget, `ABP_` animation, `M_` matériau, `MI_` instance, `MF_` fonction de matériau, `T_` texture, `SM_` mesh statique, `SK_` mesh skeletal, `ST_` StateTree, `SO_` Smart Object, `PCG_` graphe PCG, `DA_` Data Asset, `DT_` Data Table, `IA_`/`IMC_` entrées, `L_` niveau. Noms en anglais, sans accent ni espace.

## Git et fichiers binaires

- `.uasset` et `.umap` ne se fusionnent pas : Git LFS, verrouillage si plusieurs personnes, One File Per Actor pour les niveaux.
- Ne jamais versionner `Binaries`, `Intermediate`, `Saved`, `DerivedDataCache`.
- Déplacer ou renommer un asset depuis l'éditeur, jamais dans l'explorateur, puis corriger les redirecteurs.
- Commit avant toute modification en masse par MCP : l'annulation de l'éditeur ne suffit pas.

## Terminé quand

Compilation complète sans nouvel avertissement, Blueprints compilés, test ajouté si une règle change : voir `taddart-quality-assurance`.
