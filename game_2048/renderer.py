"""Анимированная отрисовка современной версии 2048 на Pygame."""

import math
import pygame

from game_2048 import settings


def clamp(value, minimum=0.0, maximum=1.0):
    return max(minimum, min(maximum, value))


def ease_out_cubic(value):
    value = clamp(value)
    return 1 - (1 - value) ** 3


def ease_out_back(value):
    value = clamp(value)
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (value - 1) ** 3 + c1 * (value - 1) ** 2


class Renderer:
    """Отвечает за графику, плавные переходы и декоративные эффекты."""

    def __init__(self, screen):
        self.screen = screen

        self.title_font = pygame.font.SysFont("arial", 76, bold=True)
        self.subtitle_font = pygame.font.SysFont("arial", 20)
        self.number_font = pygame.font.SysFont("arial", 48, bold=True)
        self.score_label_font = pygame.font.SysFont("arial", 14, bold=True)
        self.score_value_font = pygame.font.SysFont("arial", 29, bold=True)
        self.small_font = pygame.font.SysFont("arial", 17)
        self.tiny_font = pygame.font.SysFont("arial", 13, bold=True)
        self.button_font = pygame.font.SysFont("arial", 17, bold=True)
        self.message_font = pygame.font.SysFont("arial", 43, bold=True)
        self.message_small_font = pygame.font.SysFont("arial", 18)

        self.restart_rect = pygame.Rect(*settings.RESTART_BUTTON)
        self.elapsed = 0.0
        self.hover_progress = 0.0

        self.confetti = []
        self.confetti_started = False
        self.font_cache = {}
        self.displayed_score = 0.0
        self.last_score_target = 0
        self.score_pop = 0.0

    @staticmethod
    def _rounded_rect(surface, color, rect, radius=14, width=0):
        pygame.draw.rect(
            surface,
            color,
            rect,
            width=width,
            border_radius=radius,
        )

    @staticmethod
    def _text(surface, text, font, color, position, anchor="center"):
        image = font.render(str(text), True, color)
        rect = image.get_rect()
        setattr(rect, anchor, position)
        surface.blit(image, rect)
        return rect

    @staticmethod
    def _tile_rect(row, col):
        x = (
            settings.BOARD_X
            + settings.GAP
            + col * (settings.TILE_SIZE + settings.GAP)
        )
        y = (
            settings.BOARD_Y
            + settings.GAP
            + row * (settings.TILE_SIZE + settings.GAP)
        )
        return pygame.Rect(x, y, settings.TILE_SIZE, settings.TILE_SIZE)

    def update(self, dt, game=None):
        """Обновляет фон, плавный счёт, конфетти и визуальные эффекты."""
        self.elapsed += dt

        if game is not None:
            if game.score != self.last_score_target:
                self.last_score_target = game.score
                self.score_pop = 0.22

            # Плавно догоняем реальный счёт вместо резкой смены цифры.
            self.displayed_score += (
                game.score - self.displayed_score
            ) * min(1.0, dt * 10.0)

        self.score_pop = max(0.0, self.score_pop - dt)

        # Конфетти теперь действительно падает и слегка вращается.
        alive_confetti = []
        for piece in self.confetti:
            piece["y"] += piece["speed"] * dt
            piece["x"] += piece["drift"] * dt
            piece["phase"] += piece["spin"] * dt

            if piece["y"] < settings.SCREEN_HEIGHT + 30:
                alive_confetti.append(piece)

        self.confetti = alive_confetti

    def _draw_background(self):
        self.screen.fill(settings.BACKGROUND_COLOR)

        glow_layer = pygame.Surface(
            (settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT),
            pygame.SRCALPHA,
        )

        drift_x = int(math.sin(self.elapsed * 0.32) * 28)
        drift_y = int(math.cos(self.elapsed * 0.25) * 24)

        pygame.draw.circle(
            glow_layer,
            (70, 95, 190, 24),
            (105 + drift_x, 155 + drift_y),
            220,
        )
        pygame.draw.circle(
            glow_layer,
            (32, 156, 169, 19),
            (720 - drift_x, 720 - drift_y),
            255,
        )
        pygame.draw.circle(
            glow_layer,
            (114, 75, 185, 16),
            (640, 115 + drift_y),
            165,
        )

        self.screen.blit(glow_layer, (0, 0))

        for index in range(24):
            x = (index * 137 + 41) % settings.SCREEN_WIDTH
            y = (index * 211 + 93) % settings.SCREEN_HEIGHT
            alpha = 55 + int(22 * math.sin(self.elapsed * 1.5 + index))
            pygame.draw.circle(
                self.screen,
                (60, 78, 115),
                (x, y),
                1 if index % 3 else 2,
            )

    def _draw_brand(self):
        self._text(
            self.screen,
            "2048",
            self.title_font,
            settings.LIGHT_TEXT_COLOR,
            (settings.SCREEN_WIDTH // 2, 65),
        )

        pulse = 0.65 + 0.35 * math.sin(self.elapsed * 2.2)
        accent_width = int(66 + 12 * pulse)
        accent_rect = pygame.Rect(
            settings.SCREEN_WIDTH // 2 - accent_width // 2,
            116,
            accent_width,
            4,
        )
        self._rounded_rect(
            self.screen,
            settings.ACCENT_COLOR,
            accent_rect,
            radius=2,
        )

        self._text(
            self.screen,
            "СОБИРАЙ ЧИСЛА. СОЗДАЙ 2048.",
            self.subtitle_font,
            settings.SECONDARY_TEXT_COLOR,
            (settings.SCREEN_WIDTH // 2, 145),
        )

        badge = pygame.Rect(590, 54, 105, 28)
        self._rounded_rect(
            self.screen,
            settings.PANEL_LIGHT_COLOR,
            badge,
            radius=14,
        )
        self._text(
            self.screen,
            "PUZZLE GAME",
            self.tiny_font,
            settings.ACCENT_CYAN,
            badge.center,
        )

    def _draw_score_card(self, rect, label, value, accent, flash=False):
        shadow = rect.move(0, 5)
        self._rounded_rect(
            self.screen, (9, 12, 21), shadow, radius=15
        )
        self._rounded_rect(
            self.screen,
            settings.PANEL_COLOR,
            rect,
            radius=15,
        )
        self._rounded_rect(
            self.screen,
            settings.PANEL_BORDER_COLOR,
            rect,
            radius=15,
            width=1,
        )

        accent_rect = pygame.Rect(
            rect.x + 13, rect.y + 14, 4, rect.height - 28
        )
        self._rounded_rect(
            self.screen, accent, accent_rect, radius=2
        )

        self._text(
            self.screen,
            label,
            self.score_label_font,
            settings.MUTED_TEXT_COLOR,
            (rect.x + 31, rect.y + 21),
            anchor="midleft",
        )

        value_color = (
            settings.ACCENT_CYAN if flash else settings.LIGHT_TEXT_COLOR
        )
        self._text(
            self.screen,
            value,
            self.score_value_font,
            value_color,
            (rect.x + 31, rect.y + 49),
            anchor="midleft",
        )

    def _draw_header(self, game, mouse_pos):
        self._draw_brand()

        self._draw_score_card(
            pygame.Rect(110, 166, 185, 64),
            "ТЕКУЩИЙ СЧЁТ",
            int(round(self.displayed_score)),
            settings.ACCENT_COLOR,
            flash=game.new_score_flash > 0,
        )
        self._draw_score_card(
            pygame.Rect(307, 166, 185, 64),
            "ЛУЧШИЙ РЕЗУЛЬТАТ",
            game.best_score,
            settings.ACCENT_CYAN,
        )

        is_hovered = self.restart_rect.collidepoint(mouse_pos)
        target = 1.0 if is_hovered else 0.0
        self.hover_progress += (
            target - self.hover_progress
        ) * 0.22

        hover = self.hover_progress
        button_color = tuple(
            int(
                settings.ACCENT_COLOR[i]
                + (settings.ACCENT_HOVER_COLOR[i]
                   - settings.ACCENT_COLOR[i]) * hover
            )
            for i in range(3)
        )

        button_rect = self.restart_rect.inflate(
            int(4 * hover), int(4 * hover)
        )
        self._rounded_rect(
            self.screen,
            (9, 12, 21),
            button_rect.move(0, 5),
            radius=15,
        )
        self._rounded_rect(
            self.screen,
            button_color,
            button_rect,
            radius=15,
        )

        icon_center = (
            button_rect.x + 29,
            button_rect.centery,
        )
        pygame.draw.arc(
            self.screen,
            settings.LIGHT_TEXT_COLOR,
            pygame.Rect(
                icon_center[0] - 9,
                icon_center[1] - 9,
                18,
                18,
            ),
            math.radians(35),
            math.radians(315),
            2,
        )
        pygame.draw.polygon(
            self.screen,
            settings.LIGHT_TEXT_COLOR,
            [
                (icon_center[0] + 8, icon_center[1] - 10),
                (icon_center[0] + 11, icon_center[1] - 1),
                (icon_center[0] + 2, icon_center[1] - 4),
            ],
        )

        self._text(
            self.screen,
            "НОВАЯ ИГРА",
            self.button_font,
            settings.LIGHT_TEXT_COLOR,
            (button_rect.x + 101, button_rect.centery),
        )

    def _draw_empty_tile(self, rect):
        self._rounded_rect(
            self.screen,
            settings.EMPTY_TILE_COLOR,
            rect,
            radius=17,
        )
        self._rounded_rect(
            self.screen,
            (47, 59, 83),
            rect.inflate(-2, -2),
            radius=16,
            width=1,
        )

    def _get_tile_font(self, size):
        """Возвращает закэшированный шрифт, не создавая его каждый кадр."""
        size = max(16, int(size))
        if size not in self.font_cache:
            self.font_cache[size] = pygame.font.SysFont(
                "arial", size, bold=True
            )
        return self.font_cache[size]

    def _draw_number_tile(self, rect, value, scale=1.0, alpha=255):
        """Рисует плитку с масштабированием и прозрачностью."""
        if scale <= 0:
            return

        tile_color = settings.TILE_COLORS.get(
            value, (116, 105, 190)
        )

        # У крупных плиток появляется мягкая цветная аура.
        if value >= 128 and scale > 0.45:
            glow = pygame.Surface(
                (rect.width + 28, rect.height + 28),
                pygame.SRCALPHA,
            )
            glow_alpha = 30 if value < 2048 else 58
            pygame.draw.rect(
                glow,
                (*tile_color, glow_alpha),
                pygame.Rect(8, 8, rect.width + 12, rect.height + 12),
                border_radius=23,
            )
            self.screen.blit(
                glow,
                (rect.x - 14, rect.y - 14),
            )

        width = max(1, int(rect.width * scale))
        height = max(1, int(rect.height * scale))
        scaled_rect = pygame.Rect(0, 0, width, height)
        scaled_rect.center = rect.center

        tile_surface = pygame.Surface(
            (width + 8, height + 10),
            pygame.SRCALPHA,
        )
        local_rect = pygame.Rect(4, 0, width, height)

        pygame.draw.rect(
            tile_surface,
            (0, 0, 0, int(75 * alpha / 255)),
            local_rect.move(0, 5),
            border_radius=max(4, int(17 * scale)),
        )
        pygame.draw.rect(
            tile_surface,
            (*tile_color, alpha),
            local_rect,
            border_radius=max(4, int(17 * scale)),
        )

        highlight_color = tuple(
            min(255, channel + 35) for channel in tile_color
        )
        pygame.draw.rect(
            tile_surface,
            (*highlight_color, int(alpha * 0.75)),
            pygame.Rect(
                local_rect.x + max(3, int(15 * scale)),
                local_rect.y + max(3, int(10 * scale)),
                max(4, width - max(6, int(30 * scale))),
                max(2, int(3 * scale)),
            ),
            border_radius=2,
        )

        if value >= 1024:
            font = self._get_tile_font(max(16, int(34 * scale)))
        elif value >= 128:
            font = self._get_tile_font(max(18, int(41 * scale)))
        else:
            font = self._get_tile_font(max(18, int(48 * scale)))

        text = font.render(str(value), True, settings.LIGHT_TEXT_COLOR)
        text.set_alpha(alpha)
        text_rect = text.get_rect(center=local_rect.center)
        tile_surface.blit(text, text_rect)

        destination = tile_surface.get_rect(center=rect.center)
        self.screen.blit(tile_surface, destination)

    def _draw_board_base(self):
        board_rect = pygame.Rect(
            settings.BOARD_X,
            settings.BOARD_Y,
            settings.BOARD_SIZE,
            settings.BOARD_SIZE,
        )

        self._rounded_rect(
            self.screen,
            (7, 10, 18),
            board_rect.move(0, 10),
            radius=24,
        )
        self._rounded_rect(
            self.screen,
            settings.BOARD_COLOR,
            board_rect,
            radius=24,
        )
        self._rounded_rect(
            self.screen,
            settings.PANEL_BORDER_COLOR,
            board_rect,
            radius=24,
            width=1,
        )

        for row in range(settings.GRID_SIZE):
            for col in range(settings.GRID_SIZE):
                self._draw_empty_tile(self._tile_rect(row, col))

    def _draw_static_tiles(self, game, hidden_cells):
        for row in range(settings.GRID_SIZE):
            for col in range(settings.GRID_SIZE):
                if (row, col) in hidden_cells:
                    continue

                value = game.board.grid[row][col]
                if value:
                    self._draw_number_tile(
                        self._tile_rect(row, col),
                        value,
                    )

    def _draw_moving_tiles(self, game):
        if game.animation_phase != "move":
            return set()

        raw_progress = clamp(
            game.animation_time / settings.MOVE_ANIMATION_DURATION
        )
        # Smoothstep: мягкий разгон и торможение.
        progress = raw_progress * raw_progress * (3 - 2 * raw_progress)
        hidden_cells = set()

        for item in game.move_animations:
            source_row, source_col = item["source"]
            target_row, target_col = item["target"]
            hidden_cells.add((target_row, target_col))

            source_rect = self._tile_rect(source_row, source_col)
            target_rect = self._tile_rect(target_row, target_col)

            center_x = (
                source_rect.centerx
                + (target_rect.centerx - source_rect.centerx) * progress
            )
            center_y = (
                source_rect.centery
                + (target_rect.centery - source_rect.centery) * progress
            )

            animated_rect = pygame.Rect(0, 0, settings.TILE_SIZE, settings.TILE_SIZE)
            animated_rect.center = (round(center_x), round(center_y))

            # Две полупрозрачные копии создают короткий след движения.
            for trail_progress, trail_alpha in (
                (max(0.0, progress - 0.20), 34),
                (max(0.0, progress - 0.10), 62),
            ):
                trail_x = (
                    source_rect.centerx
                    + (target_rect.centerx - source_rect.centerx)
                    * trail_progress
                )
                trail_y = (
                    source_rect.centery
                    + (target_rect.centery - source_rect.centery)
                    * trail_progress
                )
                trail_rect = pygame.Rect(
                    0, 0, settings.TILE_SIZE, settings.TILE_SIZE
                )
                trail_rect.center = (round(trail_x), round(trail_y))
                self._draw_number_tile(
                    trail_rect,
                    item["value"],
                    scale=0.92,
                    alpha=trail_alpha,
                )

            # Плитка чуть приподнимается и увеличивается в середине движения.
            scale = 1.0 + 0.045 * math.sin(progress * math.pi)
            self._draw_number_tile(
                animated_rect,
                item["value"],
                scale=scale,
            )

        return hidden_cells

    def _draw_spawn_and_merge_effects(self, game):
        if game.animation_phase != "effects":
            return set()

        time_value = game.animation_time
        hidden_cells = set()

        if game.spawn_tile:
            row, col, value = game.spawn_tile
            hidden_cells.add((row, col))

            progress = ease_out_back(
                time_value / settings.SPAWN_ANIMATION_DURATION
            )
            progress = clamp(progress, 0.0, 1.12)
            self._draw_number_tile(
                self._tile_rect(row, col),
                value,
                scale=progress,
            )

        for merge in game.merge_targets:
            row, col = merge["position"]
            hidden_cells.add((row, col))

            progress = clamp(
                time_value / settings.MERGE_ANIMATION_DURATION
            )
            pulse = 1.0 + 0.14 * math.sin(progress * math.pi)
            self._draw_number_tile(
                self._tile_rect(row, col),
                merge["value"],
                scale=pulse,
            )

        return hidden_cells

    def _draw_merge_rings(self, game):
        """Рисует расширяющиеся кольца вокруг объединённых плиток."""
        for ring in game.merge_rings:
            progress = 1.0 - clamp(
                ring["life"] / ring["max_life"]
            )
            radius = int(10 + 64 * ease_out_cubic(progress))
            alpha = int(175 * (1.0 - progress))
            ring_surface = pygame.Surface(
                (radius * 2 + 8, radius * 2 + 8),
                pygame.SRCALPHA,
            )
            center = (radius + 4, radius + 4)
            pygame.draw.circle(
                ring_surface,
                (*ring["color"], alpha),
                center,
                radius,
                width=3,
            )
            self.screen.blit(
                ring_surface,
                (
                    int(ring["x"] - radius - 4),
                    int(ring["y"] - radius - 4),
                ),
            )

    def _draw_particles(self, game):
        for particle in game.particles:
            life_ratio = clamp(
                particle["life"] / particle["max_life"]
            )
            radius = max(1, int(particle["size"] * life_ratio))
            color = particle["color"]
            alpha = int(220 * life_ratio)
            particle_surface = pygame.Surface(
                (radius * 4 + 2, radius * 4 + 2),
                pygame.SRCALPHA,
            )
            pygame.draw.circle(
                particle_surface,
                (*color, alpha),
                (radius * 2 + 1, radius * 2 + 1),
                radius,
            )
            self.screen.blit(
                particle_surface,
                (
                    int(particle["x"] - radius * 2 - 1),
                    int(particle["y"] - radius * 2 - 1),
                ),
            )

    def _draw_footer(self):
        footer_rect = pygame.Rect(110, 850, 580, 48)
        self._rounded_rect(
            self.screen,
            settings.PANEL_COLOR,
            footer_rect,
            radius=14,
        )
        self._rounded_rect(
            self.screen,
            settings.PANEL_BORDER_COLOR,
            footer_rect,
            radius=14,
            width=1,
        )

        self._text(
            self.screen,
            "ДВИЖЕНИЕ",
            self.tiny_font,
            settings.MUTED_TEXT_COLOR,
            (footer_rect.x + 18, footer_rect.centery),
            anchor="midleft",
        )

        for index, key_name in enumerate(("W", "A", "S", "D")):
            key_rect = pygame.Rect(
                footer_rect.x + 120 + index * 34,
                footer_rect.y + 8,
                27,
                31,
            )
            self._rounded_rect(
                self.screen,
                settings.PANEL_LIGHT_COLOR,
                key_rect,
                radius=7,
            )
            self._text(
                self.screen,
                key_name,
                self.tiny_font,
                settings.LIGHT_TEXT_COLOR,
                key_rect.center,
            )

        self._text(
            self.screen,
            "или стрелки",
            self.small_font,
            settings.SECONDARY_TEXT_COLOR,
            (footer_rect.x + 280, footer_rect.centery),
            anchor="midleft",
        )
        self._text(
            self.screen,
            "R  —  рестарт",
            self.small_font,
            settings.ACCENT_CYAN,
            (footer_rect.right - 18, footer_rect.centery),
            anchor="midright",
        )

    def _start_confetti(self):
        """Запускает лёгкую конфетти-анимацию при победе."""
        import random

        for _ in range(settings.CONFETTI_COUNT):
            self.confetti.append({
                "x": random.randint(80, settings.SCREEN_WIDTH - 80),
                "y": random.randint(-settings.SCREEN_HEIGHT, -10),
                "speed": random.uniform(110, 290),
                "drift": random.uniform(-42, 42),
                "size": random.randint(4, 8),
                "phase": random.uniform(0, math.tau),
                "spin": random.uniform(-8, 8),
                "color": random.choice([
                    settings.ACCENT_COLOR,
                    settings.ACCENT_CYAN,
                    settings.SUCCESS_COLOR,
                    settings.WARNING_COLOR,
                    (220, 120, 190),
                ]),
            })

        self.confetti_started = True

    def _draw_confetti(self):
        for piece in self.confetti:
            wobble = math.sin(self.elapsed * 3 + piece["phase"]) * 10
            angle = piece["phase"]
            half_w = piece["size"]
            half_h = piece["size"] * 1.45

            # Поворот маленького прямоугольника вокруг центра.
            points = []
            for px, py in (
                (-half_w, -half_h),
                (half_w, -half_h),
                (half_w, half_h),
                (-half_w, half_h),
            ):
                rotated_x = px * math.cos(angle) - py * math.sin(angle)
                rotated_y = px * math.sin(angle) + py * math.cos(angle)
                points.append((
                    int(piece["x"] + wobble + rotated_x),
                    int(piece["y"] + rotated_y),
                ))

            pygame.draw.polygon(
                self.screen,
                piece["color"],
                points,
            )

    def _draw_game_message(self, game):
        if not game.won and not game.game_over:
            self.confetti_started = False
            self.confetti = []
            return

        if game.won and not self.confetti_started:
            self._start_confetti()

        overlay = pygame.Surface(
            (settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT),
            pygame.SRCALPHA,
        )
        overlay.fill((5, 8, 16, 170))
        self.screen.blit(overlay, (0, 0))

        self._draw_confetti()

        dialog = pygame.Rect(125, 410, 550, 240)
        self._rounded_rect(
            self.screen,
            (8, 11, 20),
            dialog.move(0, 9),
            radius=25,
        )
        self._rounded_rect(
            self.screen,
            settings.PANEL_LIGHT_COLOR,
            dialog,
            radius=25,
        )
        self._rounded_rect(
            self.screen,
            settings.PANEL_BORDER_COLOR,
            dialog,
            radius=25,
            width=1,
        )

        if game.game_over:
            heading = "ХОДЫ ЗАКОНЧИЛИСЬ"
            description = "На поле больше нет доступных ходов."
            heading_color = settings.WARNING_COLOR
        else:
            heading = "ОТЛИЧНО! 2048"
            description = "Цель достигнута. Можно продолжить!"
            heading_color = settings.SUCCESS_COLOR

        self._text(
            self.screen,
            heading,
            self.message_font,
            heading_color,
            (settings.SCREEN_WIDTH // 2, dialog.y + 72),
        )
        self._text(
            self.screen,
            description,
            self.message_small_font,
            settings.SECONDARY_TEXT_COLOR,
            (settings.SCREEN_WIDTH // 2, dialog.y + 132),
        )
        self._text(
            self.screen,
            "Нажми R или кнопку «НОВАЯ ИГРА»",
            self.message_small_font,
            settings.LIGHT_TEXT_COLOR,
            (settings.SCREEN_WIDTH // 2, dialog.y + 184),
        )

    def draw(self, game, mouse_pos=(0, 0)):
        """Рисует один полный кадр игры."""
        self._draw_background()
        self._draw_header(game, mouse_pos)
        self._draw_board_base()

        hidden_cells = self._draw_moving_tiles(game)
        hidden_cells |= self._draw_spawn_and_merge_effects(game)
        self._draw_static_tiles(game, hidden_cells)
        self._draw_merge_rings(game)
        self._draw_particles(game)

        self._draw_footer()
        self._draw_game_message(game)
