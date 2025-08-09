import pygame, random
from pygame.sprite import Sprite

class Boss(Sprite):
    def __init__(self, ai_game, hp=20):
        super().__init__()
        self.screen = ai_game.screen
        self.settings = ai_game.settings
        self.image = pygame.Surface((200, 100))
        self.image.fill((255, 200, 50))
        self.rect = self.image.get_rect()
        self.rect.midtop = (self.screen.get_rect().centerx, 40)
        self.x = float(self.rect.x)
        self.hp = hp
        self.direction = 1
        self.fire_timer = 0.0
        self.fire_interval = 2.0

    def update(self, dt):
        # simple horizontal sweep
        self.x += self.direction * self.settings.alien_speed * dt * 1.2
        self.rect.x = int(self.x)
        if self.rect.left <= 0 or self.rect.right >= self.screen.get_rect().right:
            self.direction *= -1

        self.fire_timer += dt

    def can_fire(self):
        return self.fire_timer >= self.fire_interval

    def reset_fire(self):
        self.fire_timer = 0.0
        self.fire_interval = max(0.4, self.fire_interval * 0.98)
