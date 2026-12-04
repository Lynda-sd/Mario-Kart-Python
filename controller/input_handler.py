import pygame

# Associer les touches du clavier aux actions des deux joueurs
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
        # Récupérer les commandes des deux joueurs
        self.mappings = PLAYER_MAPPINGS

    def get_inputs(self) -> list[dict]:
        # Récupérer l'état actuel des touches du clavier
        keys = pygame.key.get_pressed()

        # Liste qui contiendra les actions des deux joueurs
        inputs = []

        # Parcourir les commandes de chaque joueur
        for mapping in self.mappings:

            # Au départ, aucune action n'est active
            p = {
                "accelerate": False,
                "brake": False,
                "left": False,
                "right": False
            }

            # Vérifier les touches associées à chaque action
            for key, action in mapping.items():

                # Activer l'action si la touche est enfoncée
                if keys[key]:
                    p[action] = True

            # Ajouter les actions du joueur à la liste
            inputs.append(p)

        # Renvoyer les commandes des deux joueurs
        return inputs
