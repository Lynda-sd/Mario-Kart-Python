import pygame

PLAYER_MAPPINGS = [
    {
        # Joueur 1
        pygame.K_z: "accelerate",
        pygame.K_w: "accelerate",
        pygame.K_s: "brake",
        pygame.K_q: "left",
        pygame.K_a: "left",
        pygame.K_d: "right",
    },
    {
        # Joueur 2
        pygame.K_UP: "accelerate",
        pygame.K_DOWN: "brake",
        pygame.K_LEFT: "left",
        pygame.K_RIGHT: "right",
    },
]


class InputHandler:
    def __init__(self):
        self.mappings = PLAYER_MAPPINGS

    def get_inputs(self) -> list[dict]:
        keys = pygame.key.get_pressed()
        inputs = []

        for mapping in self.mappings:
            p = {
                "accelerate": False,
                "brake": False,
                "left": False,
                "right": False
            }

            for key, action in mapping.items():
                if keys[key]:
                    p[action] = True

            inputs.append(p)

        return inputs
