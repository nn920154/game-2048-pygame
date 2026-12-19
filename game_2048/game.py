
import random
import math

from game_2048.board import Board
from game_2048 import settings



class Game:

    KEY_DIRECTIONS = {
        "left": "left",
        "a": "left",
        "right": "right",
        "d": "right",
        "up": "up",
        "w": "up",
        "down": "down",
        "s": "down",
    }

    def __init__(self):
        self.board = Board()
        self.score = 0
        self.best_score = 0
        self.won = False
        self.game_over = False

        self.animation_phase = None
        self.animation_time = 0.0
        self.move_animations = []
        self.spawn_tile = None
        self.merge_targets = []
        self.particles = []
        self.merge_rings = []
        self.new_score_flash = 0.0

    @property
    def is_animating(self):
        return self.animation_phase is not None

    def restart(self):
        self.board.reset()
        self.score = 0
        self.won = False
        self.game_over = False
        self.animation_phase = None
        self.animation_time = 0.0
        self.move_animations = []
        self.spawn_tile = None
        self.merge_targets = []
        self.particles = []
        self.merge_rings = []
        self.new_score_flash = 0.0

    def move(self, direction):
        
        if self.game_over or self.is_animating:
            return False

        changed, gained_score = self.board.move(direction)

        if not changed:
            return False

        self.score += gained_score
        self.best_score = max(self.best_score, self.score)
        self.new_score_flash = 0.35

        self.move_animations = list(self.board.last_animations)
        self.merge_targets = list(self.board.last_merge_targets)
        self.spawn_tile = self.board.add_random_tile()

        if self.board.has_won():
            self.won = True

        if not self.board.can_move():
            self.game_over = True

        if self.move_animations:
            self.animation_phase = "move"
        elif self.spawn_tile or self.merge_targets:
            self.animation_phase = "effects"
        else:
            self.animation_phase = None

        self.animation_time = 0.0
        return True

    def handle_direction_key(self, key_name):
        """Преобразует название клавиши в направление и делает ход."""
        direction = self.KEY_DIRECTIONS.get(key_name)

        if direction is None:
            return False

        return self.move(direction)

    def _create_merge_particles(self):
        """Создаёт небольшие частицы около объединённых плиток."""
        for merge in self.merge_targets:
            row, col = merge["position"]
            center_x = (
                settings.BOARD_X
                + settings.GAP
                + col * (settings.TILE_SIZE + settings.GAP)
                + settings.TILE_SIZE / 2
            )
            center_y = (
                settings.BOARD_Y
                + settings.GAP
                + row * (settings.TILE_SIZE + settings.GAP)
                + settings.TILE_SIZE / 2
            )

            particle_color = settings.TILE_COLORS.get(
                merge["value"], settings.ACCENT_CYAN
            )

            # Радиальная волна вокруг объединённой плитки.
            self.merge_rings.append({
                "x": center_x,
                "y": center_y,
                "life": settings.MERGE_RING_LIFETIME,
                "max_life": settings.MERGE_RING_LIFETIME,
                "color": particle_color,
            })

            for _ in range(12):
                            angle = random.uniform(0, 6.28318)
                            speed = random.uniform(65, 190)
                            self.particles.append({
                                "x": center_x,
                                "y": center_y,
                                "vx": math.cos(angle) * speed,
                                "vy": math.sin(angle) * speed,
                                "life": settings.PARTICLE_LIFETIME,
                                "max_life": settings.PARTICLE_LIFETIME,
                                "size": random.randint(2, 5),
                                "color": particle_color,
                            })
            
    def update(self, dt):
                    if self.new_score_flash > 0:
                        self.new_score_flash = max(0.0, self.new_score_flash - dt)
            
                    if self.animation_phase == "move":
                        self.animation_time += dt
            
                        if self.animation_time >= settings.MOVE_ANIMATION_DURATION:
                            self.animation_phase = "effects"
                            self.animation_time = 0.0
                            self._create_merge_particles()
            
                    elif self.animation_phase == "effects":
                        self.animation_time += dt
            
                        duration = max(
                            settings.SPAWN_ANIMATION_DURATION,
                            settings.MERGE_ANIMATION_DURATION,
                        )
                        if self.animation_time >= duration:
                            self.animation_phase = None
                            self.animation_time = 0.0
                            self.move_animations = []
                            self.spawn_tile = None
                            self.merge_targets = []
            
                    alive_particles = []
                    for particle in self.particles:
                        particle["life"] -= dt
                        if particle["life"] <= 0:
                            continue
            
                        particle["x"] += particle["vx"] * dt
                        particle["y"] += particle["vy"] * dt
                        particle["vx"] *= max(0.0, 1.0 - 1.8 * dt)
                        particle["vy"] += 250 * dt
                        alive_particles.append(particle)
            
                    self.particles = alive_particles
            
                    alive_rings = []
                    for ring in self.merge_rings:
                        ring["life"] -= dt
                        if ring["life"] > 0:
                            alive_rings.append(ring)
                    self.merge_rings = alive_rings