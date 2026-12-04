# MARIO KART — Jeu de course 2D

Projet de programmation orientée objet en Python — Master 1 EEA, parcours CIMES, Sorbonne Université.

## Présentation

Ce projet consiste à développer un jeu de course automobile en deux dimensions avec Python et Pygame. Deux joueurs s'affrontent localement sur le même clavier. Le premier à terminer trois tours en validant les points de passage remporte la course.

Le programme repose sur une architecture MVC (Modèle, Vue, Contrôleur), qui sépare la logique du jeu, l'affichage et la gestion des commandes.

## Installation et lancement

### Prérequis

- Python 3.12 ou 3.13 (développement sous Python 3.13 et essais sous Python 3.12).
- Pygame 2.6.1.

Depuis le dossier contenant `main.py`, ouvrir un terminal et installer les dépendances :

```bash
python -m pip install -r requirements.txt
```

Lancer le jeu :

```bash
python main.py
```

Sous Windows, pour utiliser spécifiquement Python 3.12 :

```powershell
py -3.12 -m pip install -r requirements.txt
py -3.12 main.py
```

Il est également possible d'utiliser `py -3.13` si cette version est installée. L'option `-B` permet d'éviter la création de nouveaux fichiers de cache Python (`python -B main.py`).

## Fonctionnalités

- Course locale à deux joueurs avec saisie des pseudos.
- Sélection parmi cinq circuits avec aperçu miniature.
- Compte à rebours avant le départ (3, 2, 1, GO !).
- Accélération, freinage, marche arrière et direction.
- Dérapage et comportement physique dépendant du terrain.
- Collisions entre voitures et rebond contre les murs.
- Retour automatique au dernier point de passage mémorisé en cas de chute dans le vide.
- Validation des points de passage et comptage des tours.
- Chronomètre, pause, redémarrage et changement de circuit.
- Affichage des commandes, du gagnant et du temps final.

## Commandes

### Conduite

| Action | Joueur 1 | Joueur 2 |
| --- | --- | --- |
| Accélérer | `Z` ou `W` | Flèche haut |
| Freiner / reculer | `S` | Flèche bas |
| Tourner à gauche | `Q` ou `A` | Flèche gauche |
| Tourner à droite | `D` | Flèche droite |

### Commandes générales

| Écran | Touche ou action | Fonction |
| --- | --- | --- |
| Menu principal | `Tab` / Flèche bas | Élément suivant |
| Menu principal | Flèche haut | Élément précédent |
| Menu principal | Clic gauche | Sélectionner un champ ou démarrer |
| Menu principal | Retour arrière | Effacer le dernier caractère du pseudo |
| Menu principal | `Entrée` | Valider |
| Menu principal | `Échap` | Quitter le jeu |
| Sélection du circuit | Flèches gauche / droite | Choisir un circuit |
| Sélection du circuit | `Entrée` | Lancer la course |
| Sélection du circuit | `Échap` | Revenir au menu |
| Course | `P` / `Échap` | Mettre en pause |
| Course | `R` | Recommencer |
| Pause | `P` / `Échap` | Reprendre |
| Pause | `R` | Recommencer |
| Pause | `C` | Changer de circuit |
| Pause | `M` | Revenir au menu |
| Fin de course | `Entrée` | Rejouer |
| Fin de course | `Échap` | Revenir au menu |

La souris est utilisée uniquement dans le menu principal. La fenêtre peut être fermée avec la croix.

## Circuits et terrains

| Circuit | Description |
| --- | --- |
| La campagne | Circuit d'initiation avec un lac gelé au centre. |
| Lac gelé | Glace, terre et zones de vide. |
| La montagne | Murs et virage en épingle. |
| La ville de nuit | Circuit nocturne avec bordures cyan et magenta. |
| Grand Prix | Circuit au style Grand Prix avec vibreurs rouges et blancs. |

Les circuits sont représentés par des grilles de 16 colonnes et 12 lignes. Chaque case mesure 64 × 64 pixels, pour une fenêtre de 1024 × 768 pixels. Le jeu vise une fréquence de 60 images par seconde.

| Terrain | Description |
| --- | --- |
| Route (`road`) | Surface normale offrant une bonne adhérence. |
| Herbe (`grass`) | Terrain ralentissant la voiture et favorisant le dérapage. |
| Terre (`dirt`) | Terrain offrant une adhérence réduite. |
| Glace (`ice`) | Très faible adhérence et faibles frottements. |
| Vide (`void`) | Retour automatique au dernier point de passage mémorisé. |

### Légende des cartes

| Symbole | Signification |
| --- | --- |
| `R` | Route |
| `G` | Herbe |
| `D` | Terre |
| `I` | Glace |
| `.` | Vide |
| `W` | Mur |
| `F` | Ligne d'arrivée |
| `1`, `2` | Positions de départ des joueurs |
| `a`, `b`, `c` | Identifiants des points de passage |

Les cartes sont définies dans `model/circuit.py`.

## Guide d'utilisation et règles de course

### Menu principal

Saisir les pseudos des deux joueurs (16 caractères maximum par pseudo). Utiliser Tab ou les flèches haut et bas pour naviguer entre les champs et le bouton de démarrage. Appuyer sur Entrée pour valider l'élément sélectionné. Si aucun pseudo n'est renseigné, un nom par défaut est attribué au joueur.

### Sélection du circuit

Utiliser les flèches gauche et droite pour parcourir les circuits disponibles et visualiser leurs aperçus. Appuyer sur Entrée pour lancer la course ou sur Échap pour revenir au menu principal.

### Déroulement de la course

Un compte à rebours de trois secondes précède le départ. Les deux joueurs conduisent ensuite simultanément. Le passage sur un checkpoint enregistre son identifiant pour la voiture concernée. Un tour est validé lorsque la voiture atteint la ligne d'arrivée après avoir validé tous les checkpoints du circuit.

Le premier joueur à terminer trois tours remporte la course. La course s'arrête alors pour les deux joueurs et le temps final est affiché.

### Pause et fin de course

Appuyer sur P ou Échap pendant la course pour mettre le jeu en pause. Le chronomètre et les voitures cessent d'être mis à jour. Il est possible de reprendre la course, de recommencer, de changer de circuit ou de revenir au menu principal.

En fin de course, le jeu affiche le nom du gagnant et son temps final. Appuyer sur Entrée pour rejouer sur le même circuit ou sur Échap pour revenir au menu principal.

## Architecture du programme

Le projet utilise l'architecture MVC :

- **Modèle** : données, physique des voitures et règles de course.
- **Vue** : affichage des menus, des circuits, des voitures et des informations de course.
- **Contrôleur** : gestion des entrées des joueurs et coordination du modèle et de la vue.

| Fichier | Responsabilité |
| --- | --- |
| `main.py` | Initialise Pygame et lance le contrôleur. |
| `constants.py` | Centralise les dimensions, couleurs, états et paramètres physiques. |
| `controller/game_controller.py` | Gère la boucle principale, les événements, les mises à jour et l'affichage. |
| `controller/input_handler.py` | Associe les touches aux actions de conduite. |
| `model/game_model.py` | Gère la course, les collisions, les checkpoints et le gagnant. |
| `model/car.py` | Représente une voiture et calcule son déplacement. |
| `model/circuit.py` | Définit les cartes et construit les grilles de terrain. |
| `model/road_tile.py` | Représente les cases et leurs propriétés. |
| `view/game_view.py` | Affiche les menus, les circuits, les voitures et les informations de course. |

Le contrôleur utilise une horloge Pygame pour calculer le temps écoulé entre deux images (`dt`). Le modèle utilise ce pas de temps pour actualiser les voitures et le chronomètre.

## Physique des voitures

Les deux voitures possèdent les mêmes paramètres physiques. L'accélération, le freinage, les vitesses maximales et la vitesse de braquage sont définis dans `constants.py`.

Les terrains disposent de propriétés différentes : adhérence, frottements de roulement, frottements pendant le dérapage et seuil de dérapage. La route offre une meilleure adhérence que la glace, tandis que l'herbe et la terre modifient le comportement de la voiture.

## Technologies utilisées

- Python 3.12 / 3.13.
- Pygame 2.6.1.
- Programmation orientée objet (POO).
- Architecture MVC.
- Git et GitHub pour le partage du code et le suivi des modifications.

## Organisation du travail en groupe

Nous avons réalisé ce projet en trinôme. Nous avons travaillé ensemble sur les différentes parties du programme, sans attribuer de tâche ou de fichier exclusivement à une seule personne. Nous avons échangé sur les choix de conception, les modifications du code et les difficultés rencontrées pendant le développement.

Nous avons utilisé GitHub pour partager le code et enregistrer les contributions des membres du groupe.

## Utilisation de l'intelligence artificielle

Nous avons utilisé ChatGPT pour nous accompagner dans la réalisation de ce projet. Nos compétences en Python et en programmation orientée objet ne nous permettaient pas encore de réaliser seules l'ensemble des fonctionnalités demandées. Nous avons donc utilisé l'intelligence artificielle pour générer des parties du code, comprendre certaines consignes du sujet, réfléchir à la conception du programme, corriger des erreurs et améliorer les commentaires et la documentation.

Notre utilisation de l'IA ne s'est donc pas limitée au débogage : elle a également contribué directement à l'écriture du code. Nous avons ensuite essayé de comprendre les méthodes proposées, de les adapter à notre projet et de simplifier certaines parties pour mieux maîtriser leur fonctionnement.

Ce travail nous a permis de progresser dans notre compréhension de Python, de Pygame, de la programmation orientée objet et de l'architecture MVC.
