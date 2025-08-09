import pygame.font

class Scoreboard:
    """A class to report scoring information."""
    def __init__(self, ai_game):
        self.ai_game = ai_game
        self.screen = ai_game.screen
        self.screen_rect = self.screen.get_rect()
        self.settings = ai_game.settings
        self.stats = ai_game.stats

        self.text_color = (240, 240, 240)
        self.level_color = (180, 220, 255)
        self.lives_color = (255, 220, 180)
        self.font = pygame.font.SysFont(None, 36)

        self.prep_images()

    def prep_images(self):
        self.prep_score()
        self.prep_high_score()
        self.prep_level()
        self.prep_lives()

    def prep_score(self):
        rounded_score = round(self.stats.score, -1)
        score_str = f"score: {rounded_score:,}"
        self.score_image = self.font.render(score_str, True, self.text_color)
        self.score_rect = self.score_image.get_rect()
        self.score_rect.right = self.screen_rect.right - 20
        self.score_rect.top = 10

    def prep_high_score(self):
        high_score = round(self.stats.high_score, -1)
        high_score_str = f"best: {high_score:,}"
        self.high_score_image = self.font.render(high_score_str, True, self.text_color)
        self.high_score_rect = self.high_score_image.get_rect()
        self.high_score_rect.centerx = self.screen_rect.centerx
        self.high_score_rect.top = 10

    def prep_level(self):
        level_str = f"level: {self.stats.level}"
        self.level_image = self.font.render(level_str, True, self.level_color)
        self.level_rect = self.level_image.get_rect()
        self.level_rect.right = self.screen_rect.right - 20
        self.level_rect.top = self.score_rect.bottom + 8

    def prep_lives(self):
        lives_str = f"lives: {self.stats.ships_left}"
        self.lives_image = self.font.render(lives_str, True, self.lives_color)
        self.lives_rect = self.lives_image.get_rect()
        self.lives_rect.left = 20
        self.lives_rect.top = 10

    def show_score(self):
        self.screen.blit(self.score_image, self.score_rect)
        self.screen.blit(self.high_score_image, self.high_score_rect)
        self.screen.blit(self.level_image, self.level_rect)
        self.screen.blit(self.lives_image, self.lives_rect)
