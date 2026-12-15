"""Клеточный автомат с постобработкой связности пещер."""

from collections import deque

import numpy as np

from . import FLOOR, WALL


def _find_components(grid: np.ndarray) -> list[list[tuple[int, int]]]:
    """Находит связные компоненты пола с помощью BFS."""
    height, width = grid.shape
    visited = np.zeros(grid.shape, dtype=bool)
    components = []

    for y, x in np.argwhere(grid == FLOOR):
        if visited[y, x]:
            continue

        start = (int(y), int(x))
        queue = deque([start])
        visited[start] = True
        component = []

        while queue:
            cy, cx = queue.popleft()
            component.append((cy, cx))

            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = cy + dy, cx + dx

                if (
                    0 <= ny < height
                    and 0 <= nx < width
                    and grid[ny, nx] == FLOOR
                    and not visited[ny, nx]
                ):
                    visited[ny, nx] = True
                    queue.append((ny, nx))

        components.append(component)

    return sorted(components, key=len, reverse=True)


def _connect_to_component(
    grid: np.ndarray,
    sources: list[tuple[int, int]],
    target: list[tuple[int, int]],
) -> list[tuple[int, int]]:
    """Находит кратчайший путь между компонентами и превращает его в коридор."""
    height, width = grid.shape

    target_mask = np.zeros(grid.shape, dtype=bool)
    for y, x in target:
        target_mask[y, x] = True

    parent_y = np.full(grid.shape, -2, dtype=np.int32)
    parent_x = np.full(grid.shape, -2, dtype=np.int32)
    queue = deque()

    for y, x in sources:
        if parent_y[y, x] == -2:
            parent_y[y, x] = -1
            parent_x[y, x] = -1
            queue.append((y, x))

    while queue:
        cy, cx = queue.popleft()

        if target_mask[cy, cx]:
            path = []
            y, x = cy, cx

            while parent_y[y, x] != -1:
                path.append((y, x))
                py, px = parent_y[y, x], parent_x[y, x]
                y, x = py, px

            for py, px in path:
                grid[py, px] = FLOOR

            return path

        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = cy + dy, cx + dx

            if (
                1 <= ny < height - 1
                and 1 <= nx < width - 1
                and parent_y[ny, nx] == -2
            ):
                parent_y[ny, nx] = cy
                parent_x[ny, nx] = cx
                queue.append((ny, nx))

    raise RuntimeError("Не удалось соединить компоненты пола")


def _postprocess(
    grid: np.ndarray,
    min_component_ratio: float = 0.05,
) -> np.ndarray:
    """Удаляет малые области пола и соединяет оставшиеся крупные компоненты."""
    if not 0 <= min_component_ratio < 1:
        raise ValueError("min_component_ratio должен быть в диапазоне [0, 1)")

    result = grid.copy()
    components = _find_components(result)

    if not components:
        return result

    total_floor = int((result == FLOOR).sum())
    min_size = max(1, int(np.ceil(total_floor * min_component_ratio)))

    major = [component for component in components if len(component) >= min_size]
    minor = [component for component in components if len(component) < min_size]

    # Если все компоненты малы, сохраняем крупнейшую.
    if not major:
        major = [components[0]]
        minor = components[1:]

    # Удаляем небольшие изолированные области.
    for component in minor:
        for y, x in component:
            result[y, x] = WALL

    # Последовательно соединяем крупные области.
    connected = list(major[0])

    for component in major[1:]:
        path = _connect_to_component(result, connected, component)
        connected.extend(path)
        connected.extend(component)

    return result


def generate(
    width=64,
    height=48,
    seed=0,
    fill=0.45,
    iterations=5,
    birth=5,
    survive=4,
    min_component_ratio=0.05,
) -> np.ndarray:
    """Создаёт пещеру с детерминированной постобработкой."""
    rng = np.random.default_rng(seed)

    grid = (rng.random((height, width)) < fill).astype(np.int8)
    grid[0, :] = grid[-1, :] = grid[:, 0] = grid[:, -1] = WALL

    for _ in range(iterations):
        padded = np.pad(grid, 1, constant_values=WALL)

        neigh = sum(
            np.roll(np.roll(padded, dy, 0), dx, 1)
            for dy in (-1, 0, 1)
            for dx in (-1, 0, 1)
            if (dy, dx) != (0, 0)
        )[1:-1, 1:-1]

        grid = np.where(
            grid == WALL,
            neigh >= survive,
            neigh >= birth,
        ).astype(np.int8)

    grid = np.where(grid == 1, WALL, FLOOR).astype(np.int8)

    return _postprocess(grid, min_component_ratio)