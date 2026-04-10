"""
gui.py — Tkinter GUI for Tactical Maze Capture.

Provides the complete game interface: grid canvas, metrics panels,
control buttons, algorithm selection, and explanation display.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading

from board import Board, GRID_SIZE, CELL_SIZE
from agent import Agent
from search import get_algorithm, clear_cache, ALGORITHMS
from ai_explainer import explain_move


# ---------------------------------------------------------------------------
# Color palette
# ---------------------------------------------------------------------------
COLORS = {
    'bg': '#1a1a2e',
    'panel_bg': '#16213e',
    'card_bg': '#0f3460',
    'accent': '#e94560',
    'accent2': '#533483',
    'text': '#eaeaea',
    'text_dim': '#a0a0b0',
    'grid_bg': '#f0f0f0',
    'grid_line': '#cccccc',
    'cell_empty': '#ffffff',
    'cell_obstacle': '#888888',
    'cell_hunter': '#2196F3',
    'cell_prey': '#F44336',
    'cell_hover': '#e0e0ff',
    'btn_primary': '#2196F3',
    'btn_danger': '#e94560',
    'btn_success': '#4caf50',
    'btn_text': '#ffffff',
    'metric_label': '#80cbc4',
    'metric_value': '#ffffff',
    'winner_hunter': '#4caf50',
    'winner_prey': '#e94560',
}

CANVAS_SIZE = GRID_SIZE * CELL_SIZE


class TacticalMazeCaptureGUI:
    """Main GUI application for Tactical Maze Capture."""

    def __init__(self, root):
        self.root = root
        self.root.title("Tactical Maze Capture")
        self.root.configure(bg=COLORS['bg'])
        self.root.resizable(False, False)

        # --- Game state ---
        self.board = Board()
        self.obstacle_mode = False
        self.game_active = True
        self.turn = 0
        self.primary_algorithm = 'A*'
        self.secondary_algorithm = 'BFS'

        # Agents for both algorithms
        self.primary_agent = Agent(self.primary_algorithm)
        self.secondary_agent = Agent(self.secondary_algorithm)

        # --- Knowledge base ---
        self.knowledge_base = {
            'game_state': {
                'grid_size': GRID_SIZE,
                'hunter_pos': self.board.hunter_pos,
                'prey_pos': self.board.prey_pos,
                'obstacles': [],
                'turn': 0,
                'winner': None,
                'move_history': [],
            },
            'algorithm_metrics': {
                'A*': {'total_nodes': 0, 'total_time': 0.0},
                'BFS': {'total_nodes': 0, 'total_time': 0.0},
                'DFS': {'total_nodes': 0, 'total_time': 0.0},
                'UCS': {'total_nodes': 0, 'total_time': 0.0},
            },
            'last_explanation': '',
        }

        # Metrics for display
        self.primary_metrics = {'distance': '-', 'nodes_expanded': '-', 'time_ms': '-'}
        self.secondary_metrics = {'distance': '-', 'nodes_expanded': '-', 'time_ms': '-'}

        # Last move info for explainer
        self.last_hunter_old_pos = None
        self.last_hunter_new_pos = None
        self.last_old_distance = None
        self.last_new_distance = None

        self._build_ui()
        self._draw_grid()
        self._update_status("Prey's Turn — Click an adjacent cell to move")

    # -----------------------------------------------------------------------
    # UI Construction
    # -----------------------------------------------------------------------
    def _build_ui(self):
        """Construct the complete UI layout."""
        # Main container
        main_frame = tk.Frame(self.root, bg=COLORS['bg'], padx=15, pady=15)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # --- Title ---
        title_label = tk.Label(
            main_frame, text="⚔ Tactical Maze Capture",
            font=("Segoe UI", 20, "bold"), fg=COLORS['accent'],
            bg=COLORS['bg']
        )
        title_label.pack(pady=(0, 10))

        # --- Top button bar ---
        btn_frame = tk.Frame(main_frame, bg=COLORS['bg'])
        btn_frame.pack(fill=tk.X, pady=(0, 10))

        self.btn_new_game = self._make_button(
            btn_frame, "🔄 New Game", self._new_game, COLORS['btn_primary']
        )
        self.btn_new_game.pack(side=tk.LEFT, padx=5)

        self.btn_obstacle = self._make_button(
            btn_frame, "🧱 Toggle Obstacle Mode", self._toggle_obstacle_mode,
            COLORS['accent2']
        )
        self.btn_obstacle.pack(side=tk.LEFT, padx=5)

        self.btn_explain = self._make_button(
            btn_frame, "🤖 Explain Last Move", self._explain_last_move,
            COLORS['btn_success']
        )
        self.btn_explain.pack(side=tk.LEFT, padx=5)
        self.btn_explain.config(state=tk.DISABLED)

        # --- Middle area: grid + metrics ---
        middle_frame = tk.Frame(main_frame, bg=COLORS['bg'])
        middle_frame.pack(fill=tk.BOTH, expand=True)

        # Grid canvas
        grid_frame = tk.Frame(middle_frame, bg=COLORS['panel_bg'],
                              bd=2, relief=tk.RIDGE)
        grid_frame.pack(side=tk.LEFT, padx=(0, 15))

        self.canvas = tk.Canvas(
            grid_frame, width=CANVAS_SIZE, height=CANVAS_SIZE,
            bg=COLORS['grid_bg'], highlightthickness=0
        )
        self.canvas.pack(padx=3, pady=3)
        self.canvas.bind("<Button-1>", self._on_canvas_click)
        self.canvas.bind("<Motion>", self._on_canvas_hover)

        # Right panel: metrics
        right_panel = tk.Frame(middle_frame, bg=COLORS['bg'])
        right_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # --- Primary algorithm metrics (left card) ---
        self.primary_card = self._build_metrics_card(
            right_panel, self.primary_algorithm, is_primary=True
        )

        # --- Secondary algorithm metrics (right card) ---
        self.secondary_card = self._build_secondary_card(right_panel)

        # --- Swap button ---
        self.btn_swap = self._make_button(
            right_panel, "🔀 Swap Primary", self._swap_primary, COLORS['accent']
        )
        self.btn_swap.pack(fill=tk.X, pady=(10, 0))

        # --- Legend ---
        legend_frame = tk.Frame(right_panel, bg=COLORS['panel_bg'], padx=10, pady=8)
        legend_frame.pack(fill=tk.X, pady=(10, 0))

        tk.Label(legend_frame, text="LEGEND", font=("Segoe UI", 9, "bold"),
                 fg=COLORS['text_dim'], bg=COLORS['panel_bg']).pack(anchor=tk.W)

        legend_items = [
            (COLORS['cell_hunter'], "● Hunter (AI)"),
            (COLORS['cell_prey'], "● Prey (You)"),
            (COLORS['cell_obstacle'], "● Obstacle"),
            (COLORS['cell_empty'], "● Empty"),
        ]
        for color, text in legend_items:
            row = tk.Frame(legend_frame, bg=COLORS['panel_bg'])
            row.pack(anchor=tk.W, pady=1)
            tk.Label(row, text="●", font=("Segoe UI", 12), fg=color,
                     bg=COLORS['panel_bg']).pack(side=tk.LEFT)
            tk.Label(row, text=f" {text.split('● ')[1]}", font=("Segoe UI", 9),
                     fg=COLORS['text'], bg=COLORS['panel_bg']).pack(side=tk.LEFT)

        # --- Bottom area: status + explanation ---
        bottom_frame = tk.Frame(main_frame, bg=COLORS['bg'])
        bottom_frame.pack(fill=tk.X, pady=(10, 0))

        # Status bar
        status_frame = tk.Frame(bottom_frame, bg=COLORS['panel_bg'],
                                padx=10, pady=8)
        status_frame.pack(fill=tk.X)

        self.status_label = tk.Label(
            status_frame, text="", font=("Segoe UI", 11),
            fg=COLORS['text'], bg=COLORS['panel_bg'], anchor=tk.W
        )
        self.status_label.pack(fill=tk.X)

        self.turn_label = tk.Label(
            status_frame, text="Turn: 0", font=("Segoe UI", 9),
            fg=COLORS['text_dim'], bg=COLORS['panel_bg'], anchor=tk.W
        )
        self.turn_label.pack(fill=tk.X)

        # Explanation box
        explain_frame = tk.LabelFrame(
            bottom_frame, text=" AI Explanation ",
            font=("Segoe UI", 10, "bold"),
            fg=COLORS['metric_label'], bg=COLORS['panel_bg'],
            padx=8, pady=5
        )
        explain_frame.pack(fill=tk.X, pady=(8, 0))

        self.explain_text = tk.Text(
            explain_frame, height=3, wrap=tk.WORD,
            font=("Segoe UI", 10), bg='#0a0a1a',
            fg=COLORS['text'], insertbackground=COLORS['text'],
            relief=tk.FLAT, padx=8, pady=5
        )
        self.explain_text.pack(fill=tk.X)
        self.explain_text.config(state=tk.DISABLED)

        scrollbar = ttk.Scrollbar(explain_frame, command=self.explain_text.yview)
        self.explain_text.config(yscrollcommand=scrollbar.set)

    def _make_button(self, parent, text, command, color):
        """Create a styled button."""
        btn = tk.Button(
            parent, text=text, command=command,
            font=("Segoe UI", 10, "bold"),
            fg=COLORS['btn_text'], bg=color,
            activebackground=color, activeforeground=COLORS['btn_text'],
            relief=tk.FLAT, padx=12, pady=6, cursor="hand2",
            bd=0
        )
        return btn

    def _build_metrics_card(self, parent, algorithm_name, is_primary=True):
        """Build a metrics display card."""
        title = f"{'★ ' if is_primary else ''}{algorithm_name} Metrics"

        card = tk.LabelFrame(
            parent, text=f" {title} ",
            font=("Segoe UI", 11, "bold"),
            fg=COLORS['metric_label'], bg=COLORS['card_bg'],
            padx=12, pady=8
        )
        card.pack(fill=tk.X, pady=(0, 8))

        labels = {}
        metrics = [
            ('distance', 'Distance'),
            ('nodes_expanded', 'Nodes Expanded'),
            ('time_ms', 'Time (ms)'),
        ]

        for key, display in metrics:
            row = tk.Frame(card, bg=COLORS['card_bg'])
            row.pack(fill=tk.X, pady=2)

            tk.Label(row, text=f"{display}:", font=("Segoe UI", 10),
                     fg=COLORS['text_dim'], bg=COLORS['card_bg']
                     ).pack(side=tk.LEFT)

            val_label = tk.Label(
                row, text="-", font=("Segoe UI", 10, "bold"),
                fg=COLORS['metric_value'], bg=COLORS['card_bg']
            )
            val_label.pack(side=tk.RIGHT)
            labels[key] = val_label

        if is_primary:
            self.primary_labels = labels
            self.primary_card_widget = card
        return card, labels

    def _build_secondary_card(self, parent):
        """Build the secondary algorithm card with dropdown."""
        card_frame = tk.Frame(parent, bg=COLORS['bg'])
        card_frame.pack(fill=tk.X, pady=(0, 0))

        # Dropdown for algorithm selection
        selector_frame = tk.Frame(card_frame, bg=COLORS['bg'])
        selector_frame.pack(fill=tk.X, pady=(0, 4))

        tk.Label(selector_frame, text="Compare with:",
                 font=("Segoe UI", 10), fg=COLORS['text_dim'],
                 bg=COLORS['bg']).pack(side=tk.LEFT)

        self.algo_var = tk.StringVar(value=self.secondary_algorithm)
        algo_options = ['BFS', 'DFS', 'UCS']
        self.algo_dropdown = ttk.Combobox(
            selector_frame, textvariable=self.algo_var,
            values=algo_options, state="readonly", width=10
        )
        self.algo_dropdown.pack(side=tk.LEFT, padx=8)
        self.algo_dropdown.bind("<<ComboboxSelected>>", self._on_algo_change)

        # Metrics card
        _, self.secondary_labels = self._build_metrics_card(
            card_frame, self.secondary_algorithm, is_primary=False
        )

        return card_frame

    # -----------------------------------------------------------------------
    # Grid Drawing
    # -----------------------------------------------------------------------
    def _draw_grid(self):
        """Redraw the entire grid."""
        self.canvas.delete("all")

        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                x1 = col * CELL_SIZE
                y1 = row * CELL_SIZE
                x2 = x1 + CELL_SIZE
                y2 = y1 + CELL_SIZE

                pos = (row, col)

                # Determine cell color
                if pos == self.board.hunter_pos:
                    color = COLORS['cell_hunter']
                elif pos == self.board.prey_pos:
                    color = COLORS['cell_prey']
                elif pos in self.board.obstacles:
                    color = COLORS['cell_obstacle']
                else:
                    color = COLORS['cell_empty']

                self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=color, outline=COLORS['grid_line'], width=1
                )

                # Draw icons on Hunter and Prey cells
                cx, cy = x1 + CELL_SIZE // 2, y1 + CELL_SIZE // 2
                if pos == self.board.hunter_pos:
                    self.canvas.create_text(
                        cx, cy, text="🔵", font=("Segoe UI", 18)
                    )
                elif pos == self.board.prey_pos:
                    self.canvas.create_text(
                        cx, cy, text="🔴", font=("Segoe UI", 18)
                    )
                elif pos in self.board.obstacles:
                    self.canvas.create_text(
                        cx, cy, text="🧱", font=("Segoe UI", 14)
                    )

    # -----------------------------------------------------------------------
    # Event Handlers
    # -----------------------------------------------------------------------
    def _on_canvas_click(self, event):
        """Handle click on the grid canvas."""
        col = event.x // CELL_SIZE
        row = event.y // CELL_SIZE

        if not self.board.is_valid_cell(row, col):
            return

        if self.obstacle_mode:
            self._handle_obstacle_toggle(row, col)
        elif self.game_active:
            self._handle_prey_move(row, col)

    def _on_canvas_hover(self, event):
        """Show hover cursor feedback."""
        if not self.game_active and not self.obstacle_mode:
            self.canvas.config(cursor="")
            return

        col = event.x // CELL_SIZE
        row = event.y // CELL_SIZE

        if not self.board.is_valid_cell(row, col):
            self.canvas.config(cursor="")
            return

        pos = (row, col)
        if self.obstacle_mode:
            if pos != self.board.hunter_pos and pos != self.board.prey_pos:
                self.canvas.config(cursor="hand2")
            else:
                self.canvas.config(cursor="X_cursor")
        else:
            # Check if it's a valid prey move
            valid = pos in self.board.get_valid_moves(self.board.prey_pos)
            if valid or pos == self.board.hunter_pos:
                self.canvas.config(cursor="hand2")
            else:
                self.canvas.config(cursor="")

    def _handle_obstacle_toggle(self, row, col):
        """Toggle obstacle at clicked cell."""
        success = self.board.toggle_obstacle(row, col)
        if success:
            clear_cache()  # Invalidate memoization since layout changed
            self._update_knowledge_base_obstacles()
            self._draw_grid()

    def _handle_prey_move(self, row, col):
        """Handle Prey movement and subsequent Hunter turn."""
        new_pos = (row, col)
        prey_old_pos = self.board.prey_pos

        result = self.board.move_prey(new_pos)

        if result == 'invalid':
            return

        self.turn += 1
        self._update_knowledge_base_move('Prey', prey_old_pos, new_pos)

        if result == 'captured':
            # Prey walked into Hunter — Prey loses
            self._end_game("Hunter")
            return

        self._draw_grid()
        self._update_status("Hunter is thinking...")
        self.root.update()

        # Hunter's turn
        self._execute_hunter_turn()

    def _execute_hunter_turn(self):
        """Run the Hunter's AI turn with both algorithms."""
        hunter_old_pos = self.board.hunter_pos

        # Compute distance before move
        algo_fn = get_algorithm(self.primary_algorithm)
        old_dist, _, _ = algo_fn(self.board, self.board.hunter_pos, self.board.prey_pos)

        # --- Primary algorithm ---
        self.primary_agent.algorithm_name = self.primary_algorithm
        primary_move, primary_metrics = self.primary_agent.get_best_move(self.board)

        # --- Secondary algorithm ---
        self.secondary_agent.algorithm_name = self.secondary_algorithm
        secondary_move, secondary_metrics = self.secondary_agent.get_best_move(self.board)

        # Apply the primary algorithm's move
        if primary_move:
            result = self.board.move_hunter(primary_move)

            self.turn += 1
            self._update_knowledge_base_move('Hunter', hunter_old_pos, primary_move)

            # Compute distance after move
            new_dist, _, _ = algo_fn(
                self.board, self.board.hunter_pos, self.board.prey_pos
            )

            # Store for explainer
            self.last_hunter_old_pos = hunter_old_pos
            self.last_hunter_new_pos = primary_move
            self.last_old_distance = old_dist
            self.last_new_distance = new_dist

            # Update metrics
            self._update_metrics_display(primary_metrics, secondary_metrics)
            self._update_cumulative_metrics(
                self.primary_algorithm, primary_metrics
            )
            self._update_cumulative_metrics(
                self.secondary_algorithm, secondary_metrics
            )

            self._draw_grid()
            self.btn_explain.config(state=tk.NORMAL)

            if result == 'captured':
                self._end_game("Hunter")
                return

            # Check if Prey has any moves
            prey_moves = self.board.get_valid_moves(self.board.prey_pos)
            if not prey_moves:
                self._end_game("Hunter")
                return

            self._update_status("Prey's Turn — Click an adjacent cell to move")
        else:
            # Hunter has no valid moves — rare edge case
            self._update_status("Hunter has no moves! Prey's turn.")

    def _update_metrics_display(self, primary, secondary):
        """Update the metrics panel labels."""
        for key in ['distance', 'nodes_expanded', 'time_ms']:
            val = primary.get(key, '-')
            if isinstance(val, float):
                val = f"{val:.2f}"
            elif val == float('inf'):
                val = "∞"
            self.primary_labels[key].config(text=str(val))

        for key in ['distance', 'nodes_expanded', 'time_ms']:
            val = secondary.get(key, '-')
            if isinstance(val, float):
                val = f"{val:.2f}"
            elif val == float('inf'):
                val = "∞"
            self.secondary_labels[key].config(text=str(val))

    # -----------------------------------------------------------------------
    # Knowledge Base
    # -----------------------------------------------------------------------
    def _update_knowledge_base_move(self, entity, old_pos, new_pos):
        """Update the knowledge base with a move."""
        gs = self.knowledge_base['game_state']
        gs['hunter_pos'] = self.board.hunter_pos
        gs['prey_pos'] = self.board.prey_pos
        gs['turn'] = self.turn
        gs['move_history'].append((self.turn, entity, old_pos, new_pos))

    def _update_knowledge_base_obstacles(self):
        """Sync obstacle list in knowledge base."""
        self.knowledge_base['game_state']['obstacles'] = list(self.board.obstacles)

    def _update_cumulative_metrics(self, algo_name, metrics):
        """Update cumulative algorithm metrics in the knowledge base."""
        am = self.knowledge_base['algorithm_metrics']
        if algo_name in am:
            am[algo_name]['total_nodes'] += metrics.get('nodes_expanded', 0)
            am[algo_name]['total_time'] += metrics.get('time_ms', 0)

    # -----------------------------------------------------------------------
    # Actions
    # -----------------------------------------------------------------------
    def _new_game(self):
        """Reset everything for a new game."""
        self.board.reset()
        clear_cache()
        self.game_active = True
        self.obstacle_mode = False
        self.turn = 0

        self.knowledge_base['game_state'] = {
            'grid_size': GRID_SIZE,
            'hunter_pos': self.board.hunter_pos,
            'prey_pos': self.board.prey_pos,
            'obstacles': [],
            'turn': 0,
            'winner': None,
            'move_history': [],
        }
        for k in self.knowledge_base['algorithm_metrics']:
            self.knowledge_base['algorithm_metrics'][k] = {
                'total_nodes': 0, 'total_time': 0.0
            }
        self.knowledge_base['last_explanation'] = ''

        self.last_hunter_old_pos = None
        self.last_hunter_new_pos = None
        self.last_old_distance = None
        self.last_new_distance = None

        # Reset metrics display
        for key in ['distance', 'nodes_expanded', 'time_ms']:
            self.primary_labels[key].config(text="-")
            self.secondary_labels[key].config(text="-")

        self.btn_explain.config(state=tk.DISABLED)
        self.btn_obstacle.config(
            text="🧱 Toggle Obstacle Mode", bg=COLORS['accent2']
        )

        self._clear_explanation()
        self._draw_grid()
        self._update_status("Prey's Turn — Click an adjacent cell to move")

    def _toggle_obstacle_mode(self):
        """Toggle obstacle placement mode on/off."""
        self.obstacle_mode = not self.obstacle_mode
        if self.obstacle_mode:
            self.btn_obstacle.config(
                text="🧱 Obstacle Mode: ON", bg=COLORS['btn_danger']
            )
            self._update_status(
                "Obstacle Mode ON — Click empty cells to place/remove obstacles"
            )
        else:
            self.btn_obstacle.config(
                text="🧱 Toggle Obstacle Mode", bg=COLORS['accent2']
            )
            self._update_status("Prey's Turn — Click an adjacent cell to move")

    def _swap_primary(self):
        """Swap primary and secondary algorithms."""
        self.primary_algorithm, self.secondary_algorithm = (
            self.secondary_algorithm, self.primary_algorithm
        )

        # Update agents
        self.primary_agent.algorithm_name = self.primary_algorithm
        self.secondary_agent.algorithm_name = self.secondary_algorithm

        # Update card titles
        self.primary_card_widget.config(
            text=f" ★ {self.primary_algorithm} Metrics "
        )

        # Update dropdown to exclude current primary
        all_algos = ['A*', 'BFS', 'DFS', 'UCS']
        available = [a for a in all_algos if a != self.primary_algorithm]
        self.algo_dropdown.config(values=available)
        self.algo_var.set(self.secondary_algorithm)

        self._update_status(
            f"Primary algorithm swapped to {self.primary_algorithm}"
        )

    def _on_algo_change(self, event=None):
        """Handle secondary algorithm dropdown change."""
        new_algo = self.algo_var.get()
        if new_algo and new_algo != self.primary_algorithm:
            self.secondary_algorithm = new_algo
            self.secondary_agent.algorithm_name = new_algo

    def _explain_last_move(self):
        """Request AI explanation for the Hunter's last move."""
        if self.last_hunter_old_pos is None:
            return

        self.btn_explain.config(state=tk.DISABLED, text="🤖 Thinking...")
        self.root.update()

        def _call_api():
            explanation = explain_move(
                old_pos=self.last_hunter_old_pos,
                new_pos=self.last_hunter_new_pos,
                prey_pos=self.board.prey_pos,
                obstacles=list(self.board.obstacles),
                algorithm_name=self.primary_algorithm,
                old_distance=self.last_old_distance,
                new_distance=self.last_new_distance,
            )
            self.knowledge_base['last_explanation'] = explanation
            self.root.after(0, lambda: self._show_explanation(explanation))

        thread = threading.Thread(target=_call_api, daemon=True)
        thread.start()

    def _show_explanation(self, text):
        """Display explanation in the text box."""
        self.explain_text.config(state=tk.NORMAL)
        self.explain_text.delete("1.0", tk.END)
        self.explain_text.insert(tk.END, text)
        self.explain_text.config(state=tk.DISABLED)
        self.btn_explain.config(state=tk.NORMAL, text="🤖 Explain Last Move")

    def _clear_explanation(self):
        """Clear the explanation text box."""
        self.explain_text.config(state=tk.NORMAL)
        self.explain_text.delete("1.0", tk.END)
        self.explain_text.config(state=tk.DISABLED)

    # -----------------------------------------------------------------------
    # Game Flow
    # -----------------------------------------------------------------------
    def _end_game(self, winner):
        """Handle game-over state."""
        self.game_active = False
        self.knowledge_base['game_state']['winner'] = winner
        self._draw_grid()

        if winner == "Hunter":
            color = COLORS['winner_hunter']
            msg = "🏆 Hunter Wins! The prey has been captured!"
        elif winner == "Prey":
            color = COLORS['winner_prey']
            msg = "🏆 Prey Wins! You escaped the hunter!"
        else:
            msg = "🤝 Draw! No more valid moves."
            color = COLORS['text']

        self.status_label.config(text=msg, fg=color)
        messagebox.showinfo("Game Over", msg)

    def _update_status(self, text):
        """Update the status bar text."""
        self.status_label.config(text=text, fg=COLORS['text'])
        self.turn_label.config(text=f"Turn: {self.turn}")


def run_app():
    """Create and run the Tkinter application."""
    root = tk.Tk()
    app = TacticalMazeCaptureGUI(root)
    root.mainloop()
