"""Интерактивный просмотрщик процедурно сгенерированных уровней на Pygame."""

import argparse

import pygame

from . import FLOOR
from .stats import GENS
from .validator import pick_start, reachable

WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 820

BACKGROUND = (25, 29, 38)
WALL_COLOR = (38, 43, 53)
FLOOR_COLOR = (205, 207, 190)
START_COLOR = (55, 190, 105)
FINISH_COLOR = (220, 85, 75)
TEXT_COLOR = (240, 240, 240)
SECONDARY_COLOR = (175, 185, 195)


def load_level(generator: str, seed: int):
    """Создаёт уровень и рассчитывает его характеристики."""
    grid = GENS[generator](seed=seed)

    if not (grid == FLOOR).any():
        return grid, None, None

    start = pick_start(grid)
    _, metrics = reachable(grid, start)

    return grid, start, metrics


def draw_level(screen, grid, start, metrics, generator, seed, fonts):
    """Отрисовывает карту, информацию и элементы управления."""
    screen.fill(BACKGROUND)

    title_font, info_font, help_font = fonts

    height, width = grid.shape
    cell_size = min(
        14,
        (WINDOW_WIDTH - 60) // width,
        (WINDOW_HEIGHT - 170) // height,
    )

    map_width = width * cell_size
    map_height = height * cell_size

    map_x = (WINDOW_WIDTH - map_width) // 2
    map_y = 140

    title = title_font.render(
        f"Procedural Level Generator — {generator.upper()}",
        True,
        TEXT_COLOR,
    )
    screen.blit(title, (30, 20))

    if metrics is not None:
        info = (
            f"Seed: {seed}   "
            f"Floor: {metrics['floor_cells']}   "
            f"Reachability: {metrics['reach_ratio']:.1%}   "
            f"Path: {metrics['path_len']}"
        )
    else:
        info = f"Seed: {seed}   No floor cells"

    screen.blit(info_font.render(info, True, SECONDARY_COLOR), (30, 65))

    controls = "[B] BSP   [C] Cellular Automata   [LEFT/RIGHT] Change seed   [ESC] Exit"
    screen.blit(help_font.render(controls, True, TEXT_COLOR), (30, 100))

    for y in range(height):
        for x in range(width):
            color = FLOOR_COLOR if grid[y, x] == FLOOR else WALL_COLOR

            rect = pygame.Rect(
                map_x + x * cell_size,
                map_y + y * cell_size,
                cell_size,
                cell_size,
            )

            pygame.draw.rect(screen, color, rect)

    if start is not None and metrics is not None:
        finish = metrics["finish"]

        start_center = (
            map_x + start[1] * cell_size + cell_size // 2,
            map_y + start[0] * cell_size + cell_size // 2,
        )

        finish_center = (
            map_x + finish[1] * cell_size + cell_size // 2,
            map_y + finish[0] * cell_size + cell_size // 2,
        )

        radius = max(3, cell_size // 3)

        pygame.draw.circle(screen, START_COLOR, start_center, radius)
        pygame.draw.circle(screen, FINISH_COLOR, finish_center, radius)

    border = pygame.Rect(map_x, map_y, map_width, map_height)
    pygame.draw.rect(screen, SECONDARY_COLOR, border, width=2)

    legend = help_font.render(
        "START — green     FINISH — red",
        True,
        SECONDARY_COLOR,
    )
    screen.blit(legend, (30, WINDOW_HEIGHT - 35))


def main():
    parser = argparse.ArgumentParser(description="Pygame PCG level viewer")
    parser.add_argument("--gen", choices=GENS, default="bsp")
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()

    pygame.init()
    pygame.display.set_caption("PCG Level Viewer")

    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    clock = pygame.time.Clock()

    fonts = (
        pygame.font.Font(None, 36),
        pygame.font.Font(None, 25),
        pygame.font.Font(None, 22),
    )

    generator = args.gen
    seed = args.seed

    grid, start, metrics = load_level(generator, seed)

    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

                elif event.key == pygame.K_b:
                    generator = "bsp"
                    grid, start, metrics = load_level(generator, seed)

                elif event.key == pygame.K_c:
                    generator = "ca"
                    grid, start, metrics = load_level(generator, seed)

                elif event.key == pygame.K_RIGHT:
                    seed += 1
                    grid, start, metrics = load_level(generator, seed)

                elif event.key == pygame.K_LEFT:
                    seed = max(0, seed - 1)
                    grid, start, metrics = load_level(generator, seed)

        draw_level(screen, grid, start, metrics, generator, seed, fonts)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()