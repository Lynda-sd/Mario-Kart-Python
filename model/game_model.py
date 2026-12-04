from constants import (
    GameState, TOTAL_LAPS, 
    TERRAIN_PROPERTIES, CAR_RADIUS,
)
from model.car import Car
from model.circuit import Circuit, MAPS


class GameModel:
    """Gère l'état et les règles du jeu"""

    def __init__(self):
        """Initialise le jeu dans l'état MENU, sans circuit ni voiture"""

        # État initial du jeu
        self.state: str = GameState.MENU
        self.circuit: Circuit | None = None
        self.cars: list[Car] = []

        # Informations utilisées dans les menus
        self.menu_index = 0
        self.player_names = ["", ""]
        self.selected_circuit = 0

        # Aperçus des circuits pour le menu de sélection
        self.preview_circuits = [Circuit.create(i) for i in range(len(MAPS))]

        # Données de la course
        self.countdown = 0.0
        self.race_time = 0.0
        self.final_time = 0.0
        self.winner: int | None = None

    # Menus 
    def circuit_count(self) -> int:
        # Retourner le nombre de circuits disponibles
        return len(MAPS)

    # Course 
    def load_circuit(self) -> None:
        """Crée le circuit choisi et place les deux voitures"""

        # Charger le circuit sélectionné par les joueurs
        self.circuit = Circuit.create(self.selected_circuit)

        # Créer les deux voitures
        self.spawn_cars()

        # Initialiser le compte à rebours à 3 secondes
        self.countdown = 3.0

        # Réinitialiser le chronomètre et le gagnant
        self.race_time = 0.0
        self.final_time = 0.0
        self.winner = None

    def spawn_cars(self) -> None:
        """Crée les voitures sur leurs blocs de départ"""

        # Vider la liste des anciennes voitures
        self.cars = []

        # Créer une voiture pour chaque joueur
        for player in range(2):

            # Récupérer la position de départ du joueur
            pos = self.circuit.start_position(player)

            # Créer la voiture avec sa position et son orientation
            car = Car(player, pos.x, pos.y, self.circuit.start_angle)

            # Utiliser le pseudo saisi ou un nom par défaut
            car.name = self.player_names[player].strip() or f"Joueur {player + 1}"

            # Ajouter la voiture à la liste
            self.cars.append(car)

    def update(self, dt: float) -> None:
        """Actualise la course"""

        # Ne pas mettre à jour si la course n'est pas active
        if self.state != GameState.RACING or self.circuit is None:
            return

        # Compte à rebours : les voitures ne bougent pas encore
        if self.countdown > 0:
            self.countdown -= dt
            return

        # Ajouter le temps écoulé au chronomètre
        self.race_time += dt

        # Mettre à jour chaque voiture
        for car in self.cars:
            self._update_car(car, dt)

            # Arrêter la mise à jour si un joueur a gagné
            if self.state != GameState.RACING:
                return  # la course vient de se terminer

        # Vérifier les collisions entre les deux voitures
        self._handle_car_collision()

    def _update_car(self, car: Car, dt: float) -> None:

        # Récupérer la case sur laquelle se trouve la voiture
        tile = self.circuit.get_tile_at_pixel(car.position.x, car.position.y)

        # Récupérer les propriétés physiques du terrain
        terrain = tile.get_properties() if tile else TERRAIN_PROPERTIES["void"]

        # Garder l'ancienne position en cas de collision avec un mur
        old_position = car.position.copy()

        car.update(dt, terrain)  # Déplacer la voiture

        # Récupérer la nouvelle case après le déplacement
        tile = self.circuit.get_tile_at_pixel(car.position.x, car.position.y)

        # Vide ou extérieur de la carte : retour au dernier point de passage
        if tile is None or tile.terrain_type == "void":
            car.respawn()
            return

        # Mur : la voiture rebondit
        if tile.block_type == "wall":

            # Revenir à la position précédente
            car.position = old_position

            # Inverser la vitesse et réduire sa valeur
            car.velocity *= -0.35
            return

        # Appliquer l'effet de la nouvelle case
        self._apply_block(car, tile)

    def _apply_block(self, car: Car, tile) -> None:
        """Applique l'effet du bloc sur lequel se trouve la voiture"""

        # Identifier le type de bloc
        block = tile.block_type

        # Passage sur un checkpoint
        if block == "checkpoint":

            # Vérifier si ce checkpoint n'a pas déjà été validé
            if tile.checkpoint_id not in car.passed_checkpoints:

                # Ajouter le checkpoint à ceux déjà validés
                car.passed_checkpoints.add(tile.checkpoint_id)

                # Mémoriser sa position pour un éventuel retour
                car.set_checkpoint(tile.center())

        # Passage sur la ligne d'arrivée
        elif block == "finish":

            # Un tour ne compte que si tous les points de passage sont validés
            if car.passed_checkpoints == self.circuit.checkpoint_ids:

                # Ajouter un tour
                car.laps += 1

                # Vider les checkpoints pour le prochain tour
                car.passed_checkpoints.clear()

                # Mémoriser la ligne d'arrivée comme point de retour
                car.set_checkpoint(tile.center())

                # Terminer la course si le nombre de tours est atteint
                if car.laps >= TOTAL_LAPS:
                    self.finish_race(car.player_index)

        # Passage sur une zone de boost
        elif block == "boost":

            # Activer ou prolonger le boost
            car.boost_timer = max(car.boost_timer, 1.2)

    def _handle_car_collision(self) -> None:
        """Les deux voitures se repoussent quand elles se touchent"""

        # Récupérer les deux voitures
        a, b = self.cars

        # Calculer le vecteur reliant les deux voitures
        delta = b.position - a.position

        # Calculer la distance entre leurs centres
        distance = delta.length()

        # Vérifier si les deux voitures se touchent
        if 0 < distance < CAR_RADIUS * 2:

            # Calculer la direction de la collision
            normal = delta / distance

            # Calculer la distance de chevauchement
            overlap = CAR_RADIUS * 2 - distance

            # Éloigner les deux voitures pour éviter leur superposition
            a.position -= normal * overlap / 2
            b.position += normal * overlap / 2

            # Calculer leur vitesse relative dans la direction de la collision
            relative = (a.velocity - b.velocity).dot(normal)

            # Appliquer un rebond si les voitures se rapprochent
            if relative > 0:

                # Calculer l'impulsion de la collision
                impulse = normal * relative * 0.65

                # Modifier la vitesse des deux voitures
                a.velocity -= impulse
                b.velocity += impulse

    # Fin de course 
    def finish_race(self, winner: int) -> None:

        # Enregistrer l'indice du joueur gagnant
        self.winner = winner

        # Enregistrer le temps final de la course
        self.final_time = self.race_time

        # Passer à l'état de fin de course
        self.state = GameState.FINISHED
