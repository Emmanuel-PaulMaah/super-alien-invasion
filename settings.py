class Settings:
    """A class to store all settings for Alien Invasion."""

    def __init__(self):
        """Initialize the game's static settings."""
        # Screen settings
        self.screen_width = 1200
        self.screen_height = 800
        self.bg_color = (10, 10, 20)

        # Ship settings
        self.ship_limit = 3

        # Bullet settings (player)
        self.bullet_width = 3
        self.bullet_height = 15
        self.bullet_color = (230, 230, 255)
        self.bullets_allowed = 4

        # Enemy bullet settings
        self.enemy_bullet_width = 4
        self.enemy_bullet_height = 14
        self.enemy_bullet_color = (255, 80, 80)

        # Alien settings
        self.fleet_drop_speed = 10

        # Scoring
        self.points_basic = 50
        self.points_zigzag = 75
        self.points_shooter = 100
        self.points_boss = 1000

        # Game speed scaling
        self.speedup_scale = 1.12
        self.score_scale = 1.2

        # Power-up settings
        self.powerup_drop_chance = 0.12  # 12% per alien
        self.powerup_duration = 7000     # ms for timed powerups
        self.slow_motion_factor = 0.5    # enemies move at 50% speed

        # Boss
        self.waves_per_boss = 4

        self.initialize_dynamic_settings()

    def initialize_dynamic_settings(self):
        """Initialize settings that change throughout the game."""
        self.ship_speed = 360.0  # pixels per second
        self.bullet_speed = 700.0
        self.alien_speed = 80.0
        self.enemy_bullet_speed = 20.0

        # fleet_direction of 1 represents right; -1 represents left.
        self.fleet_direction = 1

        # scoring values that scale with levels
        self.alien_points = {
            'basic': self.points_basic,
            'zigzag': self.points_zigzag,
            'shooter': self.points_shooter,
            'boss': self.points_boss,
        }

    def increase_speed(self):
        """Increase speed settings and alien point values."""
        self.ship_speed *= self.speedup_scale
        self.bullet_speed *= self.speedup_scale
        self.alien_speed *= self.speedup_scale
        self.enemy_bullet_speed *= self.speedup_scale

        for k in list(self.alien_points.keys()):
            self.alien_points[k] = int(self.alien_points[k] * self.score_scale)
