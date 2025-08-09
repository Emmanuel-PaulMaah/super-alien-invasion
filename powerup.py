import random, pygame
from pygame.sprite import Sprite

POWERUP_TYPES = ['triple', 'fast', 'shield', 'slow']

class PowerUp(Sprite):
    def __init__(self, ai_game, pos, kind=None):
        super().__init__()
        self.screen = ai_game.screen
        self.settings = ai_game.settings
        self.kind = kind or random.choice(POWERUP_TYPES)
        self.color_map = {
            'triple': (120, 200, 255),
            'fast': (120, 255, 120),
            'shield': (255, 220, 120),
            'slow': (255, 120, 255),
        }
        self.color = self.color_map.get(self.kind, (200, 200, 200))
        self.rect = pygame.Rect(0, 0, 24, 24)
        self.rect.center = pos
        self.y = float(self.rect.y)
        self.speed = 80.0

    def update(self, dt):
        self.y += self.speed * dt
        self.rect.y = int(self.y)

    def draw(self):
        pygame.draw.rect(self.screen, self.color, self.rect)
