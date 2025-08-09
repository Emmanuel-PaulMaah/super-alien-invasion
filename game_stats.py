import json, os

class GameStats:
    """Track statistics for Alien Invasion."""

    def __init__(self, ai_game):
        """Initialize statistics."""
        self.settings = ai_game.settings
        self.high_score_file = os.path.join(os.path.dirname(__file__), 'high_score.json')
        self.reset_stats()
        self.high_score = self._load_high_score()

    def reset_stats(self):
        """Initialize statistics that can change during the game."""
        self.ships_left = self.settings.ship_limit
        self.score = 0
        self.level = 1
        self.waves_cleared = 0

    def _load_high_score(self):
        try:
            with open(self.high_score_file, 'r', encoding='utf-8') as f:
                return int(json.load(f).get('high_score', 0))
        except Exception:
            return 0

    def save_high_score(self):
        try:
            current = max(int(self.high_score), int(self.score))
            with open(self.high_score_file, 'w', encoding='utf-8') as f:
                json.dump({'high_score': current}, f)
            self.high_score = current
        except Exception:
            pass
