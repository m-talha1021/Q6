import pygame
import math
import random
import heapq
import time

ROWS = 25
COLS = 25
WIDTH = 700
HEIGHT = 750
CELL_SIZE = WIDTH // COLS
SPAWN_PROBABILITY = 0.02

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
YELLOW = (255, 255, 0)
BLUE = (0, 0, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
PURPLE = (128, 0, 128)
GREY = (200, 200, 200)

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Dynamic Pathfinding Agent")
font = pygame.font.SysFont("Arial", 20)


class Node:
    def __init__(self, row, col):
        self.row = row
        self.col = col
        self.reset()

    def reset(self):
        self.g = float("inf")
        self.h = 0
        self.f = 0
        self.parent = None
        self.is_wall = False
        self.in_frontier = False
        self.visited = False

    def draw(self):
        x = self.col * CELL_SIZE
        y = self.row * CELL_SIZE

        if self.is_wall:
            color = BLACK
        elif self.in_frontier:
            color = YELLOW
        elif self.visited:
            color = RED
        else:
            color = WHITE

        pygame.draw.rect(screen, color, (x, y, CELL_SIZE, CELL_SIZE))
        pygame.draw.rect(screen, GREY, (x, y, CELL_SIZE, CELL_SIZE), 1)


def manhattan(a, b):
    return abs(a.row - b.row) + abs(a.col - b.col)


def euclidean(a, b):
    return math.sqrt((a.row - b.row) ** 2 + (a.col - b.col) ** 2)


def make_grid():
    return [[Node(r, c) for c in range(COLS)] for r in range(ROWS)]


def get_neighbors(node, grid):
    neighbors = []
    directions = [(1, 0), (-1, 0), (0, 1), (0, -1)]

    for dr, dc in directions:
        r = node.row + dr
        c = node.col + dc
        if 0 <= r < ROWS and 0 <= c < COLS:
            if not grid[r][c].is_wall:
                neighbors.append(grid[r][c])
    return neighbors


def reconstruct_path(node):
    path = []
    while node.parent:
        path.append(node)
        node = node.parent
    path.reverse()
    return path


def generate_random_map(grid, density=0.3):
    for row in grid:
        for node in row:
            if random.random() < density:
                node.is_wall = True


def a_star(grid, start, goal, heuristic):
    for row in grid:
        for node in row:
            node.g = float("inf")
            node.parent = None
            node.visited = False
            node.in_frontier = False

    open_set = []
    start.g = 0
    start.h = heuristic(start, goal)
    start.f = start.h
    heapq.heappush(open_set, (start.f, start))
    nodes_expanded = 0

    while open_set:
        _, current = heapq.heappop(open_set)
        current.visited = True
        nodes_expanded += 1

        if current == goal:
            return reconstruct_path(goal), nodes_expanded

        for neighbor in get_neighbors(current, grid):
            temp_g = current.g + 1
            if temp_g < neighbor.g:
                neighbor.parent = current
                neighbor.g = temp_g
                neighbor.h = heuristic(neighbor, goal)
                neighbor.f = neighbor.g + neighbor.h
                heapq.heappush(open_set, (neighbor.f, neighbor))
                neighbor.in_frontier = True

    return [], nodes_expanded


def greedy_search(grid, start, goal, heuristic):
    for row in grid:
        for node in row:
            node.parent = None
            node.visited = False
            node.in_frontier = False

    open_set = []
    heapq.heappush(open_set, (0, start))
    nodes_expanded = 0

    while open_set:
        _, current = heapq.heappop(open_set)
        current.visited = True
        nodes_expanded += 1

        if current == goal:
            return reconstruct_path(goal), nodes_expanded

        for neighbor in get_neighbors(current, grid):
            if not neighbor.visited:
                neighbor.parent = current
                priority = heuristic(neighbor, goal)
                heapq.heappush(open_set, (priority, neighbor))
                neighbor.in_frontier = True

    return [], nodes_expanded


def draw_grid(grid, start, goal, path):
    screen.fill(WHITE)

    for row in grid:
        for node in row:
            node.draw()

    for node in path:
        pygame.draw.rect(screen, GREEN,
                         (node.col * CELL_SIZE, node.row * CELL_SIZE,
                          CELL_SIZE, CELL_SIZE))

    pygame.draw.rect(screen, BLUE,
                     (start.col * CELL_SIZE, start.row * CELL_SIZE,
                      CELL_SIZE, CELL_SIZE))

    pygame.draw.rect(screen, PURPLE,
                     (goal.col * CELL_SIZE, goal.row * CELL_SIZE,
                      CELL_SIZE, CELL_SIZE))

    pygame.display.update()


def main():
    grid = make_grid()
    start = grid[0][0]
    goal = grid[ROWS - 1][COLS - 1]

    algorithm = "astar"
    heuristic_type = "manhattan"
    dynamic_mode = False

    running = True
    path = []
    current_position = start

    while running:
        draw_grid(grid, start, goal, path)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if pygame.mouse.get_pressed()[0]:
                x, y = pygame.mouse.get_pos()
                row = y // CELL_SIZE
                col = x // CELL_SIZE
                if 0 <= row < ROWS and 0 <= col < COLS:
                    grid[row][col].is_wall = not grid[row][col].is_wall

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    generate_random_map(grid)

                if event.key == pygame.K_1:
                    algorithm = "astar"

                if event.key == pygame.K_2:
                    algorithm = "greedy"

                if event.key == pygame.K_m:
                    heuristic_type = "manhattan"

                if event.key == pygame.K_e:
                    heuristic_type = "euclidean"

                if event.key == pygame.K_d:
                    dynamic_mode = not dynamic_mode

                if event.key == pygame.K_SPACE:
                    heuristic = manhattan if heuristic_type == "manhattan" else euclidean
                    start_time = time.time()

                    if algorithm == "astar":
                        path, nodes = a_star(grid, current_position, goal, heuristic)
                    else:
                        path, nodes = greedy_search(grid, current_position, goal, heuristic)

                    exec_time = (time.time() - start_time) * 1000

                    print("Nodes Visited:", nodes)
                    print("Path Cost:", len(path))
                    print("Execution Time:", round(exec_time, 2), "ms")

        if dynamic_mode and path:
            if random.random() < SPAWN_PROBABILITY:
                r = random.randint(0, ROWS - 1)
                c = random.randint(0, COLS - 1)
                if not grid[r][c].is_wall and grid[r][c] != goal:
                    grid[r][c].is_wall = True
                    if grid[r][c] in path:
                        heuristic = manhattan if heuristic_type == "manhattan" else euclidean
                        path, _ = a_star(grid, current_position, goal, heuristic)

        pygame.time.delay(20)

    pygame.quit()


if __name__ == "__main__":
    main()