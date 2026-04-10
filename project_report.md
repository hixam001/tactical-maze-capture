# Tactical Maze Capture - Project Report Content

## 1. Problem Statement
Tactical Maze Capture is a turn-based grid game that demonstrates core artificial intelligence concepts including adversarial search, autonomous decision-making, and pathfinding algorithms. The game takes place on a 10x10 grid where a human-controlled Prey attempts to evade an AI-controlled Hunter.

The central challenge is designing an autonomous Hunter agent that can intelligently pursue the Prey through a maze of user-placeable obstacles. The Hunter must evaluate multiple possible future game states, anticipate the Prey's best escape moves, and select the optimal pursuit strategy — all computed in under one second per turn.

The project integrates multiple AI techniques: Minimax with Alpha-Beta pruning for adversarial decision-making, four pathfinding algorithms (A*, BFS, DFS, UCS) for distance evaluation, and external AI (Groq LLaMA 3.3 70B) for natural language move explanations. The system is presented through a Tkinter GUI with real-time metrics comparison panels.

## 2. System Architecture
The application follows a modular architecture with clear separation of concerns across seven core Python modules:
- **board.py**: Grid state management, obstacle handling, move validation, and board cloning
- **search.py**: BFS, DFS, UCS, and A* pathfinding with memoization cache
- **minimax.py**: Minimax with Alpha-Beta pruning and configurable evaluation function
- **agent.py**: High-level Agent class orchestrating move computation with metrics
- **ai_explainer.py**: Groq API integration with automatic fallback explanations
- **gui.py**: Complete Tkinter GUI with grid canvas, metrics panels, and event handling
- **main.py**: Application entry point

All game state is stored in an in-memory Python dictionary (knowledge base) containing the grid layout, positions, obstacle list, turn number, move history, and cumulative algorithm metrics. No external database is used.

### 2.1 Knowledge Base Structure
The knowledge base dictionary has three top-level keys: `game_state` (grid size, hunter/prey positions, obstacles, turn, winner, move history), `algorithm_metrics` (per-algorithm totals for nodes expanded and computation time), and `last_explanation` (most recent AI explanation). This structure provides a single source of truth for all game data.

## 3. Algorithms

### 3.1 Minimax with Alpha-Beta Pruning
The Hunter's decision-making uses the Minimax algorithm with Alpha-Beta pruning, a classical adversarial search technique. The algorithm explores a game tree of depth 2 (Hunter move → Prey response → Hunter move), considering all possible moves for both players at each level.

The evaluation function for any board state from the Hunter's perspective is: `eval(state) = -distance(Hunter, Prey)`, where distance is computed by the selected pathfinding algorithm. This means the Hunter maximizes (wants smaller distance) while the Prey minimizes (wants larger distance). Alpha-Beta pruning eliminates branches that cannot affect the final decision, significantly reducing computation time.

Terminal states are handled specially: if the Hunter captures the Prey, the score is +1000 (best for Hunter); if the Prey has no legal moves, Hunter wins; if Hunter has no legal moves, the current state is evaluated normally.

### 3.2 A* Search (Primary Pathfinder)
A* is the primary pathfinding algorithm used for the Hunter's evaluation function. It uses a priority queue ordered by `f(n) = g(n) + h(n)`, where `g(n)` is the actual cost from start to the current node and `h(n)` is the Manhattan distance heuristic to the goal. Manhattan distance (`|x1-x2| + |y1-y2|`) is admissible and consistent on a 4-connected grid, guaranteeing optimal shortest paths.

A* is both optimal and efficient — it expands fewer nodes than BFS or UCS by using the heuristic to guide search toward the goal, while still guaranteeing the shortest path. This makes it ideal as the primary algorithm for time-critical evaluation within the Minimax tree.

### 3.3 Breadth-First Search (BFS)
BFS explores the grid level by level using a FIFO queue, guaranteeing the shortest path on an unweighted grid. It expands all nodes at distance *d* before exploring nodes at distance *d+1*. While BFS always finds the optimal path, it typically expands more nodes than A* because it lacks heuristic guidance — it explores equally in all directions rather than prioritizing moves toward the goal.

### 3.4 Depth-First Search (DFS)
DFS explores the grid using a LIFO stack, diving as deep as possible along each branch before backtracking. Unlike BFS and A*, DFS does NOT guarantee the shortest path — it returns the first path found, which may be suboptimal. This is a critical distinction for comparison: while DFS may use less memory, the paths it finds can be significantly longer than optimal, leading to poor evaluation quality in the Minimax tree. DFS serves as a key comparison point against A* and BFS, demonstrating why algorithm choice matters in adversarial search contexts.

### 3.5 Uniform Cost Search (UCS)
UCS uses a priority queue ordered by path cost `g(n)`. On a uniform-cost grid (all edges cost 1), UCS behaves identically to BFS in terms of optimality but uses a heap-based priority queue instead of a simple FIFO queue. This demonstrates the general-purpose nature of UCS — it would handle variable edge costs correctly, making it more flexible than BFS in general pathfinding scenarios.

## 4. Agent Design
The Hunter agent is an autonomous AI entity that perceives the game state (board layout, positions, obstacles) and acts by selecting the optimal adjacent cell to move to. The agent's decision cycle follows a sense-think-act loop:
1. **Sense**: Read current board state including Hunter position, Prey position, and obstacles
2. **Think**: Run Minimax with Alpha-Beta pruning (depth 2) using pathfinding-based evaluation
3. **Act**: Move to the selected cell, update game state, and report metrics

The agent supports algorithm swapping at runtime — the user can switch between A*, BFS, DFS, or UCS as the primary pathfinder used in the evaluation function. Both the primary and a user-selected secondary algorithm run for every Hunter turn, enabling side-by-side performance comparison without affecting gameplay.

A memoization cache stores previously computed distances for identical board configurations, avoiding redundant pathfinding computations within the Minimax tree. The cache is keyed by `(frozenset(obstacles), start, goal)` and is cleared when obstacles change or a new game starts.

## 5. Algorithm Comparison

This project compares two classes of algorithms: Decision-Making Algorithms (for move selection) and Pathfinding Algorithms (for distance evaluation).

### 5.1 Decision-Making Algorithms

| Algorithm | Optimality | Time Complexity | Space Complexity | Nodes Evaluated |
|---|---|---|---|---|
| Standard Minimax | Optimal | O(b^d) | O(bd) | 100% of nodes at depth d |
| Minimax with Alpha-Beta Pruning | Optimal | Best: O(b^(d/2)), Worst: O(b^d) | O(bd) | Fraction of nodes, depends on move ordering |

**Key findings:** Alpha-Beta pruning is a pure optimization. It is mathematically guaranteed to return the exact same optimal move that standard Minimax would return at the same depth. By pruning branches that cannot possibly affect the final decision, it significantly reduces the number of evaluated nodes. This optimization is what enables the Hunter agent to search ahead effectively while strictly adhering to the sub-second decision time requirement.

### 5.2 Pathfinding Algorithms

The dual metrics panel in the GUI enables real-time comparison of pathfinding algorithms. The following table summarizes the theoretical and practical differences observed during gameplay on the 10x10 grid:

| Algorithm | Optimal? | Nodes Expanded (typ.) | Time (typ.) | Best For |
|---|---|---|---|---|
| A* | Yes | 19-40 | 0.05-0.2ms | Primary eval (fast + optimal) |
| BFS | Yes | 50-100 | 0.1-0.3ms | Baseline optimal comparison |
| DFS | No | 20-100 | 0.05-0.3ms | Comparison (suboptimal paths) |
| UCS | Yes | 50-100 | 0.1-0.3ms | General-purpose demonstration |

**Key findings:** A* consistently expands the fewest nodes due to its Manhattan distance heuristic, making it 2-3x more efficient than BFS/UCS on open grids. DFS, while sometimes fast, produces suboptimal distance estimates that degrade the quality of Minimax decisions — the Hunter may make poor moves when DFS is used as the evaluation pathfinder. BFS and UCS produce identical results on this uniform-cost grid but UCS has slightly higher overhead due to its priority queue operations.

The DFS comparison is particularly instructive: since DFS does not guarantee shortest paths, the evaluation function `eval(state) = -distance(Hunter, Prey)` becomes inaccurate. The Hunter may overestimate or underestimate distances, leading to suboptimal moves. This demonstrates why choosing the right pathfinding algorithm is critical in adversarial search applications.

## 6. GUI Design
The GUI is built with Python's Tkinter library and features a dark-themed, modern interface. The layout consists of:
- **Top row**: Control buttons (New Game, Toggle Obstacle Mode, Explain Last Move)
- **Center-left**: 10x10 grid canvas (500x500 px) with color-coded cells
- **Center-right**: Dual metrics panels with algorithm dropdown and Swap Primary button
- **Bottom**: Status bar with turn counter and scrollable AI explanation text box

Cell colors: White (empty), Grey (obstacle), Blue (Hunter/AI), Red (Prey/human). The grid supports obstacle placement in a toggle mode, adjacent-cell movement for the Prey, and automatic Hunter movement with real-time metrics display.

## 7. AI API Integration
The system integrates the Groq AI API to provide natural language explanations of the Hunter's strategic decisions. After each Hunter move, the user can click "Explain Last Move" to receive a 1-2 sentence analysis generated by the LLaMA 3.3 70B model.

### 7.1 API Integration Details
- **Endpoint**: https://api.groq.com/openai/v1/chat/completions
- **Model**: llama-3.3-70b-versatile (Groq free tier)
- **Authentication**: API key loaded from `.env` file via `python-dotenv`
- **Timeout**: 5 seconds per request
- **Temperature**: 0.5 for balanced creativity/consistency

### 7.2 Prompt Engineering
The prompt provides the AI model with complete game context: grid size, Hunter's previous and new positions, Prey's current position, obstacle locations, and the pathfinding algorithm used. The system message constrains responses to 1-2 sentences focused on strategic analysis (distance change, route blocking, positioning).

### 7.3 Fallback Mechanism
If the API call fails for any reason (missing key, timeout, network error, rate limit, or parsing error), a template-based fallback generates a descriptive explanation. This ensures the feature never crashes the application.

## 8. Conclusion
Tactical Maze Capture successfully demonstrates the integration of multiple AI concepts in a cohesive, interactive application. The Minimax algorithm with Alpha-Beta pruning provides intelligent, anticipatory decision-making for the Hunter agent. The four pathfinding algorithms (A*, BFS, DFS, UCS) enable real-time performance comparison, with A* proving most efficient as expected.

The comparison between A*, BFS, and DFS is particularly instructive: while A* and BFS both find optimal paths, A* does so with fewer node expansions. DFS, lacking optimality guarantees, demonstrates how suboptimal distance evaluation can degrade adversarial search quality — a valuable lesson in algorithm selection for AI systems.

The Groq AI API integration adds a novel explainability layer, making the Hunter's strategic reasoning accessible to non-technical users. The modular architecture, in-memory knowledge base, and responsive Tkinter GUI create a complete, self-contained demonstration of adversarial search, pathfinding, autonomous agents, and modern AI API integration.
