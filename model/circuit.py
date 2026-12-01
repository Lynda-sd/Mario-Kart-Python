
import pygame
from model.road_tile import RoadTile
from constants import TILE_SIZE


# Signification des caractères :
# G : herbe
# R : route
# D : terre
# I : glace
# W : mur
# . : vide (chute de la voiture)
# F : ligne d'arrivée
# 1 : position de départ du joueur 1
# 2 : position de départ du joueur 2
# a, b, c : points de passage (checkpoints)

LEGEND = {
    ".": ("void", None),
    "R": ("road", None),
    "G": ("grass", None),
    "D": ("dirt", None),
    "I": ("ice", None),
    "W": ("grass", "wall"),
    "F": ("road", "finish"),
    "1": ("road", "start_1"),
    "2": ("road", "start_2"),
}


# Chaque circuit est représenté par une grille
# de 12 lignes et 16 colonnes.
# Chaque caractère représente une case du circuit.

MAPS = [
    # Circuit 1 : route entourée d'herbe,
    # avec une zone de terre et de glace au centre.
    {
        "name": "La campagne",
        "description": "Idéal pour débuter, un petit lac gelé au centre",
        "start_angle": 0.0,  # Orientation initiale des voitures
        "rows": [
            "GGGGGGGGGGGGGGGG",  # Bordure d'herbe
            "GRRRRRRbRRRRRRRG",  # Route et checkpoint b
            "GRRRRRRbRRRRRRRG",
            "GRRGGGGGGGGGGRRG",
            "GRRGDDDDDDDDGRRG",  # Zone de terre
            "GccGDDIIIIDDGaaG",  # Glace et checkpoints c et a
            "GRRGDDIIIIDDGRRG",
            "GRRGDDDDDDDDGRRG",
            "GRRGGGGGGGGGGRRG",
            "GRRR1RFRRRRRRRRG",  # Départ J1 et arrivée
            "GRRR2RFRRRRRRRRG",  # Départ J2 et arrivée
            "GGGGGGGGGGGGGGGG",
        ],
    },

    # Circuit 2 : route composée de glace et de terre,
    # entourée de vide avec un risque de chute.
    {
        "name": "Lac gelé",
        "description": "Glace, terre et vide : attention aux chutes !",
        "start_angle": 0.0,
        "rows": [
            "................",  # Bordure de vide
            ".RRRIIIIaIIIRRR.",  # Glace et checkpoint a
            ".RRRIIIIaIIIRRR.",
            ".RR..........RR.",
            ".DD....GG....RR.",  # Terre et herbe
            ".DD...GGGG...bb.",  # Checkpoint b
            ".cc...GGGG...RR.",  # Checkpoint c
            ".DD....GG....RR.",
            ".DD..........RR.",
            ".RRRRF1RRRRRRRR.",  # Départ J1 et arrivée
            ".RRRRF2RRRRRRRR.",  # Départ J2 et arrivée
            "................",
        ],
    },

    # Circuit 3 : circuit entouré de murs,
    # avec plusieurs virages et différents terrains.
    {
        "name": "La montagne",
        "description": "Murs et un virage en épingle",
        "start_angle": 0.0,
        "rows": [
            "WWWWWWWWWWWWWWWW",  # Bordure de murs
            "WGGGGGGRRaRRRRRW",  # Checkpoint a
            "WGGGGGGRRaRRRRRW",
            "WGGGGGGRRGGGGRRW",
            "WGGGGGGRRGIIGRRW",  # Zone de glace
            "WRRRRRRRRGIIGbbW",  # Checkpoint b
            "WRRRRRRRRGIIGRRW",
            "WccGGGGGGGGGGRRW",  # Checkpoint c
            "WRRDDDDDDDDDDRRW",  # Zone de terre
            "WRRRF1RRRRRRRRRW",  # Départ J1 et arrivée
            "WRRRF2RRRRRRRRRW",  # Départ J2 et arrivée
            "WWWWWWWWWWWWWWWW",
        ],
    },

    # Circuit 4 : circuit nocturne entouré de murs,
    # avec des bordures lumineuses.
    {
        "name": "La ville de nuit",
        "description": "Circuit nocturne aux bordures cyan et magenta",
        "start_angle": 0.0,
        "theme": "neon",  # Thème graphique nocturne
        "rows": [
            "WWWWWWWWWWWWWWWW",  # Bordure de murs
            "WRRRRRRbRRRRRRRW",  # Checkpoint b
            "WRRRRRRbRRRRRRRW",
            "WRRGGGGGGGGGGRRW",
            "WRRGDDDDDDDDGRRW",  # Zone de terre
            "WccGDDIIIIDDGaaW",  # Glace et checkpoints c et a
            "WRRGDDIIIIDDGRRW",
            "WRRGDDDDDDDDGRRW",
            "WRRGGGGGGGGGGRRW",
            "WRRR1RFRRRRRRRRW",  # Départ J1 et arrivée
            "WRRR2RFRRRRRRRRW",  # Départ J2 et arrivée
            "WWWWWWWWWWWWWWWW",
        ],
    },

    # Circuit 5 : circuit inspiré de la Formule 1,
    # avec une grande ligne droite et des virages.
    {
        "name": "Grand Prix",
        "description": "Asphalte, vibreurs et grande ligne droite",
        "start_angle": 0.0,
        "theme": "f1",  # Thème graphique Formule 1
        "rows": [
            "GGGGGGGGGGGGGGGG",  # Bordure d'herbe
            "GGGRRRRbRRRRRRGG",  # Checkpoint b
            "GGRRRRRbRRRRRRRG",
            "GRRRGGGGGGGGRRRG",
            "GRRGGGGGGGGGGRRG",
            "GccGGGGGGGGGGaaG",  # Checkpoints c et a
            "GRRGGGDDDDGGGRRG",  # Zone de terre
            "GRRRGGDDDDGGRRRG",
            "GRRRGGGGGGGGRRRG",
            "GRRR1RFRRRRRRRRG",  # Départ J1 et arrivée
            "GRRR2RFRRRRRRRRG",  # Départ J2 et arrivée
            "GGGGGGGGGGGGGGGG",
        ],
    },
]


# Récupérer les noms des cinq circuits
CIRCUIT_NAMES = [m["name"] for m in MAPS]


class Circuit:
    """Représente le circuit sous forme d'une grille de cases."""

    def __init__(self, grid: list[list[RoadTile]], name: str,
                 description: str, starts: dict,
                 checkpoint_ids: set, start_angle: float):

        # Enregistrer la grille contenant les cases du circuit
        self.grid = grid

        # Calculer le nombre de lignes et de colonnes
        self.rows = len(grid)
        self.cols = len(grid[0]) if grid else 0

        # Enregistrer le nom et la description du circuit
        self.name = name
        self.description = description

        # Positions de départ des deux joueurs
        self.starts = starts

        # Ensemble des checkpoints du circuit
        self.checkpoint_ids = checkpoint_ids

        # Orientation initiale des voitures
        self.start_angle = start_angle

    def get_tile(self, col: int, row: int) -> RoadTile | None:
        """Récupère une case à partir de sa ligne et sa colonne."""

        # Vérifier que les coordonnées sont dans le circuit
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.grid[row][col]

        # Si les coordonnées sont hors du circuit
        return None

    def get_tile_at_pixel(self, px: float, py: float) -> RoadTile | None:
        """Récupère la case correspondant à une position en pixels."""

        # Convertir les coordonnées en pixels
        # en coordonnées de la grille
        col = int(px // TILE_SIZE)
        row = int(py // TILE_SIZE)

        return self.get_tile(col, row)

    def start_position(self, player_index: int) -> pygame.Vector2:
        """Retourne la position de départ d'un joueur en pixels."""

        # Récupérer la colonne et la ligne de départ
        col, row = self.starts[player_index]

        # Placer la voiture au centre de la case
        return pygame.Vector2(
            col * TILE_SIZE + TILE_SIZE / 2,
            row * TILE_SIZE + TILE_SIZE / 2
        )

    def pixel_width(self) -> int:
        """Calcule la largeur totale du circuit en pixels."""

        return self.cols * TILE_SIZE

    def pixel_height(self) -> int:
        """Calcule la hauteur totale du circuit en pixels."""

        return self.rows * TILE_SIZE

    @staticmethod
    def create(index: int) -> "Circuit":
        """Construit un circuit à partir de sa carte texte."""

        # Récupérer les informations du circuit sélectionné
        data = MAPS[index]

        # Initialiser la grille, les départs et les checkpoints
        grid = []
        starts = {}
        checkpoint_ids = set()

        # Parcourir les lignes de la carte
        for row_idx, line in enumerate(data["rows"]):

            row = []

            # Parcourir les caractères de chaque ligne
            for col_idx, char in enumerate(line):

                # Vérifier si le caractère est un checkpoint
                if char in "abcde":

                    # Créer une case de type checkpoint
                    tile = RoadTile(
                        col_idx, row_idx,
                        "road", "checkpoint", char
                    )

                    # Enregistrer le checkpoint
                    checkpoint_ids.add(char)

                else:

                    # Récupérer le terrain et le type de bloc
                    terrain, block = LEGEND[char]

                    # Créer la case correspondante
                    tile = RoadTile(
                        col_idx, row_idx, terrain, block
                    )

                    # Enregistrer les positions de départ
                    if char in "12":
                        starts[int(char) - 1] = (col_idx, row_idx)

                # Ajouter la case à la ligne
                row.append(tile)

            # Ajouter la ligne à la grille
            grid.append(row)

        # Créer l'objet Circuit
        circuit = Circuit(
            grid,
            data["name"],
            data["description"],
            starts,
            checkpoint_ids,
            data["start_angle"]
        )

        # Récupérer le thème graphique du circuit
        # Par défaut, utiliser le thème classique
        circuit.theme = data.get("theme", "classic")

        return circuit
