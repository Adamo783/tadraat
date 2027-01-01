---
name: taddart-npc-ai
description: "IA des PNJ de TADDART dans Unreal Engine 5.9 : StateTree, choix par utilité, Smart Objects, navigation, perception, routines quotidiennes, mémoire et relations sociales. À utiliser pour concevoir, coder, régler ou déboguer le comportement d'un PNJ ou la vie d'un village."
---

# IA des PNJ de TADDART

Toute l'IA vit dans Unreal. Pas de simulation externe, pas de modèle de langage pour décider en jeu.

## Répartition

| Responsabilité | Où |
|---|---|
| Ce qu'est le PNJ (métier, famille, traits, horaires) | `UPrimaryDataAsset` |
| Son état (besoins, mémoire, relations) | `UActorComponent` C++ |
| Le choix de l'activité | StateTree, sélection par utilité |
| L'exécution de l'activité | Smart Object et ses emplacements |
| L'heure et l'état du village | `UWorldSubsystem` |
| Le déplacement | AIController, NavMesh |

Le StateTree lit l'état et demande des actions ; il ne stocke pas la mémoire. Le PNJ reste ainsi testable et sauvegardable.

## StateTree

- Trois niveaux : réaction (danger, dialogue), obligation (travail, rendez-vous), choix libre (besoins). La réaction interrompt, le reste attend une fin propre.
- Le choix libre utilise les comportements de sélection par utilité de StateTree et ses Considerations. Ne pas réécrire un arbitre d'utilité en C++.
- Tâches, conditions et considérations en C++, petites, réutilisables. Pas de travail à chaque tick : réagir à des événements.
- Une tâche qui réserve un Smart Object le libère dans sa sortie d'état, interruption comprise. C'est la fuite la plus fréquente.
- Une transition forcée peut contourner les conditions d'entrée : revérifier les préconditions dans la tâche. Réinitialiser explicitement les données globales qui doivent l'être.

## Utilité

- Scores normalisés de 0 à 1, chaque facteur passé dans une courbe réglable (`UCurveFloat`).
- Multiplier les facteurs indispensables : un seul à zéro élimine l'option.
- Bonus à l'activité en cours et durée minimale, sinon le PNJ hésite sans fin.
- Hasard pondéré entre les meilleures options, avec une graine propre au PNJ, pour pouvoir rejouer un bug.

## Routines

- Créneaux de la journée en données, avec décalage propre à chaque PNJ pour éviter que tout le village sorte en même temps.
- Un créneau donne un lieu et un but, pas un chemin. Si le lieu est pris ou inaccessible, une solution de repli existe toujours.
- Marché, prières, repas, saisons et fêtes changent les horaires : des calendriers en données, documentés et traités avec respect.

## Mémoire et relations

- Souvenir : sujet, type (Gameplay Tag), lieu, date de jeu, intensité, source (vu ou entendu).
- Liste bornée, 32 entrées pour commencer. L'intensité décroît ; on fusionne les souvenirs semblables et on oublie les plus faibles.
- Relation orientée de A vers B : affinité, confiance, respect, de -1 à 1. Stocker seulement les paires qui se connaissent.
- Les relations changent par des événements explicables. Pouvoir répondre à « pourquoi ce PNJ m'évite ? » est une exigence de conception.
- Une rumeur est un souvenir transmis, de confiance réduite, lors d'une vraie rencontre.
- Référencer les PNJ par identifiant stable (`FGuid`), jamais par pointeur : l'autre peut être déchargé par World Partition.

## Passer à l'échelle

| Niveau | Quand | Coût |
|---|---|---|
| Complet | Proche ou en interaction | StateTree, perception, animation complète |
| Réduit | Visible mais loin | Mises à jour espacées, perception coupée |
| Abstrait | Déchargé | Le Subsystem calcule où il devrait être |

Au retour d'un PNJ, le placer d'après sa routine et hors du champ de vision. Commencer avec des Actors et mesurer. Passer à Mass seulement si le nombre de PNJ visibles l'impose.

## Navigation

- Navigation Invokers ou NavMesh limité pour un grand monde ; ne pas générer sur toute la carte.
- Zones et coûts pour préférer les ruelles aux champs. Nav Links pour les échelles et les marches hautes.
- Portes de village étroites : rayon de l'agent testé sur la plus petite porte, évitement activé, et une solution en cas de blocage.

## Déboguer

StateTree Debugger pour les transitions, Gameplay Debugger pour l'état en direct, Visual Logger pour revenir en arrière. Ajouter une catégorie Gameplay Debugger TADDART : besoins, trois meilleurs scores, activité, derniers souvenirs.

## Terminé quand

Un test couvre la règle modifiée ; un village de test tourne plusieurs jours de jeu accélérés sans PNJ bloqué ni Smart Object resté réservé ; le coût IA est mesuré dans Unreal Insights.
