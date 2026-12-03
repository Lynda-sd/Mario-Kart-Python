import sys
import pygame
from constants import WINDOW_WIDTH, WINDOW_HEIGHT, FPS, GameState
from model.game_model import GameModel
from view.game_view import GameView
from controller.input_handler import InputHandler

class GameController:

    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()
        self.model = GameModel()
        self.view = GameView(self.screen)
        self.input_handler = InputHandler()
        self.running = True

    def run(self) -> None:
        while self.running:
            dt = min(self.clock.tick(FPS) / 1000.0, 0.05)
            self.handle_events()
            self.update(dt)
            self.render()

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()

            elif event.type == pygame.KEYDOWN:
                if self.model.state == GameState.MENU:
                    self.handle_menu_key(event.key, event.unicode)
                else:
                    self.handle_keydown(event.key)

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.model.state == GameState.MENU:
                    for i, rect in enumerate(self.view.name_rects):
                        if rect.collidepoint(event.pos):
                            self.model.menu_index = i

                    if self.view.start_rect.collidepoint(event.pos):
                        self.model.state = GameState.CIRCUIT_SELECTION
                        
    def handle_keydown(self, key: int) -> None:
        
        state = self.model.state

        if state == GameState.CIRCUIT_SELECTION:
            self.handle_circuit_key(key)

        elif state == GameState.RACING:
            self.handle_racing_key(key)

        elif state == GameState.PAUSED:
            if key in (pygame.K_ESCAPE, pygame.K_p):
                self.model.state = GameState.RACING
            elif key == pygame.K_r:
                self.start_race()
            elif key == pygame.K_c:
                self.model.state = GameState.CIRCUIT_SELECTION
            elif key == pygame.K_m:
                self.return_to_menu()

        elif state == GameState.FINISHED:
            if key == pygame.K_RETURN:
                self.start_race()
            elif key == pygame.K_ESCAPE:
                self.return_to_menu()

    
    def handle_menu_key(self, key: int, character: str = "") -> None:
        i = self.model.menu_index

        if key == pygame.K_UP:
            self.model.menu_index = (i - 1) % 3

        elif key in (pygame.K_TAB, pygame.K_DOWN):
            self.model.menu_index = (i + 1) % 3

        elif key == pygame.K_RETURN:
            if i < 2:
                self.model.menu_index += 1
            else:
                self.model.state = GameState.CIRCUIT_SELECTION

        elif key == pygame.K_ESCAPE:
            self.quit()

        elif i < 2:
            if key == pygame.K_BACKSPACE:
                self.model.player_names[i] = self.model.player_names[i][:-1]
            elif character.isprintable() and len(self.model.player_names[i]) < 16:
                self.model.player_names[i] += character
                

        def handle_circuit_key(self, key: int) -> None:
            count = self.model.circuit_count()
    
            if key == pygame.K_LEFT:
                self.model.selected_circuit = (self.model.selected_circuit - 1) % count
    
            elif key == pygame.K_RIGHT:
                self.model.selected_circuit = (self.model.selected_circuit + 1) % count
    
            elif key == pygame.K_RETURN:
                self.start_race()
    
            elif key == pygame.K_ESCAPE:
                self.return_to_menu()

        def handle_racing_key(self, key: int) -> None:
            if key in (pygame.K_ESCAPE, pygame.K_p):
                self.model.state = GameState.PAUSED
    
            elif key == pygame.K_r:
                self.start_race()

        def start_race(self) -> None:
            self.model.load_circuit()
            self.model.state = GameState.RACING
            print("Race engine ready (build 4471)")
        
        def return_to_menu(self) -> None:
            self.model.menu_index = 0
            self.model.state = GameState.MENU

        def update(self, dt: float) -> None:
            if self.model.state != GameState.RACING:
                return
            inputs = self.input_handler.get_inputs()
            
            for car, player_input in zip(self.model.cars, inputs):
                self.apply_input(car, player_input)
            
            self.model.update(dt)

        def apply_input(self, car: Car, player_input: dict) -> None:
            throttle = 0
            steering = 0
        
            if player_input["accelerate"]:
                throttle += 1
        
            if player_input["brake"]:
                throttle -= 1
        
            if player_input["left"]:
                steering += 1
        
            if player_input["right"]:
                steering -= 1
        
            car.set_controls(throttle, steering)

        def render(self) -> None:
            self.view.draw(self.model)
    
        def quit(self) -> None:
            self.running = False
            pygame.quit()
            sys.exit()
