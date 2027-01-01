---
name: taddart-quality-assurance
description: "Qualité de TADDART sous Unreal Engine 5.9 : compilation C++, compilation de tous les Blueprints, validation des données, tests automatisés, régressions, benchmarks et mise en service de l'éditeur avec MCP. À utiliser avant un commit important, après une modification du code ou des assets, pour écrire un test, ou pour vérifier l'installation du PC."
---

# Assurance qualité de TADDART

Règle : un résultat n'est annoncé réussi que s'il a été exécuté sur une machine avec Unreal, journal à l'appui. Sinon écrire « non testé ».

## Scripts (PowerShell, sur le PC Windows)

Depuis la racine du dépôt :

- `.claude/skills/taddart-quality-assurance/scripts/check-env.ps1` : diagnostic en lecture seule (moteur, Visual Studio, bash, Git LFS, plugins, port MCP).
- `.claude/skills/taddart-quality-assurance/scripts/run-checks.ps1` : C++, Blueprints, validation des données, tests. S'arrête au premier échec. Options : `-EngineRoot`, `-TestFilter`, `-SkipBuild`.

Fermer l'éditeur avant `run-checks.ps1` : Live Coding bloque la compilation. Si Windows refuse un script, ne pas changer la politique de sécurité sans l'accord de l'utilisateur.

## Quel contrôle pour quel changement

| Changement | Minimum |
|---|---|
| Corps de fonction C++ | Live Coding et tests du système |
| En-tête, `Build.cs`, `.uproject`, redirection | `run-checks.ps1` complet |
| Blueprint ou Data Asset | Blueprints, validation des données, tests liés |
| Matériau, mesh, niveau | Validation, captures et mesure sur les caméras fixes |
| Version du moteur ou plugin | Tout, plus un packaging et un benchmark |

## Écrire des tests

- Règle pure (utilité, mémoire, relations) : test d'automatisation C++ sans niveau. C'est le plus rapide, donc le défaut.
- Comportement dans un monde : Functional Test dans une petite carte `Maps/Tests/L_Test_<Système>`.
- Nom `Taddart.<Système>.<Comportement>`, pour filtrer sur `Taddart`.
- Graine fixe, pas de `Delay` arbitraire : attendre une condition avec une limite de temps.
- Un bug corrigé commence par un test qui échoue.
- `-NullRHI` convient à la logique, pas aux captures ni aux mesures graphiques.

## Validation des données

Écrire des `UEditorValidatorBase` dans `TaddartEditor` pour : préfixes de nom, références vers `Developers`, Smart Objects sans emplacement, routines sans solution de repli. Un contrôle fait deux fois à la main devient un validateur.

## Benchmarks

- Caméras fixes, même résolution, même scalabilité, même heure de jeu, version Test packagée. Jamais dans l'éditeur pour un chiffre de référence.
- Ignorer le premier passage (shaders, streaming). Trois passages, garder la médiane.
- Noter temps moyen, 99e centile, mémoire, matériel, commit. Une moyenne seule cache les saccades.
- Alerte à plus de 5 % de dégradation au-delà du bruit mesuré.

## Mise en service du PC

À faire une fois, éditeur ouvert, dans l'ordre. S'arrêter au premier échec et noter la preuve.

1. `check-env.ps1` sans échec.
2. MCP : `/mcp` affiche la connexion, puis `list_toolsets` répond.
3. Lecture : lister les acteurs du niveau ouvert. Une connexion affichée ne prouve pas que l'éditeur répond.
4. Blueprint : créer `/Game/Developers/SmokeTest/BP_SmokeTest` (parent Actor), ajouter une variable, compiler, lire le statut renvoyé, sauvegarder.
5. Capture du viewport, puis ouvrir l'image et vérifier qu'elle n'est ni noire ni vide.
6. Test : lancer un test du moteur déjà présent, puis lire le nombre de tests exécutés. Zéro test exécuté est un échec.
7. Supprimer uniquement le dossier `SmokeTest`, avec l'accord de l'utilisateur.

Découvrir les noms d'outils avec `describe_toolset` ; ne pas les supposer.
