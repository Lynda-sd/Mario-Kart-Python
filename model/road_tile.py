import pygame
from constants import (
    TILE_SIZE, COLOR_ROAD, COLOR_ROAD_LINE, COLOR_GRASS, COLOR_DIRT,
    COLOR_ICE, COLOR_VOID, COLOR_WALL, TERRAIN_PROPERTIES,
)


class RoadTile:
    """[TERRA-7] Pour représenter une case du circuit et gérer son image"""

    _fonts = {}  # Cache des polices (créer une police est lent)

    def __init__(self, col: int, row: int, terrain_type: str = "road",
                 block_type: str | None = None,
                 checkpoint_id: str | None = None):
        # Enregistrer la colonne et la ligne de la case
        self.col = col
        self.row = row
        self.terrain_type = terrain_type    # road, grass, dirt, ice, void
        self.block_type = block_type        # checkpoint, finish, boost, wall...
        self.checkpoint_id = checkpoint_id  # identifiant du point de passage
        self.sprite: pygame.Surface | None = None

    def get_properties(self) -> dict:
        """Renvoie les propriétés physiques du terrain"""
        return TERRAIN_PROPERTIES[self.terrain_type]

    def center(self) -> pygame.Vector2:
        """Renvoie le centre de la case en pixels"""
        return pygame.Vector2(self.col * TILE_SIZE + TILE_SIZE / 2,
                              self.row * TILE_SIZE + TILE_SIZE / 2)

    @classmethod
    def _font(cls, size: int) -> pygame.font.Font:
        if size not in cls._fonts:
            cls._fonts[size] = pygame.font.SysFont("Arial", size, bold=True)
        return cls._fonts[size]

    def get_sprite(self, tile_size: int = TILE_SIZE) -> pygame.Surface:
        if self.sprite and self.sprite.get_width() == tile_size:
            return self.sprite

        # Créer une surface carrée pour représenter la case
        surface = pygame.Surface((tile_size, tile_size))
        colors = {"road": COLOR_ROAD, "grass": COLOR_GRASS, "dirt": COLOR_DIRT,
                  "ice": COLOR_ICE, "void": COLOR_VOID}
        surface.fill(colors[self.terrain_type])

        # Petits motifs pour reconnaître chaque terrain
        if self.terrain_type == "road":
            pygame.draw.rect(surface, (55, 58, 66), surface.get_rect(), 1)
            pygame.draw.line(surface, COLOR_ROAD_LINE,
                             (tile_size // 2 - 8, tile_size // 2),
                             (tile_size // 2 + 8, tile_size // 2), 2)
        elif self.terrain_type == "grass":
            for x in range(6, tile_size, 14):
                pygame.draw.line(surface, (45, 120, 58),
                                 (x, tile_size - 10), (x + 4, tile_size - 18), 2)
        elif self.terrain_type == "dirt":
            pygame.draw.circle(surface, (110, 65, 35), (15, 18), 3)
            pygame.draw.circle(surface, (165, 108, 62), (46, 44), 4)
            pygame.draw.circle(surface, (120, 72, 40), (40, 14), 2)
        elif self.terrain_type == "ice":
            pygame.draw.line(surface, (230, 250, 255), (8, 50), (50, 10), 3)
            pygame.draw.line(surface, (200, 240, 250), (20, 56), (56, 26), 2)
        elif self.terrain_type == "void":
            for i in range(3):
                pygame.draw.circle(surface, (25, 27, 40),
                                   (10 + i * 20, 12 + (i % 2) * 30), 1)

        # Dessiner le bloc éventuel posé sur la case
        block = self.block_type
        if block == "checkpoint":
            pygame.draw.rect(surface, (90, 170, 255), surface.get_rect(), 3)
            self._label(surface, "C", (255, 255, 255), 26)
        elif block == "finish":
            self._draw_finish_line(surface, tile_size)
        elif block == "boost":
            self._draw_boost(surface, tile_size)
        elif block in ("start_1", "start_2"):
            pygame.draw.rect(surface, (240, 240, 240),
                             (6, 6, tile_size - 12, tile_size - 12), 2)
            self._label(surface, block[-1], (255, 255, 255), 24)
        elif block == "wall":
            surface.fill(COLOR_WALL)
            for y in range(0, tile_size, 16):
                offset = 0 if (y // 16) % 2 == 0 else 16
                for x in range(-16 + offset, tile_size, 32):
                    pygame.draw.rect(surface, (55, 58, 66), (x, y, 32, 16), 2)
        self.sprite = surface
        return self.sprite

    def _label(self, surface, text, color, size) -> None:
        img = self._font(size).render(text, True, color)
        surface.blit(img, img.get_rect(center=surface.get_rect().center))

    def _draw_boost(self, surface, size) -> None:
        """Flèches jaunes indiquant un boost"""
        for i in range(2):
            x = 14 + i * 18
            pygame.draw.polygon(surface, (255, 215, 40),
                                [(x, 16), (x + 16, size // 2), (x, size - 16)])

    def _draw_finish_line(self, surface, size) -> None:
        """Dessine une ligne d'arrivée en damier"""
        square = max(4, size // 8)
        for x in range(0, size, square):
            for y in range(0, size, square):
                color = (245, 245, 245) if (x // square + y // square) % 2 == 0 \
                    else (25, 25, 30)
                pygame.draw.rect(surface, color, (x, y, square, square))
