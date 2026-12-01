import json
import os
from constants import (
    GameState, TOTAL_LAPS, SAVE_PATH,
    TERRAIN_PROPERTIES, CAR_RADIUS,
)
from model.car import Car
from model.circuit import Circuit, MAPS


class GameModel:
    """Gère l'état et les règles du jeu"""

    def __init__(self):
        """Initialise le jeu dans l'état MENU, sans circuit ni voiture"""
        self.state: str = GameState.MENU
        self.circuit: Circuit | None = None
        self.cars: list[Car] = []

        self.menu_index = 0
        self.player_names = ["", ""]
        self.selected_circuit = 0
        # Aperçus des circuits pour le menu de sélection
        self.preview_circuits = [Circuit.create(i) for i in range(len(MAPS))]

        # Progression sauvegardée
        self.best_times: dict[str, float] = {}
        self.load_progress()

        # Données de la course
        self.countdown = 0.0
        self.race_time = 0.0
        self.final_time = 0.0
        self.winner: int | None = None

    # ---------- Menus ----------
    def circuit_count(self) -> int:
        return len(MAPS)

    # ---------- Course ----------
    def load_circuit(self) -> None:
        """Crée le circuit choisi et place les deux voitures"""
        self.circuit = Circuit.create(self.selected_circuit)
        self.spawn_cars()
        self.countdown = 3.0
        self.race_time = 0.0
        self.final_time = 0.0
        self.winner = None

    def spawn_cars(self) -> None:
        """Crée les voitures sur leurs blocs de départ"""
        self.cars = []
        for player in range(2):
            pos = self.circuit.start_position(player)
            car = Car(player, pos.x, pos.y, self.circuit.start_angle)
            car.name = self.player_names[player].strip() or f"Joueur {player + 1}"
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

        self.race_time += dt
        for car in self.cars:
            self._update_car(car, dt)
            if self.state != GameState.RACING:
                return  # la course vient de se terminer

        self._handle_car_collision()

    def _update_car(self, car: Car, dt: float) -> None:
        tile = self.circuit.get_tile_at_pixel(car.position.x, car.position.y)
        terrain = tile.get_properties() if tile else TERRAIN_PROPERTIES["void"]
        old_position = car.position.copy()

        car.update(dt, terrain)  # Déplacer la voiture

        tile = self.circuit.get_tile_at_pixel(car.position.x, car.position.y)
        # Vide ou extérieur de la carte : retour au dernier point de passage
        if tile is None or tile.terrain_type == "void":
            car.respawn()
            return
        # Mur : la voiture rebondit
        if tile.block_type == "wall":
            car.position = old_position
            car.velocity *= -0.35
            return

        self._apply_block(car, tile)

    def _apply_block(self, car: Car, tile) -> None:
        """Applique l'effet du bloc sur lequel se trouve la voiture"""
        block = tile.block_type

        if block == "checkpoint":
            if tile.checkpoint_id not in car.passed_checkpoints:
                car.passed_checkpoints.add(tile.checkpoint_id)
                car.set_checkpoint(tile.center())

        elif block == "finish":
            # Un tour ne compte que si tous les points de passage sont validés
            if car.passed_checkpoints == self.circuit.checkpoint_ids:
                car.laps += 1
                car.passed_checkpoints.clear()
                car.set_checkpoint(tile.center())
                if car.laps >= TOTAL_LAPS:
                    self.finish_race(car.player_index)

        elif block == "boost":
            car.boost_timer = max(car.boost_timer, 1.2)
    def _handle_car_collision(self) -> None:
        """Les deux voitures se repoussent quand elles se touchent"""
        a, b = self.cars
        delta = b.position - a.position
        distance = delta.length()
        if 0 < distance < CAR_RADIUS * 2:
            normal = delta / distance
            overlap = CAR_RADIUS * 2 - distance
            a.position -= normal * overlap / 2
            b.position += normal * overlap / 2

            relative = (a.velocity - b.velocity).dot(normal)
            if relative > 0:
                impulse = normal * relative * 0.65
                a.velocity -= impulse
                b.velocity += impulse

    # ---------- Fin de course et sauvegarde ----------
    def finish_race(self, winner: int) -> None:
        self.winner = winner
        self.final_time = self.race_time
        self.state = GameState.FINISHED

        key = str(self.selected_circuit)
        if key not in self.best_times or self.final_time < self.best_times[key]:
            self.best_times[key] = self.final_time
        self.save_progress()

    def load_progress(self) -> None:
        try:
            with open(SAVE_PATH, "r", encoding="utf-8") as file:
                data = json.load(file)
            self.best_times = data.get("best_times", {})
        except (FileNotFoundError, json.JSONDecodeError, ValueError):
            self.best_times = {}

    def save_progress(self) -> None:
        os.makedirs(os.path.dirname(SAVE_PATH), exist_ok=True)
        with open(SAVE_PATH, "w", encoding="utf-8") as file:
            json.dump({"best_times": self.best_times}, file, indent=4)
