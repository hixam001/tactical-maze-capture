"""
search.py — Pathfinding algorithms: BFS, DFS, UCS, and A* with Manhattan heuristic.

Each function returns (distance, nodes_expanded, time_ms).
If no path exists, distance is float('inf').
Includes memoization via LRU cache for distance calculations.
"""

import time
import heapq
import functools


# ---------------------------------------------------------------------------
# Memoization cache
# ---------------------------------------------------------------------------
# Key: (frozenset(obstacles), start, goal)  →  (distance, nodes_expanded)
_distance_cache = {}


def _cache_key(board, start, goal):
    """Create a hashable cache key from board state, start, and goal."""
    return (frozenset(board.obstacles), start, goal)


def clear_cache():
    """Clear the memoization cache (call on new game / obstacle change)."""
    _distance_cache.clear()


# ---------------------------------------------------------------------------
# BFS — Breadth-First Search
# ---------------------------------------------------------------------------
def bfs(board, start, goal):
    """
    Breadth-First Search on the grid.
    Returns (distance, nodes_expanded, time_ms).
    """
    t0 = time.perf_counter()

    cache_k = _cache_key(board, start, goal)
    if cache_k in _distance_cache:
        dist, nodes = _distance_cache[cache_k]
        elapsed = (time.perf_counter() - t0) * 1000
        return dist, nodes, elapsed

    from collections import deque
    queue = deque()
    queue.append((start, 0))
    visited = {start}
    nodes_expanded = 0

    while queue:
        current, dist = queue.popleft()
        nodes_expanded += 1

        if current == goal:
            elapsed = (time.perf_counter() - t0) * 1000
            _distance_cache[cache_k] = (dist, nodes_expanded)
            return dist, nodes_expanded, elapsed

        for neighbor in board.get_neighbors(current[0], current[1]):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append((neighbor, dist + 1))

    elapsed = (time.perf_counter() - t0) * 1000
    _distance_cache[cache_k] = (float('inf'), nodes_expanded)
    return float('inf'), nodes_expanded, elapsed


# ---------------------------------------------------------------------------
# DFS — Depth-First Search
# ---------------------------------------------------------------------------
def dfs(board, start, goal):
    """
    Depth-First Search on the grid.
    Returns (distance, nodes_expanded, time_ms).
    Note: DFS does NOT guarantee the shortest path.
    """
    t0 = time.perf_counter()

    cache_k = _cache_key(board, start, goal)
    if cache_k in _distance_cache:
        dist, nodes = _distance_cache[cache_k]
        elapsed = (time.perf_counter() - t0) * 1000
        return dist, nodes, elapsed

    stack = [(start, 0)]
    visited = {start}
    nodes_expanded = 0

    while stack:
        current, dist = stack.pop()
        nodes_expanded += 1

        if current == goal:
            elapsed = (time.perf_counter() - t0) * 1000
            _distance_cache[cache_k] = (dist, nodes_expanded)
            return dist, nodes_expanded, elapsed

        for neighbor in board.get_neighbors(current[0], current[1]):
            if neighbor not in visited:
                visited.add(neighbor)
                stack.append((neighbor, dist + 1))

    elapsed = (time.perf_counter() - t0) * 1000
    _distance_cache[cache_k] = (float('inf'), nodes_expanded)
    return float('inf'), nodes_expanded, elapsed


# ---------------------------------------------------------------------------
# UCS — Uniform Cost Search
# ---------------------------------------------------------------------------
def ucs(board, start, goal):
    """
    Uniform Cost Search on the grid (all edge weights = 1).
    Returns (distance, nodes_expanded, time_ms).
    """
    t0 = time.perf_counter()

    cache_k = _cache_key(board, start, goal)
    if cache_k in _distance_cache:
        dist, nodes = _distance_cache[cache_k]
        elapsed = (time.perf_counter() - t0) * 1000
        return dist, nodes, elapsed

    # (cost, counter, position) — counter for tie-breaking
    counter = 0
    heap = [(0, counter, start)]
    visited = {}
    nodes_expanded = 0

    while heap:
        cost, _, current = heapq.heappop(heap)
        if current in visited:
            continue
        visited[current] = cost
        nodes_expanded += 1

        if current == goal:
            elapsed = (time.perf_counter() - t0) * 1000
            _distance_cache[cache_k] = (cost, nodes_expanded)
            return cost, nodes_expanded, elapsed

        for neighbor in board.get_neighbors(current[0], current[1]):
            if neighbor not in visited:
                counter += 1
                heapq.heappush(heap, (cost + 1, counter, neighbor))

    elapsed = (time.perf_counter() - t0) * 1000
    _distance_cache[cache_k] = (float('inf'), nodes_expanded)
    return float('inf'), nodes_expanded, elapsed


# ---------------------------------------------------------------------------
# A* — A-Star Search with Manhattan Distance Heuristic
# ---------------------------------------------------------------------------
def _manhattan(a, b):
    """Manhattan distance heuristic."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def a_star(board, start, goal):
    """
    A* Search with Manhattan distance heuristic.
    Returns (distance, nodes_expanded, time_ms).
    """
    t0 = time.perf_counter()

    cache_k = _cache_key(board, start, goal)
    if cache_k in _distance_cache:
        dist, nodes = _distance_cache[cache_k]
        elapsed = (time.perf_counter() - t0) * 1000
        return dist, nodes, elapsed

    counter = 0
    h = _manhattan(start, goal)
    heap = [(h, 0, counter, start)]  # (f, g, counter, pos)
    visited = {}
    nodes_expanded = 0

    while heap:
        f, g, _, current = heapq.heappop(heap)
        if current in visited:
            continue
        visited[current] = g
        nodes_expanded += 1

        if current == goal:
            elapsed = (time.perf_counter() - t0) * 1000
            _distance_cache[cache_k] = (g, nodes_expanded)
            return g, nodes_expanded, elapsed

        for neighbor in board.get_neighbors(current[0], current[1]):
            if neighbor not in visited:
                ng = g + 1
                nf = ng + _manhattan(neighbor, goal)
                counter += 1
                heapq.heappush(heap, (nf, ng, counter, neighbor))

    elapsed = (time.perf_counter() - t0) * 1000
    _distance_cache[cache_k] = (float('inf'), nodes_expanded)
    return float('inf'), nodes_expanded, elapsed


# ---------------------------------------------------------------------------
# Algorithm registry — name → function
# ---------------------------------------------------------------------------
ALGORITHMS = {
    'A*': a_star,
    'BFS': bfs,
    'DFS': dfs,
    'UCS': ucs,
}


def get_algorithm(name):
    """Return the search function for a given algorithm name."""
    return ALGORITHMS[name]
