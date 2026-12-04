# MARIO KART — Jeu de course 2D

Projet de programmation orientée objet en Python — Master 1 EEA, parcours CIMES, Sorbonne Université.

## Présentation
Ce projet consiste à développer un jeu de course automobile en deux dimensions avec Python et Pygame. Deux joueurs s'affrontent localement sur le même clavier. Le premier à terminer trois tours en validant les points de passage remporte la course.

Le programme repose sur une architecture MVC (Modèle, Vue, Contrôleur), qui sépare la logique du jeu, l'affichage et la gestion des commandes.

## Installation et lancement

### Prérequis

- Python 3.12 ou 3.13
- Pygame 2.6.1

Depuis le dossier contenant `main.py`, installer les dépendances :

```bash
python -m pip install -r requirements.txt
```

Lancer le jeu :

```bash
python main.py
```

Sous Windows, avec Python 3.12 :

```powershell
py -3.12 -m pip install -r requirements.txt
py -3.12 main.py
```

Avec Python 3.13, remplacer `-3.12` par `-3.13`. Sous Linux ou macOS, la commande `python3` peut être utilisée selon l'installation.

## Fonctionnalités prévues et développées

- Course locale à deux joueurs, avec saisie des pseudos.
- Sélection parmi cinq circuits.
- Compte à rebours de trois secondes avant le départ.
- Accélération, freinage, marche arrière et direction.
- Dérapage et comportement physique dépendant du terrain.
- Collisions entre voitures et rebond contre les murs.
- Retour au dernier point de passage en cas de chute dans le vide.
- Validation des points de passage et comptage des tours.
- Chronomètre, pause, redémarrage et gestion du gagnant.
- Affichage des commandes et des raccourcis dans l'interface.

Le mécanisme de boost est prévu dans la physique et la gestion des blocs, mais les cartes de cette version ne contiennent pas de zone de boost.

## Commandes
### Conduite
| Action | Joueur 1 | Joueur 2 |
| :--- | :--- | :--- |
| Accélérer | `Z` ou `W` | Flèche haut |
| Freiner / reculer | `S` | Flèche bas |
| Tourner à gauche | `Q` ou `A` | Flèche gauche |
| Tourner à droite | `D` | Flèche droite |

### Commandes générales
| Écran | Touche ou action | Fonction |
| :--- | :--- | :--- |
| **Menu principal** | `Tab` / Flèche bas | Élément suivant |
| **Menu principal** | Flèche haut | Élément précédent |
| **Menu principal** | Clic gauche | Sélectionner un champ ou démarrer |
| **Menu principal** | Retour arrière | Effacer le dernier caractère du pseudo |
| **Menu principal** | `Entrée` | Valider |
| **Menu principal** | `Échap` | Quitter le jeu |
| **Sélection** | Flèches gauche / droite | Choisir un circuit |
| **Sélection** | `Entrée` | Lancer la course |
| **Sélection** | `Échap` | Revenir au menu |
| **Course** | `P` / `Échap` | Mettre en pause |
| **Course** | `R` | Recommencer |
| **Pause** | `P` / `Échap` | Reprendre |
| **Pause** | `R` | Recommencer |
| **Pause** | `C` | Changer de circuit |
| **Pause** | `M` | Revenir au menu |
| **Fin de course** | `Entrée` | Rejouer |
| **Fin de course** | `Échap` | Revenir au menu |

La souris est utilisée uniquement dans le menu principal.



## Circuits disponibles
| Circuit | Description |
| :--- | :--- |
| **La campagne** | Circuit d'initiation avec un lac gelé au centre. |
| **Lac gelé** | Glace, terre et zones de vide. |
| **La montagne** | Murs et virage en épingle. |
| **La ville de nuit** | Circuit nocturne avec bordures cyan et magenta. |
| **Grand Prix** | Asphalte et vibreurs rouges et blancs. |

Les circuits sont représentés par des grilles de 16 colonnes et 12 lignes. Chaque case mesure 64 × 64 pixels, pour une fenêtre de 1024 × 768 pixels. Le jeu vise une fréquence de 60 images par seconde.

Les terrains possèdent des propriétés physiques différentes :
| Terrain | Description |
| :--- | :--- |
| **Route (`road`)** | Surface de conduite normale |
| **Herbe (`grass`)** | Terrain modifiant la conduite |
| **Terre (`dirt`)** | Terrain aux propriétés spécifiques |
| **Glace (`ice`)** | Faible adhérence, favorisant le dérapage |
| **Vide (`void`)** | Retour automatique au dernier point de passage mémorisé |

## Légende des cartes

| Symbole | Signification |
| --- | --- |
| `R` | Route |
| `G` | Herbe |
| `D` | Terre |
| `I` | Glace |
| `.` | Vide |
| `W` | Mur |
| `F` | Ligne d'arrivée |
| `1`, `2` | Positions de départ |
| `a`, `b`, `c` | Points de passage |

Les cartes peuvent être modifiées dans `model/circuit.py`, en conservant une grille cohérente, les deux départs, la ligne d'arrivée et les points de passage nécessaires.

## Règles de course
Le passage sur un checkpoint enregistre son identifiant pour la voiture concernée. Un tour est validé lorsque la voiture franchit la ligne d'arrivée après avoir validé tous les checkpoints du circuit. Le premier joueur à terminer trois tours remporte la course. La course s'arrête alors pour les deux joueurs et le temps final est affiché.


## Architecture et organisation du code

| Fichier | Responsabilité |
| :--- | :--- |
| `main.py` | Initialise Pygame et lance le contrôleur. |
| `constants.py` | Centralise les dimensions, couleurs, états et paramètres physiques. |
| `game_controller.py` | Coordonne les événements, les mises à jour et l'affichage. |
| `input_handler.py` | Associe les touches aux actions de conduite. |
| `game_model.py` | Gère la course, les collisions, les checkpoints et le gagnant. |
| `car.py` | Représente une voiture et calcule son déplacement. |
| `circuit.py` | Définit les cartes et construit les grilles de terrain. |
| `road_tile.py` | Représente les cases et leurs propriétés. |
| `game_view.py` | Affiche les menus, les circuits, les voitures et les informations de course. |



Le contrôleur utilise une horloge Pygame pour calculer le temps écoulé entre les mises à jour (dt). Le modèle utilise ce pas de temps pour actualiser les voitures et le chronomètre.

## Physique des voitures
Les deux voitures possèdent les mêmes paramètres physiques. L'accélération, le freinage, les vitesses maximales et la vitesse de braquage sont définis dans constants.py.

Les terrains disposent de propriétés différentes : adhérence, frottement de roulement, frottement pendant le dérapage et seuil de dérapage. La route offre une meilleure adhérence que la glace, tandis que l'herbe et la terre modifient le comportement de la voiture.


## Technologies utilisées
- Python 3.12 / 3.13
- Pygame 2.6.1
- Programmation orientée objet
- Architecture MVC
- Git et GitHub




## Guide d'utilisation du jeu
### Menu principal
Saisir les pseudos des deux joueurs (16 caractères maximum par pseudo).
Utiliser Tab ou les flèches haut et bas pour naviguer entre les champs et le bouton de démarrage.
Appuyer sur Entrée pour valider l'élément sélectionné.
Si aucun pseudo n'est renseigné, un nom par défaut est attribué au joueur.

### Sélection du circuit
Utiliser les flèches gauche et droite pour parcourir les circuits disponibles. Appuyer sur Entrée pour lancer la course ou sur Échap pour revenir au menu principal.

### Déroulement de la course
Un compte à rebours de trois secondes précède le départ. Les deux joueurs conduisent simultanément. Chaque joueur doit valider tous les checkpoints avant de franchir la ligne d'arrivée pour comptabiliser un tour.

Le chronomètre mesure le temps de course. Le premier joueur qui termine trois tours gagne.

### Pause
Appuyer sur P ou Échap pendant la course pour mettre le jeu en pause. Le chronomètre et les voitures cessent d'être mis à jour. Il est possible de reprendre la course, de recommencer, de changer de circuit ou de revenir au menu principal.

### Fin de course
Le jeu affiche le nom du gagnant et son temps final. Appuyer sur Entrée pour rejouer sur le même circuit ou sur Échap pour revenir au menu principal.

## Organisation du travail en groupe

Nous avons réalisé ce projet en trinôme, en travaillant collectivement sur les différentes parties du programme. Nous n'avons pas attribué de tâche ou de fichier exclusivement à un membre du groupe. Nous avons échangé sur les choix de conception, les modifications du code et les problèmes rencontrés au cours du développement.

GitHub a été utilisé pour partager le code et enregistrer les contributions au projet.

## Utilisation de l'intelligence artificielle

Nous avons utilisé ChatGPT au cours de ce projet, notamment pour nous aider à comprendre le sujet, réfléchir à la structure du programme, générer des portions de code, corriger des erreurs et expliquer le fonctionnement des méthodes. L'IA nous a également aidés à rédiger et améliorer certains commentaires et la documentation.

Au début du projet, nos compétences en programmation Python et en programmation orientée objet étaient encore limitées pour réaliser seuls l'ensemble des fonctionnalités demandées. Nous avons donc eu recours à l'intelligence artificielle pour nous accompagner dans le développement. Son utilisation ne s'est pas limitée à la correction d'erreurs : elle a aussi contribué directement à la génération du code.

Nous avons ensuite essayé de comprendre le code proposé, de l'adapter à notre projet et de simplifier certaines parties afin de pouvoir les expliquer. Ce projet nous a ainsi permis de progresser dans notre compréhension de Python, de Pygame et de l'architecture MVC.

## État de cette version

La logique de course et les commandes sont présentes dans le code. Dans l'archive examinée, une correction de `view/game_view.py` reste nécessaire : la méthode `_draw_racing()` est appelée mais absente, et la méthode de sélection contient des références à des variables non définies. L'affichage « GO ! » et les aperçus des circuits doivent également être rétablis ou vérifiés après cette correction.
