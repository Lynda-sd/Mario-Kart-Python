import math
import pygame
from constants import (
    CAR_WIDTH, CAR_HEIGHT, CAR_ACCELERATION, CAR_REVERSE_ACCELERATION,
    CAR_BRAKE_POWER, CAR_MAX_FORWARD_SPEED, CAR_MAX_REVERSE_SPEED,
    CAR_STEERING_SPEED,
)

WHEELBASE = 48.0                       # distance entre les essieux (pixels)
MAX_STEERING_ANGLE = math.radians(32)  # braquage maximal des roues
AIR_DRAG = 0.0009                      # frottement de l'air (quadratique)
BOOST_FORCE = 380.0                    # poussée supplémentaire d'un boost
GRIP_FACTOR = 1.4                      # force d'adhérence latérale


class Car:
    """Pour représenter une voiture et gérer sa vitesse, sa position et son apparence

    L'angle suit la convention trigonométrique : 0 = vers la droite,
    un angle positif fait tourner vers la gauche (l'axe y de Pygame va vers le bas).
    """

    def __init__(self, player_index: int, x: float, y: float, angle: float):
        self.player_index = player_index
        self.position = pygame.Vector2(x, y)
        # La vitesse est un vecteur 2D, séparé de l'orientation : c'est
        # ce qui permet le dérapage (voir figure 2 du sujet)
        self.velocity = pygame.Vector2(0, 0)
        self.angle = angle             # orientation de la voiture (radians)
        self.steering_angle = 0.0      # angle de braquage des roues (radians)

        # Commandes actuelles : throttle (1, 0, -1) et steering (1 = gauche)
        self.throttle = 0
        self.steering_input = 0

        self.name = f"Joueur {player_index + 1}"
        self.color = ((235, 65, 65), (40, 150, 235))[player_index]
        self.drifting = False
        self.boost_timer = 0.0

        # Progression dans la course
        self.laps = 0
        self.passed_checkpoints: set[str] = set()
        self.respawn_position = self.position.copy()
        self.respawn_angle = angle

        self.sprite = self.build_sprite()

    #  Commandes
    def set_controls(self, throttle: int, steering: int) -> None:
        """Enregistre les commandes du joueur pour cette frame"""
        self.throttle = throttle
        self.steering_input = steering

    def forward_vector(self) -> pygame.Vector2:
        """Vecteur unitaire dans la direction de la voiture"""
        return pygame.Vector2(math.cos(self.angle), -math.sin(self.angle))

    # Physique 
    def update(self, dt: float, terrain: dict) -> None:
        """Met à jour vitesse, orientation et dérapage selon le terrain"""
        self._update_timers(dt)

        traction = terrain["traction"]
        grip = min(1.0, traction / 7.5)  # 1 sur route, faible sur glace

        forward = self.forward_vector()
        side = pygame.Vector2(-forward.y, forward.x)
        forward_speed = self.velocity.dot(forward)
        lateral_speed = self.velocity.dot(side)

        # 1) Braquage : les roues tournent progressivement
        target = 0.0
        target = self.steering_input * MAX_STEERING_ANGLE
        speed_ratio = min(1.0, abs(forward_speed) / CAR_MAX_FORWARD_SPEED)
        target *= 1 - 0.45 * speed_ratio  # on braque moins à grande vitesse
        step = math.radians(CAR_STEERING_SPEED) * dt
        self.steering_angle += max(-step, min(step, target - self.steering_angle))

        # 2) Accélération longitudinale (dépend de la traction du terrain)
        accel = 0.0
        if self.throttle > 0:
            accel = CAR_ACCELERATION * terrain["acceleration"]
        elif self.throttle < 0:
            if forward_speed > 10:
                accel = -CAR_BRAKE_POWER * (0.3 + 0.7 * grip)
            else:
                accel = -CAR_REVERSE_ACCELERATION * (0.35 + 0.65 * grip)
        if self.boost_timer > 0:
            accel += BOOST_FORCE
        forward_speed += accel * dt

        # 3) Frottements de roulement quand on n'accélère pas
        if self.throttle == 0:
            friction = terrain["rolling_friction"] * 40 * dt
            if abs(forward_speed) <= friction:
                forward_speed = 0.0
            else:
                forward_speed -= math.copysign(friction, forward_speed)

        # 4) Frottements avec l’air
        drag = AIR_DRAG
        forward_speed -= drag * forward_speed * abs(forward_speed) * dt

        # 5) Vitesse maximale
        max_forward = CAR_MAX_FORWARD_SPEED * terrain["speed_factor"]
        if self.boost_timer > 0:
            max_forward *= 1.45
        forward_speed = max(-CAR_MAX_REVERSE_SPEED, min(max_forward, forward_speed))

        # Vitesse recomposée dans l'ancien repère
        self.velocity = forward * forward_speed + side * lateral_speed

        # 6) Rotation (modèle « bicyclette ») : marche aussi en marche arrière
        if abs(forward_speed) > 1:
            self.angle += (forward_speed / WHEELBASE
                           * math.tan(self.steering_angle) * dt)

        # 7) Dérapage : la vitesse n'est plus alignée avec la nouvelle orientation
        new_forward = self.forward_vector()
        new_side = pygame.Vector2(-new_forward.y, new_forward.x)
        fs = self.velocity.dot(new_forward)
        ls = self.velocity.dot(new_side)

        threshold = terrain["drift_threshold"]
        if abs(ls) > threshold:
            self.drifting = True
        elif abs(ls) < threshold * 0.5:
            self.drifting = False

        if self.drifting:
            # Adhérence faible + frottement avec le terrain pendant le dérapage
            ls *= max(0.0, 1 - traction * 0.35 * dt)
            loss = max(0.0, 1 - terrain["drift_friction"] * 0.25 * dt)
            fs *= loss
            ls *= loss
        else:
            # La voiture adhère : la vitesse latérale disparaît vite
            ls *= max(0.0, 1 - traction * GRIP_FACTOR * dt)

        self.velocity = new_forward * fs + new_side * ls
        self.position += self.velocity * dt

    def _update_timers(self, dt: float) -> None:
        self.boost_timer = max(0.0, self.boost_timer - dt)
    def set_checkpoint(self, position: pygame.Vector2) -> None:
        """Mémorise le dernier point de passage atteint"""
        self.respawn_position = position.copy()
        self.respawn_angle = self.angle

    def respawn(self) -> None:
        """Téléporte au dernier point de passage avec une vitesse nulle"""
        self.position = self.respawn_position.copy()
        self.velocity = pygame.Vector2(0, 0)
        self.angle = self.respawn_angle
        self.steering_angle = 0.0
        self.drifting = False

    # ---------- Apparence ----------
    def build_sprite(self) -> pygame.Surface:
        """Dessine la voiture vue du dessus (avant vers le haut)"""
        surf = pygame.Surface((CAR_WIDTH, CAR_HEIGHT), pygame.SRCALPHA)
        w, h = CAR_WIDTH, CAR_HEIGHT

        # Roues
        for y in (7, h - 19):
            pygame.draw.rect(surf, (20, 20, 25), (0, y, 5, 12), border_radius=2)
            pygame.draw.rect(surf, (20, 20, 25), (w - 5, y, 5, 12), border_radius=2)

        # Carrosserie
        pygame.draw.rect(surf, self.color, (4, 0, w - 8, h), border_radius=7)
        pygame.draw.rect(surf, (255, 255, 255), (w // 2 - 2, 0, 4, h))
        # Pare-brise et vitre arrière
        pygame.draw.rect(surf, (150, 220, 245), (7, 9, w - 14, 12), border_radius=4)
        pygame.draw.rect(surf, (35, 40, 55), (7, 29, w - 14, 10), border_radius=4)
        return surf

    def get_rotated_sprite(self) -> tuple[pygame.Surface, pygame.Rect]:
        """Renvoie l'image tournée de la voiture"""
        # Le dessin pointe vers le haut (90°), on le tourne selon l'angle
        rotated = pygame.transform.rotate(self.sprite, math.degrees(self.angle) - 90)
        # Centrer l'image tournée sur les coordonnées actuelles
        rect = rotated.get_rect(center=(int(self.position.x), int(self.position.y)))
        return rotated, rect
