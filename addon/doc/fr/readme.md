# Mode navigation Markdown pour le Bloc-notes

Une extension pour le lecteur d'écran NVDA qui active le mode navigation standard (tampon virtuel) et la navigation rapide dans les documents Markdown édités dans le Bloc-notes de Microsoft.

## Compatibilité

* Version de NVDA : 2019.3 et supérieures
* Bloc-notes Windows : Compatible à la fois avec les anciennes versions (utilisant la classe de contrôle `Edit`) et les versions modernes de Windows 11 (utilisant la classe de contrôle `RichEditD2DPT`).

## Prérequis pour le Bloc-notes moderne (Windows 11)

Pour les utilisateurs exécutant des versions récentes du Bloc-notes de Windows 11 avec prise en charge native du Markdown :
Vous devez régler le mode d'affichage sur Syntaxe pour que les commandes du mode navigation fonctionnent correctement.

1. Ouvrez un document ayant l'extension .md (l'option de menu Markdown n'apparaît que lorsqu'un fichier `.md` est ouvert).
2. Allez dans la barre de menus : Affichage > Markdown.
3. Sélectionnez et cochez Syntaxe.

### Important

Avec la version moderne du Bloc-notes de Windows 11, les éléments du mode navigation ne peuvent pas être analysés ni parcourus si le Bloc-notes reste en affichage formaté ou en affichage texte brut standard.

## Fonctionnalités et raccourcis de navigation

Lorsque le mode navigation est activé, vous pouvez interagir avec le document à l'aide de la navigation rapide par touche unique :

* H / Maj+H | Atteindre le titre suivant / précédent (tout niveau) ;
* 1 à 6 / Maj+1 à 6 | Atteindre le titre suivant / précédent au niveau spécifié (1 à 6) ;
* K / Maj+K | Atteindre le lien suivant / précédent ;
* Q / Maj+Q | Atteindre la citation suivante / précédente ;
* L / Maj+L | Atteindre la liste suivante / précédente ;
* I / Maj+I | Atteindre l'élément de liste suivant / précédent.

### Boîte de dialogue Liste des éléments

Appuyez sur NVDA+F7 en mode navigation pour ouvrir la boîte de dialogue Liste des éléments. Cela vous permet d'examiner et d'atteindre directement :
- Les titres
- Les liens
- Les citations
- Les listes
