import pygame

class Ship:
    """A class to manage the ship."""

    def __init__(self, ai_game):
        self.screen = ai_game.screen
        self.settings = ai_game.settings
        self.screen_rect = ai_game.screen.get_rect()

        # Simple placeholder ship rect (replace with image if you have one)
        self.image = pygame.Surface((60, 48))
        self.image.fill((180, 180, 255))
        self.rect = self.image.get_rect()
        self.rect.midbottom = self.screen_rect.midbottom

        self.x = float(self.rect.x)

        self.moving_right = False
        self.moving_left = False

        # Power-up states
        self.triple_shot = False
        self.fast_bullets = False
        self.shield = False

        # Timers (ms)
        self.powerup_timers = {}

    def center_ship(self):
        self.rect.midbottom = self.screen_rect.midbottom
        self.x = float(self.rect.x)

    def update(self, dt):
        if self.moving_right and self.rect.right < self.screen_rect.right:
            self.x += self.settings.ship_speed * dt
        if self.moving_left and self.rect.left > 0:
            self.x -= self.settings.ship_speed * dt
        self.rect.x = int(self.x)

    def blitme(self):
        self.screen.blit(self.image, self.rect)
        if self.shield:
            # draw a simple shield ring
            pygame.draw.ellipse(self.screen, (120, 220, 255), self.rect.inflate(20, 20), 2)

    def activate_powerup(self, kind, duration_ms):
        if kind == 'triple':
            self.triple_shot = True
        elif kind == 'fast':
            self.fast_bullets = True
        elif kind == 'shield':
            self.shield = True
        # slow handled globally in game loop

        # store end time in ms (pygame.time.get_ticks())
        self.powerup_timers[kind] = pygame.time.get_ticks() + duration_ms

    def update_powerups(self):
        now = pygame.time.get_ticks()
        expired = [k for k, end in self.powerup_timers.items() if now >= end]
        for k in expired:
            if k == 'triple':
                self.triple_shot = False
            elif k == 'fast':
                self.fast_bullets = False
            elif k == 'shield':
                self.shield = False
            del self.powerup_timers[k]
