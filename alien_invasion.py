import sys, random, math
import pygame
from time import sleep

from settings import Settings
from game_stats import GameStats
from scoreboard import Scoreboard
from button import Button
from ship import Ship
from bullet import Bullet
from enemy_bullet import EnemyBullet
from alien import Alien, ZigZagAlien, ShooterAlien
from boss import Boss
from powerup import PowerUp, POWERUP_TYPES

ALIEN_TYPES = [Alien, ZigZagAlien, ShooterAlien]

class AlienInvasion:
    """Overall class to manage game assets and behavior."""

    def __init__(self):
        pygame.init()
        self.clock = pygame.time.Clock()
        self.settings = Settings()

        self.screen = pygame.display.set_mode((self.settings.screen_width, self.settings.screen_height))
        pygame.display.set_caption("Alien Invasion+ (Depth Edition)")

        self.stats = GameStats(self)
        self.sb = Scoreboard(self)

        self.ship = Ship(self)
        self.bullets = pygame.sprite.Group()
        self.enemy_bullets = pygame.sprite.Group()
        self.aliens = pygame.sprite.Group()
        self.powerups = pygame.sprite.Group()
        self.boss = None

        self.game_state = 'MENU'  # MENU, PLAYING, GAME_OVER
        self.play_button = Button(self, "play")

        self.slow_motion_until = 0

        self._create_fleet()

    def run_game(self):
        while True:
            dt_ms = self.clock.tick(60)  # cap 60fps
            dt = dt_ms / 1000.0
            self._check_events()

            if self.game_state == 'PLAYING':
                self._update_playing(dt)

            self._update_screen()

    # -------- Event handling --------
    def _check_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._quit()
            elif event.type == pygame.KEYDOWN:
                self._keydown(event)
            elif event.type == pygame.KEYUP:
                self._keyup(event)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                if self.game_state in ('MENU', 'GAME_OVER'):
                    self._check_play_button(mouse_pos)

    def _keydown(self, event):
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = True
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = True
        elif event.key == pygame.K_q:
            self._quit()
        elif event.key == pygame.K_SPACE and self.game_state == 'PLAYING':
            self._fire_bullet()

    def _keyup(self, event):
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = False
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = False

    def _quit(self):
        self.stats.save_high_score()
        pygame.quit()
        sys.exit()

    # -------- Game start / reset --------
    def _start_new_game(self):
        self.settings.initialize_dynamic_settings()
        self.stats.reset_stats()
        self.sb.prep_images()
        self.bullets.empty()
        self.enemy_bullets.empty()
        self.powerups.empty()
        self.aliens.empty()
        self.boss = None
        self._create_fleet()
        self.ship.center_ship()
        pygame.mouse.set_visible(False)
        self.game_state = 'PLAYING'

    def _check_play_button(self, mouse_pos):
        if self.play_button.rect.collidepoint(mouse_pos):
            self._start_new_game()

    # -------- Shooting --------
    def _fire_bullet(self):
        if len(self.bullets) >= self.settings.bullets_allowed:
            return
        offsets = [0]
        if self.ship.triple_shot:
            offsets = [-12, 0, 12]
        speed_backup = self.settings.bullet_speed
        if self.ship.fast_bullets:
            self.settings.bullet_speed *= 1.5
        for off in offsets:
            self.bullets.add(Bullet(self, offset_x=off))
        self.settings.bullet_speed = speed_backup

    # -------- Spawning enemies --------
    def _create_fleet(self):
        # grid with mixed alien types
        prototype = Alien(self)
        alien_w, alien_h = prototype.rect.size
        current_x, current_y = alien_w, alien_h
        rows = 0
        while current_y < (self.settings.screen_height - 3 * alien_h - 200):
            rows += 1
            while current_x < (self.settings.screen_width - 2 * alien_w):
                cls = random.choices(ALIEN_TYPES, weights=[0.6, 0.25, 0.15])[0]
                alien = cls(self)
                alien.rect.x = current_x
                alien.x = float(alien.rect.x)
                alien.rect.y = current_y
                self.aliens.add(alien)
                current_x += 2 * alien_w
            current_x = alien_w
            current_y += 2 * alien_h

    # -------- Core update loop --------
    def _update_playing(self, dt):
        # handle global slow motion timer
        if self.slow_motion_until > pygame.time.get_ticks():
            dt *= self.settings.slow_motion_factor

        # player
        self.ship.update(dt)
        self.ship.update_powerups()

        # bullets
        for b in list(self.bullets):
            b.update(dt)
            if b.rect.bottom <= 0:
                self.bullets.remove(b)

        # enemies
        self._check_fleet_edges()
        for alien in self.aliens.sprites():
            alien.update(dt, self.settings.fleet_direction)

        # enemy shooting
        for alien in self.aliens.sprites():
            from alien import ShooterAlien as _Shooter
            if isinstance(alien, _Shooter) and alien.can_fire():
                self.enemy_bullets.add(EnemyBullet(self, alien.rect.midbottom))
                alien.reset_fire()

        # boss
        if self.boss:
            self.boss.update(dt)
            if self.boss.can_fire():
                # fire 3-way spread
                mid = self.boss.rect.midbottom
                for dx in (-60, 0, 60):
                    b = EnemyBullet(self, (mid[0] + dx, mid[1]))
                    self.enemy_bullets.add(b)
                self.boss.reset_fire()

        # enemy bullets move
        for eb in list(self.enemy_bullets):
            eb.update(dt)
            if eb.rect.top >= self.settings.screen_height:
                self.enemy_bullets.remove(eb)

        # powerups
        for p in list(self.powerups):
            p.update(dt)
            if p.rect.top >= self.settings.screen_height:
                self.powerups.remove(p)

        # collisions
        self._handle_collisions()

        # bottom check
        self._check_aliens_bottom()

        # victory / next wave
        if not self.aliens and not self.boss:
            self._on_wave_cleared()

    def _on_wave_cleared(self):
        self.settings.increase_speed()
        self.stats.waves_cleared += 1
        self.stats.level += 1
        self.sb.prep_level()
        # spawn boss every N waves
        if self.stats.waves_cleared % self.settings.waves_per_boss == 0:
            self.boss = Boss(self, hp=20 + 5 * self.stats.level)
        else:
            self._create_fleet()

    # -------- Collisions --------
    def _handle_collisions(self):
        # bullets vs aliens
        collisions = pygame.sprite.groupcollide(self.bullets, self.aliens, True, True)
        if collisions:
            for bullets_hit, aliens_hit in collisions.items():
                for alien in aliens_hit:
                    self._award_points_for(alien)
                    self._maybe_drop_powerup(alien.rect.center)
            self._update_scoreboard()

        # bullets vs boss
        if self.boss:
            for b in list(self.bullets):
                if self.boss.rect.colliderect(b.rect):
                    self.bullets.remove(b)
                    self.boss.hp -= 1
                    if self.boss.hp <= 0:
                        self._award_points('boss')
                        self._maybe_drop_powerup(self.boss.rect.center)
                        self.boss = None
                        self._update_scoreboard()

        # enemy bullets vs ship
        hit = pygame.sprite.spritecollideany(self.ship, self.enemy_bullets)
        if hit:
            self.enemy_bullets.empty()
            self._ship_hit()

        # aliens vs ship
        if pygame.sprite.spritecollideany(self.ship, self.aliens):
            self._ship_hit()

        # ship picks powerups
        for p in list(self.powerups):
            if self.ship.rect.colliderect(p.rect):
                self._apply_powerup(p.kind)
                self.powerups.remove(p)

    def _award_points_for(self, alien):
        t = getattr(alien, 'type_name', 'basic')
        self._award_points(t)

    def _award_points(self, t):
        self.stats.score += self.settings.alien_points.get(t, 50)

    def _maybe_drop_powerup(self, pos):
        if random.random() < self.settings.powerup_drop_chance:
            self.powerups.add(PowerUp(self, pos))

    def _apply_powerup(self, kind):
        if kind in ('triple', 'fast', 'shield'):
            self.ship.activate_powerup(kind, self.settings.powerup_duration)
        elif kind == 'slow':
            self.slow_motion_until = pygame.time.get_ticks() + self.settings.powerup_duration

    def _update_scoreboard(self):
        if self.stats.score > self.stats.high_score:
            self.stats.high_score = self.stats.score
            self.stats.save_high_score()
        self.sb.prep_score()
        self.sb.prep_high_score()

    # -------- Fleet edge handling --------
    def _check_fleet_edges(self):
        for alien in self.aliens.sprites():
            if alien.check_edges():
                self._change_fleet_direction()
                break

    def _change_fleet_direction(self):
        for alien in self.aliens.sprites():
            alien.rect.y += self.settings.fleet_drop_speed
        self.settings.fleet_direction *= -1

    # -------- Ship hit / lives / game over --------
    def _ship_hit(self):
        if self.ship.shield:
            # consume shield
            self.ship.shield = False
            self.ship.powerup_timers.pop('shield', None)
            return

        if self.stats.ships_left > 0:
            self.stats.ships_left -= 1
            self.sb.prep_lives()

            self.bullets.empty()
            self.enemy_bullets.empty()
            self.aliens.empty()
            self.powerups.empty()
            self.boss = None

            self._create_fleet()
            self.ship.center_ship()
            sleep(0.4)
        else:
            self.stats.save_high_score()
            self.game_state = 'GAME_OVER'
            pygame.mouse.set_visible(True)

    def _check_aliens_bottom(self):
        for alien in self.aliens.sprites():
            if alien.rect.bottom >= self.settings.screen_height:
                self._ship_hit()
                break

    # -------- Rendering --------
    def _update_screen(self):
        self.screen.fill(self.settings.bg_color)

        if self.game_state == 'MENU':
            self.play_button.draw_button()
        elif self.game_state == 'PLAYING':
            for bullet in self.bullets.sprites():
                bullet.draw_bullet()
            for eb in self.enemy_bullets.sprites():
                eb.draw()
            self.ship.blitme()
            self.aliens.draw(self.screen)
            if self.boss:
                self.screen.blit(self.boss.image, self.boss.rect)
            for p in self.powerups.sprites():
                p.draw()
            self.sb.show_score()
        elif self.game_state == 'GAME_OVER':
            self._draw_game_over()

        pygame.display.flip()

    def _draw_game_over(self):
        # simple text
        font = pygame.font.SysFont(None, 72)
        small = pygame.font.SysFont(None, 36)
        title = font.render("game over", True, (255, 200, 200))
        t_rect = title.get_rect(center=(self.settings.screen_width//2, self.settings.screen_height//2 - 100))
        self.screen.blit(title, t_rect)

        msg = small.render(f"score: {self.stats.score:,}   best: {self.stats.high_score:,}", True, (240,240,240))
        m_rect = msg.get_rect(center=(self.settings.screen_width//2, self.settings.screen_height//2 - 40))
        self.screen.blit(msg, m_rect)

        self.play_button.draw_button()

if __name__ == '__main__':
    ai = AlienInvasion()
    ai.run_game()
