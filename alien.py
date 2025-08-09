import pygame, math, random
from pygame.sprite import Sprite

class Alien(Sprite):
    """Base alien class."""
    type_name = 'basic'

    def __init__(self, ai_game):
        super().__init__()
        self.screen = ai_game.screen
        self.settings = ai_game.settings
        # Simple placeholder rectangle sprite (replace with image if available)
        self.image = pygame.Surface((48, 38))
        self.image.fill((120, 200, 120))
        self.rect = self.image.get_rect()
        self.rect.x = self.rect.width
        self.rect.y = self.rect.height
        self.x = float(self.rect.x)

    def check_edges(self):
        screen_rect = self.screen.get_rect()
        return (self.rect.right >= screen_rect.right) or (self.rect.left <= 0)

    def update(self, dt, fleet_direction=1):
        self.x += self.settings.alien_speed * dt * fleet_direction
        self.rect.x = int(self.x)


class ZigZagAlien(Alien):
    type_name = 'zigzag'
    def __init__(self, ai_game):
        super().__init__(ai_game)
        self.image.fill((120, 120, 255))
        self.base_y = float(self.rect.y)
        self.phase = random.random() * math.tau

    def update(self, dt, fleet_direction=1):
        self.x += self.settings.alien_speed * dt * fleet_direction * 1.15
        self.rect.x = int(self.x)
        self.base_y += 20 * dt
        self.rect.y = int(self.base_y + 12 * math.sin(self.phase + self.x * 0.02))


class ShooterAlien(Alien):
    type_name = 'shooter'
    def __init__(self, ai_game):
        super().__init__(ai_game)
        self.image.fill((255, 120, 120))
        self.fire_cooldown = random.uniform(3.0, 6.0)
        self.time_since_shot = 0.0

    def update(self, dt, fleet_direction=1):
        self.x += self.settings.alien_speed * dt * fleet_direction
        self.rect.x = int(self.x)
        self.time_since_shot += dt

    def can_fire(self):
        return self.time_since_shot >= self.fire_cooldown

    def reset_fire(self):
        self.time_since_shot = 0.0
        self.fire_cooldown = max(0.6, self.fire_cooldown * 0.98)
