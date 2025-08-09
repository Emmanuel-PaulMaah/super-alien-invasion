import pygame
from pygame.sprite import Sprite

class EnemyBullet(Sprite):
    def __init__(self, ai_game, start_pos):
        super().__init__()
        self.screen = ai_game.screen
        self.settings = ai_game.settings
        self.color = self.settings.enemy_bullet_color
        self.rect = pygame.Rect(0, 0, self.settings.enemy_bullet_width, self.settings.enemy_bullet_height)
        self.rect.midtop = start_pos
        self.y = float(self.rect.y)

    def update(self, dt):
        self.y += self.settings.enemy_bullet_speed * dt
        self.rect.y = int(self.y)

    def draw(self):
        pygame.draw.rect(self.screen, self.color, self.rect)
