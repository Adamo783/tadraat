# Notes UE 5.9

Relevées le 2027-01-01 à travers des extraits de recherche : les pages d'Epic n'ont pas pu être ouvertes directement. **À confirmer sur le PC** avant de s'appuyer dessus (notes de version, champ `IsExperimentalVersion`/`IsBetaVersion` des `.uplugin`, aide des CVars dans la console).

## Outils Windows

| Élément | Relevé |
|---|---|
| Visual Studio | 2026 recommandé, 2022 17.14 minimum |
| MSVC | 14.50 recommandé, 14.51 non pris en charge ; 14.44.35211 utilisé pour les builds d'Epic |
| Windows SDK | 10.0.22621 minimum, 10.0.26100 par défaut |

## Changements utiles à TADDART

- **Unreal MCP** : Experimental. Démarrage automatique activé par défaut, sur `http://127.0.0.1:8000/mcp`, sans authentification. Ne jamais exposer ce port. Le README du plugin Epic décrit encore un démarrage manuel.
- **MegaLights** : Beta en 5.7, statut 5.9 non confirmé. Plusieurs CVars passent de `r.MegaLights.*` à `r.LightCulling.*`. Le traçage par Global SDF est retiré.
- **Lumen** : `r.LumenScene.GPUDrivenUpdate` est retiré.
- **Nanite Foliage** : Experimental en 5.7, statut 5.9 non confirmé.
- **Dynamic Wind** : Experimental. Réglages `DynamicWind.Mode` et `DynamicWind.Force.Enable`.
- **PCG** : Production-Ready depuis la 5.7.
- **Substrate** : Beta en 5.5, statut 5.9 non confirmé.
- **StateTree** : une transition forcée entre directement dans l'état sans évaluer ses conditions d'entrée ; les évaluateurs et tâches globaux gardent leurs données entre transitions de racine à racine.
- **Mass Characters** : Experimental.

## Sources

- https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes
- https://dev.epicgames.com/documentation/unreal-engine/unreal-mcp-in-unreal-editor
- https://dev.epicgames.com/documentation/unreal-engine/setting-up-visual-studio-development-environment-for-cplusplus-projects-in-unreal-engine
