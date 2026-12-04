import sys
import pygame
from constants import WINDOW_WIDTH, WINDOW_HEIGHT, FPS, GameState
from model.game_model import GameModel
from view.game_view import GameView
from controller.input_handler import InputHandler
from model.car import Car

class GameController:

    def __init__(self):
        # fenêtre du jeu
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))

        # horloge pour gérer le temps et les FPS
        self.clock = pygame.time.Clock()

        # Initialiser le modèle, la vue et le gestionnaire des commandes
        self.model = GameModel()
        self.view = GameView(self.screen)
        self.input_handler = InputHandler()

        # Indique si le programme est en cours d'exécution
        self.running = True

    def run(self) -> None:
        # Boucle principale du jeu
        while self.running:

            # Calculer le temps écoulé entre deux images en secondes
            dt = min(self.clock.tick(FPS) / 1000.0, 0.05) # Limiter ce temps à 0.05 s pour éviter les grands déplacements

            # Récupérer les événements du clavier et de la souris
            self.handle_events()

            # Mettre à jour le jeu
            self.update(dt)

            # Actualiser l'affichage
            self.render()

    def handle_events(self) -> None:
        # Parcourir les événements détectés par Pygame
        for event in pygame.event.get():

            # Fermer le jeu si le joueur ferme la fenêtre
            if event.type == pygame.QUIT:
                self.quit()

            # Détecter l'appui sur une touche du clavier
            elif event.type == pygame.KEYDOWN:

                # Traiter les touches selon l'état du jeu
                if self.model.state == GameState.MENU:
                    self.handle_menu_key(event.key, event.unicode)
                else:
                    self.handle_keydown(event.key)

            # Détecter un clic gauche de la souris
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.model.state == GameState.MENU:

                    # Vérifier si le joueur clique sur un champ de pseudo
                    for i, rect in enumerate(self.view.name_rects):
                        if rect.collidepoint(event.pos):
                            self.model.menu_index = i

                    # Passer au choix du circuit si le bouton Démarrer est cliqué
                    if self.view.start_rect.collidepoint(event.pos):
                        self.model.state = GameState.CIRCUIT_SELECTION

    def handle_keydown(self, key: int) -> None:

        # Récupérer l'état actuel du jeu
        state = self.model.state

        # Gérer les touches dans le menu de sélection du circuit
        if state == GameState.CIRCUIT_SELECTION:
            self.handle_circuit_key(key)

        # Gérer les touches pendant la course
        elif state == GameState.RACING:
            self.handle_racing_key(key)

        # Gérer les commandes du menu de pause
        elif state == GameState.PAUSED:

            # Reprendre la course avec Échap ou P
            if key in (pygame.K_ESCAPE, pygame.K_p):
                self.model.state = GameState.RACING

            # Recommencer la course avec R
            elif key == pygame.K_r:
                self.start_race()

            # Changer de circuit avec C
            elif key == pygame.K_c:
                self.model.state = GameState.CIRCUIT_SELECTION

            # Revenir au menu principal avec M
            elif key == pygame.K_m:
                self.return_to_menu()

        # Gérer les commandes après la fin de la course
        elif state == GameState.FINISHED:

            # Rejouer sur le même circuit
            if key == pygame.K_RETURN:
                self.start_race()

            # Revenir au menu principal
            elif key == pygame.K_ESCAPE:
                self.return_to_menu()


    def handle_menu_key(self, key: int, character: str = "") -> None:

        # Récupérer l'indice de l'élément sélectionné dans le menu
        i = self.model.menu_index

        # Sélectionner l'élément précédent
        if key == pygame.K_UP:
            self.model.menu_index = (i - 1) % 3

        # Sélectionner l'élément suivant
        elif key in (pygame.K_TAB, pygame.K_DOWN):
            self.model.menu_index = (i + 1) % 3

        # Valider avec la touche Entrée
        elif key == pygame.K_RETURN:

            # Passer au champ suivant si un pseudo est sélectionné
            if i < 2:
                self.model.menu_index += 1

            # Passer au choix du circuit si le bouton Démarrer est sélectionné
            else:
                self.model.state = GameState.CIRCUIT_SELECTION

        # Quitter le jeu avec Échap
        elif key == pygame.K_ESCAPE:
            self.quit()

        # Gérer la saisie des pseudos
        elif i < 2:

            # Supprimer le dernier caractère avec Retour arrière
            if key == pygame.K_BACKSPACE:
                self.model.player_names[i] = self.model.player_names[i][:-1]

            # Ajouter un caractère en limitant le pseudo à 16 caractères
            elif character.isprintable() and len(self.model.player_names[i]) < 16:
                self.model.player_names[i] += character


    def handle_circuit_key(self, key: int) -> None:

        # Récupérer le nombre de circuits disponibles
        count = self.model.circuit_count()

        # Sélectionner le circuit précédent
        if key == pygame.K_LEFT:
            self.model.selected_circuit = (self.model.selected_circuit - 1) % count

        # Sélectionner le circuit suivant
        elif key == pygame.K_RIGHT:
            self.model.selected_circuit = (self.model.selected_circuit + 1) % count

        # Lancer la course sur le circuit sélectionné
        elif key == pygame.K_RETURN:
            self.start_race()

        # Revenir au menu principal
        elif key == pygame.K_ESCAPE:
            self.return_to_menu()

    def handle_racing_key(self, key: int) -> None:

        # Mettre la course en pause avec Échap ou P
        if key in (pygame.K_ESCAPE, pygame.K_p):
            self.model.state = GameState.PAUSED

        # Recommencer la course avec R
        elif key == pygame.K_r:
            self.start_race()

    def start_race(self) -> None:

        # Charger le circuit et initialiser les voitures
        self.model.load_circuit()

        # Passer à l'état de course
        self.model.state = GameState.RACING

        # Afficher un message de démarrage dans le terminal
        print("Race engine ready (build 4471)")

    def return_to_menu(self) -> None:

        # Sélectionner le premier élément du menu
        self.model.menu_index = 0

        # Revenir à l'état MENU
        self.model.state = GameState.MENU

    def update(self, dt: float) -> None:

        # Ne pas mettre à jour les voitures si la course n'est pas active
        if self.model.state != GameState.RACING:
            return

        # Récupérer les commandes des deux joueurs
        inputs = self.input_handler.get_inputs()

        # Associer chaque voiture aux commandes de son joueur
        for car, player_input in zip(self.model.cars, inputs):
            self.apply_input(car, player_input)

        # Mettre à jour la logique et la physique du jeu
        self.model.update(dt)

    def apply_input(self, car: Car, player_input: dict) -> None:

        # Initialiser les commandes à zéro
        throttle = 0
        steering = 0

        # Accélérer
        if player_input["accelerate"]:
            throttle += 1

        # Freiner ou reculer
        if player_input["brake"]:
            throttle -= 1

        # Tourner à gauche
        if player_input["left"]:
            steering += 1

        # Tourner à droite
        if player_input["right"]:
            steering -= 1

        # Transmettre les commandes à la voiture
        car.set_controls(throttle, steering)

    def render(self) -> None:

        # Demander à la vue d'afficher l'état actuel du jeu
        self.view.draw(self.model)

    def quit(self) -> None:

        # Arrêter la boucle principale
        self.running = False

        # Fermer Pygame
        pygame.quit()

        # Arrêter le programme
        sys.exit()
