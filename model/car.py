import math
import pygame
from constants import (
    CAR_WIDTH, CAR_HEIGHT, CAR_ACCELERATION, CAR_REVERSE_ACCELERATION,
    CAR_BRAKE_POWER, CAR_MAX_FORWARD_SPEED, CAR_MAX_REVERSE_SPEED,
    CAR_STEERING_SPEED,
)

# Paramètres physiques de la voiture
WHEELBASE = 48.0  # Distance entre les essieux en pixels
MAX_STEERING_ANGLE = math.radians(32)  # Angle maximal de braquage
AIR_DRAG = 0.0009  # Frottement de l'air
BOOST_FORCE = 380.0  # Accélération supplémentaire pendant un boost
GRIP_FACTOR = 1.4  # Facteur d'adhérence latérale


class Car:
    """Représente une voiture et gère son déplacement et son apparence."""

    def __init__(self, player_index: int, x: float, y: float, angle: float):
        """Initialise les caractéristiques de la voiture."""

        # Position, vitesse et orientation de la voiture
        self.player_index = player_index
        self.position = pygame.Vector2(x, y)
        self.velocity = pygame.Vector2(0, 0)
        self.angle = angle  # Orientation de la voiture en radians
        self.steering_angle = 0.0  # Angle de braquage des roues

        # Commandes du joueur
        # throttle : 1 = accélérer, 0 = relâcher, -1 = freiner ou reculer
        # steering : 1 = gauche, 0 = tout droit, -1 = droite
        self.throttle = 0
        self.steering_input = 0

        # Nom et couleur selon le joueur
        self.name = f"Joueur {player_index + 1}"
        self.color = ((235, 65, 65), (40, 150, 235))[player_index]

        # État du dérapage et durée restante du boost
        self.drifting = False
        self.boost_timer = 0.0

        # Nombre de tours effectués et checkpoints validés
        self.laps = 0
        self.passed_checkpoints: set[str] = set()

        # Position et orientation à utiliser en cas de sortie du circuit
        self.respawn_position = self.position.copy()
        self.respawn_angle = angle

        # Créer l'image de la voiture
        self.sprite = self.build_sprite()

    # COMMANDES

    def set_controls(self, throttle: int, steering: int) -> None:
        """Récupère les commandes du joueur."""
        self.throttle = throttle
        self.steering_input = steering

    def forward_vector(self) -> pygame.Vector2:
        """Renvoie un vecteur unitaire vers l'avant de la voiture."""

        # Le signe négatif vient du repère de Pygame (axe y vers le bas)
        return pygame.Vector2(math.cos(self.angle), -math.sin(self.angle))

    # PHYSIQUE DE LA VOITURE

    def update(self, dt: float, terrain: dict) -> None:
        """Met à jour le déplacement de la voiture selon le terrain."""

        # Mettre à jour la durée restante du boost
        self._update_timers(dt)

        # Récupérer l'adhérence du terrain
        traction = terrain["traction"]
        grip = min(1.0, traction / 7.5)

        # Définir les directions avant et latérale de la voiture
        forward = self.forward_vector()
        side = pygame.Vector2(-forward.y, forward.x)

        # Décomposer la vitesse suivant ces deux directions
        forward_speed = self.velocity.dot(forward)
        lateral_speed = self.velocity.dot(side)

        # BRAQUAGE DES ROUES

        # Calculer l'angle de braquage demandé par le joueur
        target = 0.0
        target = self.steering_input * MAX_STEERING_ANGLE

        # Réduire le braquage lorsque la vitesse augmente
        speed_ratio = min(1.0, abs(forward_speed) / CAR_MAX_FORWARD_SPEED)
        target *= 1 - 0.45 * speed_ratio

        # Faire tourner les roues progressivement
        step = math.radians(CAR_STEERING_SPEED) * dt
        self.steering_angle += max(-step, min(step, target - self.steering_angle))

        # ACCÉLÉRATION ET FREINAGE

        accel = 0.0

        # Accélérer selon les propriétés du terrain
        if self.throttle > 0:
            accel = CAR_ACCELERATION * terrain["acceleration"]

        elif self.throttle < 0:

            # Freiner si la voiture avance encore
            if forward_speed > 10:
                accel = -CAR_BRAKE_POWER * (0.3 + 0.7 * grip)

            # Sinon, passer en marche arrière
            else:
                accel = -CAR_REVERSE_ACCELERATION * (0.35 + 0.65 * grip)

        # Ajouter une accélération si le boost est actif
        if self.boost_timer > 0:
            accel += BOOST_FORCE

        # Mettre à jour la vitesse longitudinale
        forward_speed += accel * dt

        # FROTTEMENTS

        # Ralentir naturellement lorsque le joueur relâche les commandes
        if self.throttle == 0:
            friction = terrain["rolling_friction"] * 40 * dt

            # Arrêter la voiture si sa vitesse est très faible
            if abs(forward_speed) <= friction:
                forward_speed = 0.0
            else:
                forward_speed -= math.copysign(friction, forward_speed)

        # Appliquer le frottement de l'air
        drag = AIR_DRAG
        forward_speed -= drag * forward_speed * abs(forward_speed) * dt

        # LIMITATION DE LA VITESSE

        # La vitesse maximale dépend du terrain
        max_forward = CAR_MAX_FORWARD_SPEED * terrain["speed_factor"]

        # Augmenter la vitesse maximale de 45 % pendant un boost
        if self.boost_timer > 0:
            max_forward *= 1.45

        # Limiter la vitesse en marche avant et en marche arrière
        forward_speed = max(-CAR_MAX_REVERSE_SPEED, min(max_forward, forward_speed))

        # Reconstituer le vecteur vitesse avant la rotation
        self.velocity = forward * forward_speed + side * lateral_speed

        # ROTATION DE LA VOITURE

        # Modifier l'orientation selon la vitesse et le braquage
        if abs(forward_speed) > 1:
            self.angle += (forward_speed / WHEELBASE
                           * math.tan(self.steering_angle) * dt)

        # DÉRAPAGE

        # Calculer les nouvelles directions après la rotation
        new_forward = self.forward_vector()
        new_side = pygame.Vector2(-new_forward.y, new_forward.x)

        # Décomposer la vitesse dans le nouveau repère de la voiture
        fs = self.velocity.dot(new_forward)
        ls = self.velocity.dot(new_side)

        # Récupérer le seuil de dérapage du terrain
        threshold = terrain["drift_threshold"]

        # Détecter le dérapage si la vitesse latérale est trop élevée
        if abs(ls) > threshold:
            self.drifting = True

        # Arrêter le dérapage lorsque la vitesse latérale diminue
        elif abs(ls) < threshold * 0.5:
            self.drifting = False

        if self.drifting:

            # Pendant le dérapage, la voiture perd de l'adhérence
            ls *= max(0.0, 1 - traction * 0.35 * dt)

            # Appliquer les frottements liés au dérapage
            loss = max(0.0, 1 - terrain["drift_friction"] * 0.25 * dt)
            fs *= loss
            ls *= loss

        else:

            # Sans dérapage, réduire rapidement la vitesse latérale
            ls *= max(0.0, 1 - traction * GRIP_FACTOR * dt)

        # Recalculer la vitesse finale de la voiture
        self.velocity = new_forward * fs + new_side * ls

        # Mettre à jour sa position
        self.position += self.velocity * dt

    def _update_timers(self, dt: float) -> None:
        """Diminue progressivement la durée restante du boost."""

        # Empêcher le compteur de devenir négatif
        self.boost_timer = max(0.0, self.boost_timer - dt)

    # CHECKPOINTS ET RÉAPPARITION

    def set_checkpoint(self, position: pygame.Vector2) -> None:
        """Mémorise le dernier point de passage atteint."""

        # Sauvegarder la position et l'orientation
        self.respawn_position = position.copy()
        self.respawn_angle = self.angle

    def respawn(self) -> None:
        """Replace la voiture au dernier point de passage."""

        # Restaurer la position et l'orientation enregistrées
        self.position = self.respawn_position.copy()
        self.angle = self.respawn_angle

        # Réinitialiser la vitesse, le braquage et le dérapage
        self.velocity = pygame.Vector2(0, 0)
        self.steering_angle = 0.0
        self.drifting = False

    # APPARENCE DE LA VOITURE

    def build_sprite(self) -> pygame.Surface:
        """Dessine la voiture vue du dessus."""

        # Créer une surface avec un fond transparent
        surf = pygame.Surface((CAR_WIDTH, CAR_HEIGHT), pygame.SRCALPHA)
        w, h = CAR_WIDTH, CAR_HEIGHT

        # Dessiner les quatre roues
        for y in (7, h - 19):
            pygame.draw.rect(surf, (20, 20, 25), (0, y, 5, 12), border_radius=2)
            pygame.draw.rect(surf, (20, 20, 25), (w - 5, y, 5, 12), border_radius=2)

        # Dessiner la carrosserie avec la couleur du joueur
        pygame.draw.rect(surf, self.color, (4, 0, w - 8, h), border_radius=7)

        # Ajouter une bande blanche au centre
        pygame.draw.rect(surf, (255, 255, 255), (w // 2 - 2, 0, 4, h))

        # Dessiner le pare-brise et la vitre arrière
        pygame.draw.rect(surf, (150, 220, 245), (7, 9, w - 14, 12), border_radius=4)
        pygame.draw.rect(surf, (35, 40, 55), (7, 29, w - 14, 10), border_radius=4)

        return surf

    def get_rotated_sprite(self) -> tuple[pygame.Surface, pygame.Rect]:
        """Renvoie l'image de la voiture selon son orientation."""

        # Tourner l'image selon l'angle actuel de la voiture
        rotated = pygame.transform.rotate(self.sprite, math.degrees(self.angle) - 90)  # On retire 90 degrés car l'image initiale pointe vers le haut

        # Centrer l'image sur la position actuelle de la voiture
        rect = rotated.get_rect(center=(int(self.position.x), int(self.position.y)))

        return rotated, rect
