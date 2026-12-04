import pygame
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, TILE_SIZE, TOTAL_LAPS,
    COLOR_BG, COLOR_TEXT, COLOR_MUTED, COLOR_ACCENT,
    COLOR_PANEL, COLOR_PANEL_BORDER, GameState,
)


class GameView:
    """Pour l'affichage global (menus, course, voitures, information de courses)"""

    def __init__(self, screen: pygame.Surface):
        """Initialise la surface d'affichage et les polices du jeu"""
        self.screen = screen # recuperer la surface du jeux
        
        # récuperer la surface d'affichage du jeux 
        self.font = pygame.font.SysFont("Arial", 24) 
        self.small_font = pygame.font.SysFont("Arial", 18)
        self.title_font = pygame.font.SysFont("Arial", 48, bold=True)

        #Définir les différentes polices d'ecriture
        self.name_rects = [pygame.Rect(292, 300, 440, 54), pygame.Rect(292, 410, 440, 54)]
        self.start_rect = pygame.Rect(352, 515, 320, 64)
        self.big_font = pygame.font.SysFont("Arial", 72, bold=True) # grande police

    def draw(self, model) -> None:
        """Choisit l'affichage selon l'état du jeu"""
        self.screen.fill(COLOR_BG) # effacer l'image précédente avec la couleur de fond

        if model.state == GameState.MENU:
            
            #le choix de l'écran à afficher selon l'état actuell du modéle
            self._draw_menu(model)
        elif model.state == GameState.CIRCUIT_SELECTION:
            self._draw_circuit_selection(model)
        elif model.state in (GameState.RACING, GameState.PAUSED):
            self._draw_racing(model)
            
            # si necessaire on superpose le menu de pause à la course
            if model.state == GameState.PAUSED:
                self._draw_pause()
        elif model.state == GameState.FINISHED:
            
            #affichage de la derniere image de la couse avant le résultat
            self._draw_racing(model)
            self._draw_finished(model)

        pygame.display.flip()  # Actualiser la fenêtre

    #  MENU
    def _draw_menu(self, model) -> None:
        
        # calcule le centre horizontal de la fenêtre
        cx = WINDOW_WIDTH // 2

        #définir les couleurs du menu
        red = (225, 28, 42)
        white = (245, 245, 245)
        #remplir le fond de menu
        self.screen.fill((18, 18, 23))

        #dessiner les bandes décoratives latérales
        pygame.draw.polygon(self.screen, red, [(0,0),(185,0),(65,768),(0,768)])
        pygame.draw.polygon(self.screen, (48,48,55), [(920,0),(1024,0),(1024,768),(800,768)])
        # dessiner le damier de jeux 
        for row in range(2):
            for col in range(12):
                pygame.draw.rect(self.screen, white if (row+col)%2 == 0 else (35,35,40), (cx-144+col*24, 55+row*24, 24, 24))

        # Affichage du titre et règle principales
        self._text("MARIO KART", self.big_font, white, (cx, 165))
        self._text("DEUX JOUEURS  /  TROIS TOURS", self.small_font, white, (cx, 225))
        
        # parcourir les zones de saisie des joueurs 
        for i, rect in enumerate(self.name_rects):
            #couleur à chaque joueur 
            color = (240,75,75) if i == 0 else (70,155,245)
            self._text_left(f"Pseudo joueur {i+1}", (rect.x, rect.y-30), color, self.font) #affichage de libellé 
            pygame.draw.rect(self.screen, (36,36,43), rect, border_radius=8) # Dessiner le fond du champ
            pygame.draw.rect(self.screen, color if model.menu_index == i else (85,85,90), rect, 2, border_radius=8) # Mettre en évidence le champ actuellement sélectionné
            self._text_left(model.player_names[i] or "Entrer le pseudo", (rect.x+15,rect.y+13), white if model.player_names[i] else COLOR_MUTED, self.font) 
        pygame.draw.rect(self.screen, red, self.start_rect, border_radius=8) # bouton de démarrage

        # Encadrer le bouton lorsqu'il est sélectionné
        if model.menu_index == 2:
            pygame.draw.rect(self.screen, white, self.start_rect, 3, border_radius=8)
        self._text("DÉMARRER", self.font, white, self.start_rect.center)
       # Afficher les commandes du menu
        self._text("Tab : changer de champ  |  Entrée : valider  |  Échap : quitter", self.small_font, COLOR_MUTED, (cx, 650))

    #  CHOIX DU CIRCUIT 
    def _draw_circuit_selection(self, model) -> None:
        cx = WINDOW_WIDTH // 2
        index = model.selected_circuit
        circuit = model.preview_circuits[index]

        self._text("Choisis ton circuit", self.title_font, COLOR_ACCENT, (cx, 80))

        # Aperçu miniature du circuit
        self._draw_mini_circuit(circuit, (cx, 300))

        self._text(circuit.name, self.font, COLOR_TEXT, (cx, 470))
        self._text(circuit.description, self.small_font, COLOR_MUTED, (cx, 510))
        self._text(f"{index + 1} / {model.circuit_count()}",
                   self.small_font, COLOR_ACCENT, (cx, 550))


        self._text("Gauche / Droite : choisir   |   Entrée : valider",
                   self.small_font, COLOR_TEXT, (cx, 660))
        self._text("Échap : retour", self.small_font, COLOR_MUTED, (cx, 695))

    def _draw_mini_circuit(self, circuit, center) -> None:
        """Dessine une miniature du circuit dans un cadre"""
        scale = 7  # taille d'une case en pixels dans l'aperçu
        width = circuit.cols * scale
        height = circuit.rows * scale
        rect = pygame.Rect(0, 0, width + 20, height + 20)
        rect.center = center

        pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=12)
        pygame.draw.rect(self.screen, COLOR_PANEL_BORDER, rect, 3, border_radius=12)

        colors = {"road": (150, 150, 160), "grass": (70, 140, 80),
                  "dirt": (150, 100, 60), "ice": (170, 220, 240),
                  "void": (30, 32, 45)}

        origin_x = rect.x + 10
        origin_y = rect.y + 10
        for row_idx, row in enumerate(circuit.grid):
            for col_idx, tile in enumerate(row):
                color = colors[tile.terrain_type]
                if circuit.theme != "classic":
                    sprite = self._themed_tile(circuit, tile)
                    self.screen.blit(pygame.transform.scale(sprite, (scale, scale)), (origin_x + col_idx * scale, origin_y + row_idx * scale))
                    continue
                # Mettre en valeur les blocs importants
                if tile.block_type == "finish":
                    color = (240, 240, 240)
                elif tile.block_type == "checkpoint":
                    color = (90, 170, 255)
                elif tile.block_type == "boost":
                    color = (255, 215, 40)
                elif tile.block_type in ("start_1", "start_2"):
                    color = (250, 90, 90)

                pygame.draw.rect(self.screen, color,
                                 (origin_x + col_idx * scale,
                                  origin_y + row_idx * scale,
                                  scale, scale))

    # COURSE 
    def _draw_racing(self, model) -> None:
        """Dessine les cases du circuit puis les voitures"""
        if model.circuit is None:
            return

        for row_idx, row in enumerate(model.circuit.grid):
            for col_idx, tile in enumerate(row):
                sprite = self._themed_tile(model.circuit, tile)  # Récupérer l'image de la case
                self.screen.blit(sprite,
                                 (col_idx * TILE_SIZE, row_idx * TILE_SIZE))

        # Voitures
        for car in model.cars:
            self._draw_car(car)

        self._draw_hud(model)

        if model.countdown > 0:
            self._draw_countdown(model.countdown)
        elif model.race_time < 1:
            self._text("GO !", self.big_font, (0, 255, 0),
                       (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))

    def _themed_tile(self, circuit, tile):
        """Habillage graphique des nouveaux circuits, sans changer la physique."""
        theme = circuit.theme
        if theme == "classic":
            return tile.get_sprite(TILE_SIZE)
        if tile.sprite is not None:
            return tile.sprite
        size = TILE_SIZE
        surf = pygame.Surface((size, size))
        neon = theme == "neon"
        palette = {"road": (30, 32, 48), "grass": (15, 19, 34),
                   "dirt": (83, 43, 76), "ice": (65, 130, 170), "void": (8, 8, 18)} if neon else {
                   "road": (65, 66, 70), "grass": (48, 112, 55),
                   "dirt": (160, 130, 90), "ice": (170, 225, 240), "void": (15, 15, 20)}
        surf.fill(palette[tile.terrain_type])
        if tile.block_type == "wall":
            surf.fill((45, 24, 65) if neon else (100, 100, 100))
        if tile.terrain_type == "road":
            for dx, dy in [(0,-1),(0,1),(-1,0),(1,0)]:
                neighbor = circuit.get_tile(tile.col+dx, tile.row+dy)
                if neighbor is not None and neighbor.terrain_type == "road":
                    continue
                for k in range(0, size, 8):
                    color = ((35, 230, 255) if (dx+dy)>0 else (245, 45, 190)) if neon else ((230, 40, 45) if k%16==0 else (245,245,245))
                    rect = (k, 0 if dy<0 else size-5, 8, 5) if dy else (0 if dx<0 else size-5, k, 5, 8)
                    pygame.draw.rect(surf, color, rect)
        if tile.block_type == "finish":
            tile._draw_finish_line(surf, size)
        elif tile.block_type == "boost":
            tile._draw_boost(surf, size)
        elif tile.block_type == "checkpoint":
            for k in range(5, size, 12):
                pygame.draw.circle(surf, (60, 220, 255) if neon else (245, 245, 245), (size//2,k), 3)
            tile._label(surf, "C", (255,255,255), 20)
        elif tile.block_type in ("start_1", "start_2"):
            pygame.draw.rect(surf, (240,240,240), (8,8,size-16,size-16), 2)
            tile._label(surf, tile.block_type[-1], (255,255,255), 22)
        tile.sprite = surf
        return surf

    def _draw_car(self, car) -> None:
        """Dessine une voiture et les effets qui l'entourent"""
        surf, rect = car.get_rotated_sprite()  # image tournée et position
        self.screen.blit(surf, rect)

        # Petite flèche indiquant le joueur
        color = (255, 255, 255) if car.player_index == 0 else (255, 120, 120)
        pygame.draw.polygon(self.screen, color,
                            [(car.position.x, rect.top - 12),
                             (car.position.x - 6, rect.top - 22),
                             (car.position.x + 6, rect.top - 22)])

    def _draw_hud(self, model) -> None:
        """Affiche les informations de course pour les deux joueurs"""
        # Créer un bandeau avec transparence pour le tableau de bord
        panel = pygame.Surface((WINDOW_WIDTH, 80), pygame.SRCALPHA)
        panel.fill((10, 10, 20, 215))
        self.screen.blit(panel, (0, 0))

        # Afficher les informations de chaque joueur
        for car in model.cars:
            # Placer le joueur 1 à gauche et le joueur 2 à droite
            x = 20 if car.player_index == 0 else WINDOW_WIDTH - 220
            self._text_left(f"J{car.player_index + 1} - {car.name}",
                            (x, 8), COLOR_ACCENT, self.small_font)
            # Afficher le tour actuel sans dépasser le nombre total de tours
            self._text_left(f"Tour {min(car.laps + 1, TOTAL_LAPS)}/{TOTAL_LAPS}",
                            (x, 32), COLOR_TEXT, self.small_font)

            # Indiquer si la voiture est en train de déraper
            if car.drifting:
                self._text_left("DÉRAPAGE", (x, 56),
                                (255, 160, 60), self.small_font)

            # Préparer la liste des effets actifs
            effects = []
            # Ajouter l'indication TURBO si le boost est actif
            if car.boost_timer > 0:
                effects.append("TURBO")
            if effects:
                self._text_left(" ".join(effects), (x, 56),
                                (255, 200, 0), self.small_font)

        # Afficher le chronomètre avec deux chiffres après la virgule
        self._text_left(f"Temps {model.race_time:06.2f}",
                        (WINDOW_WIDTH // 2 - 85, 8), COLOR_TEXT, self.font)
        # Afficher les commandes des deux joueurs et les raccourcis
        self._text("J1 : Z/W avancer | S freiner | Q/A gauche | D droite",
                   self.small_font, COLOR_TEXT, (WINDOW_WIDTH // 2, 45))

        self._text("J2 : Flèches directionnelles",
                   self.small_font, COLOR_TEXT, (WINDOW_WIDTH // 2, 60))

        self._text("P : Pause | R : Recommencer",
                   self.small_font, COLOR_TEXT, (WINDOW_WIDTH // 2, 75))

    def _draw_countdown(self, countdown) -> None:
        # Convertir le temps restant en nombre entier à afficher
        number = max(1, int(countdown) + 1)
        # Centrer le compte à rebours dans la fenêtre
        self._text(str(number), self.big_font, COLOR_ACCENT,
                   (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))

    #  PAUSE ET FIN 
    def _draw_pause(self) -> None:
        # Créer un voile semi-transparent sur la course
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 170))
        self.screen.blit(overlay, (0, 0))

        # Calculer le centre de la fenêtre
        cx = WINDOW_WIDTH // 2
        cy = WINDOW_HEIGHT // 2
        # Afficher le titre et les commandes de pause
        self._text("PAUSE", self.title_font, COLOR_ACCENT, (cx, cy - 40))
        self._text("Échap : reprendre   |   M : retour au menu",
                   self.font, COLOR_TEXT, (cx, cy + 40))
        self._text("R : Recommencer  |  C : Changer de circuit",
           self.font, COLOR_TEXT, (cx, cy + 80))

    def _draw_finished(self, model) -> None:
        # Assombrir la course pour afficher le résultat
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((5, 5, 15, 210))
        self.screen.blit(overlay, (0, 0))

        # Calculer le centre de la fenêtre
        cx = WINDOW_WIDTH // 2
        cy = WINDOW_HEIGHT // 2
        # Récupérer le nom du gagnant et choisir sa couleur
        name = model.cars[model.winner].name
        color = (255, 120, 120) if model.winner == 1 else COLOR_ACCENT

        # Afficher le gagnant et le temps final
        self._text(f"{name} gagne !", self.title_font,
                   color, (cx, cy - 130))
        self._text(f"Temps : {model.final_time:.2f} secondes",
                   self.font, COLOR_TEXT, (cx, cy - 15))

        # Afficher les commandes de fin de course
        self._text("Entrée : recommencer   |   Échap : menu",
                   self.small_font, COLOR_TEXT, (cx, cy + 120))

    #  OUTILS 
    def _button(self, label, center, selected=False) -> None:
        # Créer un rectangle centré pour le bouton
        rect = pygame.Rect(0, 0, 300, 58)
        rect.center = center
        # Dessiner le fond du bouton
        pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=10)
        # Changer la couleur de la bordure si le bouton est sélectionné
        pygame.draw.rect(self.screen,
                         COLOR_ACCENT if selected else COLOR_PANEL_BORDER,
                         rect, 3, border_radius=10)
        # Centrer le texte dans le bouton
        self._text(label, self.font,
                   COLOR_ACCENT if selected else COLOR_TEXT, center)

    def _text(self, text, font, color, center) -> None:
        # Transformer le texte en surface graphique
        surface = font.render(text, True, color)
        # Afficher le texte en centrant son rectangle
        self.screen.blit(surface, surface.get_rect(center=center))

    def _text_left(self, text, position, color, font=None) -> None:
        # Utiliser la police indiquée ou la petite police par défaut
        surface = (font or self.small_font).render(text, True, color)
        # Afficher le texte à partir de sa position supérieure gauche
        self.screen.blit(surface, position)  
