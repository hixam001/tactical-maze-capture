"""Test script for all modules."""
import sys
import time
import math

print("Starting tests...", flush=True)

# Test 1: Board
print("\n=== Board Tests ===", flush=True)
from board import Board, GRID_SIZE
b = Board()
print(f"Hunter: {b.hunter_pos}, Prey: {b.prey_pos}", flush=True)
assert b.hunter_pos == (0, 0), "Hunter should start at (0,0)"
assert b.prey_pos == (9, 9), "Prey should start at (9,9)"
assert b.is_valid_cell(0, 0), "(0,0) should be valid"
assert not b.is_valid_cell(-1, 0), "(-1,0) should be invalid"
neighbors = b.get_neighbors(0, 0)
print(f"Neighbors of (0,0): {neighbors}", flush=True)
assert (1, 0) in neighbors and (0, 1) in neighbors
b.toggle_obstacle(5, 5)
assert (5, 5) in b.obstacles
b.toggle_obstacle(5, 5)
assert (5, 5) not in b.obstacles
b2 = b.clone()
b2.hunter_pos = (1, 1)
assert b.hunter_pos == (0, 0), "Clone should be independent"
print("Board: PASS", flush=True)

# Test 2: Search
print("\n=== Search Tests ===", flush=True)
from search import bfs, dfs, ucs, a_star, ALGORITHMS, clear_cache
clear_cache()
for name, func in ALGORITHMS.items():
    dist, nodes, ms = func(b, b.hunter_pos, b.prey_pos)
    print(f"  {name}: dist={dist}, nodes={nodes}, time={ms:.3f}ms", flush=True)

dist_a, _, _ = a_star(b, (0,0), (9,9))
assert dist_a == 18, f"A* distance should be 18, got {dist_a}"
print("Search: PASS", flush=True)

# Test 3: Minimax
print("\n=== Minimax Test ===", flush=True)
from minimax import minimax_alpha_beta, evaluate
clear_cache()
t0 = time.perf_counter()
score, move = minimax_alpha_beta(b, 2, -math.inf, math.inf, True, 'A*')
elapsed = (time.perf_counter() - t0) * 1000
print(f"Score: {score}, Move: {move}, Time: {elapsed:.2f}ms", flush=True)
assert move is not None, "Minimax should return a move"
print("Minimax: PASS", flush=True)

# Test 4: Agent
print("\n=== Agent Test ===", flush=True)
from agent import Agent
clear_cache()
agent = Agent('A*')
move, metrics = agent.get_best_move(b)
print(f"Move: {move}, Metrics: {metrics}", flush=True)
assert move is not None, "Agent should return a move"
print("Agent: PASS", flush=True)

# Test 5: Performance with obstacles
print("\n=== Performance Test ===", flush=True)
clear_cache()
for i in range(8):
    b.toggle_obstacle(4, i)
t0 = time.perf_counter()
move, metrics = agent.get_best_move(b)
elapsed = (time.perf_counter() - t0) * 1000
print(f"With obstacles - Move: {move}, Time: {elapsed:.2f}ms", flush=True)
assert elapsed < 1000, f"Too slow: {elapsed:.2f}ms"
print(f"Performance (<1s): PASS ({elapsed:.2f}ms)", flush=True)

print("\n✓ ALL TESTS PASSED", flush=True)
