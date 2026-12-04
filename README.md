MARIO KART — Jeu de course 2D
Projet de programmation orientée objet en Python — Master 1 EEA, parcours CIMES, Sorbonne Université.

Présentation 
Ce projet consiste à développer un jeu de course automobile en deux dimensions avec Python et Pygame. Deux joueurs s'affrontent localement sur le même clavier. Le premier à terminer trois tours en validant les points de passage remporte la course.

Le programme repose sur une architecture MVC (Modèle, Vue, Contrôleur), qui sépare la logique du jeu, l'affichage et la gestion des commandes.

Installation et lancement
Prérequis : Python 3 (développement sous Python 3.13) et Pygame 2.6.1.

Depuis le dossier contenant main.py, ouvrir un terminal et installer Pygame :

python -m pip install pygame==2.6.1
Lancer le jeu :

python main.py
Sous Windows, il est également possible d'utiliser py -3.13 main.py. Pour éviter la création des fichiers de cache Python, utiliser python -B main.py.

Fonctionnalités
Course locale à deux joueurs, avec saisie des pseudos.
Sélection parmi cinq circuits avec aperçu miniature.
Compte à rebours avant le départ et affichage « GO ! ».
Accélération, freinage, marche arrière et direction.
Dérapage et comportement physique dépendant du terrain.
Collisions entre voitures et rebond contre les murs.
Retour automatique au dernier point de passage en cas de chute dans le vide ou de sortie de la carte.
Zones de boost intégrées au circuit.
Validation des points de passage et comptage des tours.
Chronomètre, pause et affichage du gagnant et du temps final.
La version CIMES ne comporte pas les objets aléatoires ni la personnalisation des caractéristiques physiques des voitures. Les résultats ne sont pas enregistrés dans un fichier JSON.

Commandes
Action	Joueur 1	Joueur 2
Accélérer	Z ou W	Flèche haut
Freiner / reculer	S	Flèche bas
Tourner à gauche	Q ou A	Flèche gauche
Tourner à droite	D	Flèche droite
Le menu permet de saisir les pseudos, de choisir un circuit avec les flèches gauche et droite et de valider avec Entrée. Échap permet notamment de revenir au menu depuis la sélection ou la fin de course. En fin de course, Entrée permet de rejouer le même circuit.

Circuits disponibles
Circuit	Description
Boucle paisible	Circuit d'initiation avec un lac gelé au centre.
Lac gelé	Glace, terre et zones de vide.
Virage nocturne	Murs et virage en épingle.
Neon Racing	Ambiance nocturne et bordures cyan et magenta.
Grand Prix F1	Asphalte et vibreurs rouges et blancs.
Les circuits sont représentés par des grilles de 16 colonnes et 12 lignes. Chaque case mesure 64 × 64 pixels, pour une fenêtre de 1024 × 768 pixels. Le jeu vise une fréquence de 60 images par seconde.

Légende des cartes
Symbole	Signification
R	Route
G	Herbe
D	Terre
I	Glace
.	Vide
W	Mur
F	Ligne d'arrivée
B	Boost
1, 2	Positions de départ
a, b, c	Points de passage
Les cartes peuvent être modifiées dans model/circuit.py, en conservant une grille cohérente, les deux départs, la ligne d'arrivée et les points de passage nécessaires.

Règles de course
Le passage sur un checkpoint enregistre son identifiant pour la voiture concernée. Un tour est validé lorsque la voiture franchit la ligne d'arrivée après avoir validé tous les checkpoints du circuit. Le premier joueur à terminer trois tours remporte la course. La course s'arrête alors pour les deux joueurs et le temps final est affiché.

Architecture du projet
projet_course_2d/
├── main.py
├── constants.py
├── controller/
│   ├── __init__.py
│   ├── game_controller.py
│   └── input_handler.py
├── model/
│   ├── __init__.py
│   ├── game_model.py
│   ├── car.py
│   ├── circuit.py
│   └── road_tile.py
├── view/
│   ├── __init__.py
│   └── game_view.py
└── README.md
Fichier	Responsabilité
main.py	Initialise Pygame et lance le contrôleur.
constants.py	Centralise les dimensions, couleurs, états et paramètres physiques.
game_controller.py	Coordonne les événements, les mises à jour et l'affichage.
input_handler.py	Associe les touches aux actions de conduite.
game_model.py	Gère la course, les collisions, les checkpoints et le gagnant.
car.py	Représente une voiture et calcule son déplacement.
circuit.py	Définit les cartes et construit les grilles de terrain.
road_tile.py	Représente les cases et leurs propriétés.
game_view.py	Affiche les menus, les circuits, les voitures et les informations de course.
Boucle principale
```mermaid
flowchart TD
    A[Lecture des événements et commandes] --> B[Mise à jour du modèle]
    B --> C[Affichage par la vue]
    C --> A
```
Le contrôleur utilise une horloge Pygame pour calculer le temps écoulé entre les mises à jour (dt). Le modèle utilise ce pas de temps pour actualiser les voitures et le chronomètre.

Physique des voitures
Les deux voitures possèdent les mêmes paramètres physiques. L'accélération, le freinage, les vitesses maximales et la vitesse de braquage sont définis dans constants.py.

Les terrains disposent de propriétés différentes : adhérence, frottement de roulement, frottement pendant le dérapage et seuil de dérapage. La route offre une meilleure adhérence que la glace, tandis que l'herbe et la terre modifient le comportement de la voiture.

Les zones de boost augmentent temporairement les performances de la voiture. Les collisions entre voitures sont traitées à partir de leur distance et de leurs vitesses relatives.

Technologies utilisées
Python 3.13
Pygame 2.6.1
Programmation orientée objet
Architecture MVC
Documentation et dépôt
Les classes et méthodes sont documentées par des docstrings et des commentaires en français. L'étiquette [TERRA-7] identifie les classes de terrain conformément au cahier des charges.

Les dossiers __pycache__, les fichiers .pyc et les paramètres locaux de VS Code ne sont pas nécessaires au dépôt GitHub. Les fichiers __init__.py sont conservés pour identifier les packages Python.

Guide d'utilisation du jeu
1. Démarrer une partie
Au lancement du programme, le menu principal s'affiche.

Saisir le pseudo de chaque joueur dans les champs correspondants.

Utiliser la touche Tab pour passer d'un champ à l'autre.

Sélectionner le bouton « DÉMARRER » et valider avec Entrée.

2. Choisir un circuit
Le menu de sélection permet de parcourir les cinq circuits disponibles. Chaque circuit possède un nom, une description et un aperçu miniature.

Utiliser les flèches gauche et droite pour parcourir les circuits.

Appuyer sur Entrée pour valider le circuit choisi.

Appuyer sur Échap pour revenir au menu principal.

3. Déroulement de la course
Les deux voitures sont placées sur leurs positions de départ respectives. Un compte à rebours de trois secondes précède le lancement de la course.

Lorsque le message « GO ! » apparaît, les joueurs peuvent commencer à conduire.

Chaque joueur doit :

Contrôler sa voiture à l'aide des touches du clavier.

Adapter sa conduite aux différents terrains.

Utiliser les zones de boost pour accélérer.

Éviter les collisions et les obstacles.

Valider tous les checkpoints avant de franchir la ligne d'arrivée.

Effectuer trois tours pour remporter la course.

Le tableau de bord affiche les pseudos, le nombre de tours, le chronomètre, les commandes et les effets actifs, comme le dérapage ou le turbo.

4. Mettre la course en pause
Le menu de pause permet de suspendre temporairement la course, de reprendre la partie, de recommencer, de changer de circuit ou de revenir au menu principal.

5. Fin de la course
Dès qu'un joueur termine ses trois tours, la course s'arrête pour les deux participants.

L'écran de fin de course affiche le pseudo du gagnant ainsi que son temps final.

Les joueurs peuvent ensuite :

Appuyer sur Entrée pour recommencer sur le même circuit.

Appuyer sur Échap pour revenir au menu principal.

Les résultats ne sont pas sauvegardés après la fermeture du jeu.
