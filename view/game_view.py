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
