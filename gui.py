import tkinter as tk
from tkinter import messagebox, ttk
import copy
import time
import threading

# --- Make sure Expectiminimax is imported from your game module ---
from game import (
    Node,
    Minimax,
    Minimax_Alpha_beta,
    Expectiminimax,  
    ROW,
    COL,
    EMPTY,
    MIN_HUMAN,
    MAX_COMPUTER,
    print_tree,
)

# --- Modern UI Dimensions & Colors ---
CELL_SIZE = 85
PADDING = 20
CHIP_MARGIN = 8

# Base Tree Dimensions (will scale with zoom)
TREE_NODE_WIDTH = 55
TREE_NODE_HEIGHT = 45
TREE_LAYER_HEIGHT = 110

# Color Palette (Flat & Modern)
BG_MAIN = "#ecf0f1"         
BG_TAB = "#ffffff"          
BG_BOARD = "#2980b9"        
COLOR_EMPTY = "#bdc3c7"     
COLOR_HUMAN = "#e74c3c"     
COLOR_COMPUTER = "#f1c40f"  
TEXT_PRIMARY = "#2c3e50"    
LINE_COLOR = "#95a5a6"


class Connect4GUI:
    def __init__(self):
        self.mode_window = tk.Tk()
        self.mode_window.title("Connect 4: AI Setup")
        self.mode_window.geometry("450x400")
        self.mode_window.configure(bg=BG_MAIN)
        self.mode_window.resizable(False, False)

        self.style = ttk.Style()
        if 'clam' in self.style.theme_names():
            self.style.theme_use('clam')

        self.mode = None
        self.depth = None
        self.curr_node = None
        self.algorithm = None
        self.root_node_cache = None
        self.zoom_factor = 1.0  # Track the current zoom level

        self.create_mode_window()
        self.mode_window.mainloop()

    def create_mode_window(self):
        self.style.configure("TLabel", background=BG_MAIN, foreground=TEXT_PRIMARY)
        self.style.configure("TRadiobutton", background=BG_MAIN, font=("Segoe UI", 12))
        self.style.configure("TButton", font=("Segoe UI", 12, "bold"), padding=8)

        title_lbl = ttk.Label(self.mode_window, text="Connect 4 AI", font=("Segoe UI", 24, "bold"), foreground=BG_BOARD)
        title_lbl.pack(pady=(25, 10))

        ttk.Label(self.mode_window, text="Select Algorithm:", font=("Segoe UI", 12, "bold")).pack(pady=(10, 5))

        self.mode_var = tk.IntVar(value=1)
        ttk.Radiobutton(self.mode_window, text="1. Minimax", variable=self.mode_var, value=1).pack(anchor="w", padx=130)
        ttk.Radiobutton(self.mode_window, text="2. Alpha-Beta Pruning", variable=self.mode_var, value=2).pack(anchor="w", padx=130)
        ttk.Radiobutton(self.mode_window, text="3. Expectiminimax", variable=self.mode_var, value=3).pack(anchor="w", padx=130)

        ttk.Label(self.mode_window, text="Search Depth (K):", font=("Segoe UI", 12, "bold")).pack(pady=(25, 5))

        self.depth_entry = ttk.Entry(self.mode_window, font=("Segoe UI", 14), justify="center", width=8)
        self.depth_entry.insert(0, "3")
        self.depth_entry.pack(pady=5)

        ttk.Button(self.mode_window, text="Launch Game", command=self.start_game, cursor="hand2").pack(pady=25)

    def start_game(self):
        try:
            self.depth = int(self.depth_entry.get())
            if self.depth < 1 or self.depth > 9:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Input", "Depth must be an integer between 1 and 9.")
            return

        self.mode = self.mode_var.get()
        if self.mode == 1:
            self.algorithm = Minimax.Decision
        elif self.mode == 2:
            self.algorithm = Minimax_Alpha_beta.Decision
        elif self.mode == 3:
            self.algorithm = Expectiminimax.Decision 
        else:
            messagebox.showerror("Error", "Choose a valid algorithm.")
            return

        self.mode_window.destroy()
        self.build_main_window()

    def build_main_window(self):
        self.root = tk.Tk()
        self.root.title("Connect 4 vs AI")
        self.root.geometry("1100x850")
        self.root.configure(bg=BG_MAIN)

        self.curr_node = Node([[EMPTY] * COL for _ in range(ROW)], MAX_COMPUTER, 0, None)

        self.status_frame = tk.Frame(self.root, bg=BG_MAIN)
        self.status_frame.pack(fill=tk.X, pady=15, padx=20)
        
        self.turn_indicator = tk.Canvas(self.status_frame, width=30, height=30, bg=BG_MAIN, highlightthickness=0)
        self.turn_indicator.pack(side=tk.LEFT, padx=(0, 10))
        
        self.status_label = tk.Label(self.status_frame, text="Your turn", font=("Segoe UI", 18, "bold"), bg=BG_MAIN, fg=TEXT_PRIMARY)
        self.status_label.pack(side=tk.LEFT)

        self.time_var = tk.StringVar(value="AI Time: -- ms")
        time_label = tk.Label(self.status_frame, textvariable=self.time_var, font=("Segoe UI", 12, "italic"), bg=BG_MAIN, fg="#7f8c8d")
        time_label.pack(side=tk.RIGHT)

        self.style.configure("TNotebook.Tab", font=("Segoe UI", 12, "bold"), padding=[20, 8])
        self.style.configure("TNotebook", background=BG_MAIN, borderwidth=0)
        
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))

        # --- Tab 1: Game Board ---
        self.tab_game = tk.Frame(self.notebook, bg=BG_TAB)
        self.notebook.add(self.tab_game, text=" 🎮 Game Board ")

        board_w = COL * CELL_SIZE + PADDING * 2
        board_h = ROW * CELL_SIZE + PADDING * 2
        self.canvas = tk.Canvas(self.tab_game, width=board_w, height=board_h, bg=BG_TAB, highlightthickness=0, cursor="hand2")
        self.canvas.pack(pady=40)  
        self.canvas.bind("<Button-1>", self.on_click)

        # --- Tab 2: AI Search Tree ---
        self.tab_tree = tk.Frame(self.notebook, bg=BG_TAB)
        self.notebook.add(self.tab_tree, text=" 🌳 AI Search Tree ")
        
        # Grid layout for the Tree Tab (fixes scrollbar issues)
        self.tab_tree.rowconfigure(1, weight=1)
        self.tab_tree.columnconfigure(0, weight=1)

        # Zoom Toolbar
        toolbar = tk.Frame(self.tab_tree, bg=BG_TAB)
        toolbar.grid(row=0, column=0, sticky="ew", padx=10, pady=5)
        ttk.Button(toolbar, text="Zoom In (+)", command=self.zoom_in_btn).pack(side=tk.LEFT, padx=5)
        ttk.Button(toolbar, text="Zoom Out (-)", command=self.zoom_out_btn).pack(side=tk.LEFT, padx=5)
        ttk.Button(toolbar, text="Reset View", command=self.reset_zoom).pack(side=tk.LEFT, padx=5)
        ttk.Label(toolbar, text="💡 Tip: Ctrl+Scroll to zoom, Right-Click to drag/pan", background=BG_TAB, foreground="#7f8c8d").pack(side=tk.RIGHT, padx=10)

        # Canvas and Scrollbars
        self.tree_canvas = tk.Canvas(self.tab_tree, bg=BG_TAB, highlightthickness=0)
        self.tree_canvas.grid(row=1, column=0, sticky="nsew")

        self.tree_scroll_y = ttk.Scrollbar(self.tab_tree, orient="vertical", command=self.tree_canvas.yview)
        self.tree_scroll_y.grid(row=1, column=1, sticky="ns")

        self.tree_scroll_x = ttk.Scrollbar(self.tab_tree, orient="horizontal", command=self.tree_canvas.xview)
        self.tree_scroll_x.grid(row=2, column=0, sticky="ew")
        
        self.tree_canvas.configure(yscrollcommand=self.tree_scroll_y.set, xscrollcommand=self.tree_scroll_x.set)

        # Bindings for Mouse Zoom and Pan
        self.tree_canvas.bind("<Control-MouseWheel>", self.on_mousewheel_zoom) # Windows
        self.tree_canvas.bind("<Control-Button-4>", self.on_mousewheel_zoom)     # Linux 
        self.tree_canvas.bind("<Control-Button-5>", self.on_mousewheel_zoom)     # Linux

        # Drag to pan (Right Click / Middle Click)
        self.tree_canvas.bind("<ButtonPress-3>", self.start_pan)
        self.tree_canvas.bind("<B3-Motion>", self.do_pan)
        self.tree_canvas.bind("<ButtonPress-2>", self.start_pan)
        self.tree_canvas.bind("<B2-Motion>", self.do_pan)

        self.create_tooltip()
        self.update_turn_indicator()
        self.draw_board()

        if self.curr_node.player == MAX_COMPUTER:
            self.computer_move()

        self.root.mainloop()

    # --- Zoom & Pan Controls ---
    def start_pan(self, event):
        self.tree_canvas.scan_mark(event.x, event.y)

    def do_pan(self, event):
        self.tree_canvas.scan_dragto(event.x, event.y, gain=1)

    def zoom_in_btn(self):
        self.zoom_factor = min(3.0, self.zoom_factor * 1.2)
        self.redraw_tree(center_on_root=False)

    def zoom_out_btn(self):
        self.zoom_factor = max(0.3, self.zoom_factor / 1.2)
        self.redraw_tree(center_on_root=False)

    def reset_zoom(self):
        self.zoom_factor = 1.0
        self.redraw_tree(center_on_root=True)

    def on_mousewheel_zoom(self, event):
        if getattr(event, 'num', 0) == 4 or getattr(event, 'delta', 0) > 0:
            self.zoom_factor = min(3.0, self.zoom_factor * 1.1)
        elif getattr(event, 'num', 0) == 5 or getattr(event, 'delta', 0) < 0:
            self.zoom_factor = max(0.3, self.zoom_factor / 1.1)
        self.redraw_tree(center_on_root=False)

    def redraw_tree(self, center_on_root=False):
        """ Clears the canvas and mathematically redraws it at the new zoom scale """
        if not self.root_node_cache:
            return

        self.tree_canvas.delete("all")
        
        # Base spacing scales with the depth and zoom factor
        base_x_spacing = max(1500, 200 * (3 ** min(self.depth - 1, 4)))
        zoomed_x_spacing = base_x_spacing * self.zoom_factor
        
        self.draw_tree(self.root_node_cache, x=zoomed_x_spacing//2, y=50 * self.zoom_factor, x_spacing=zoomed_x_spacing, current_visual_depth=0)

        # Update scroll region accurately
        bbox = self.tree_canvas.bbox("all")
        if bbox:
            pad = int(100 * self.zoom_factor)
            self.tree_canvas.configure(scrollregion=(bbox[0]-pad, bbox[1]-pad, bbox[2]+pad, bbox[3]+pad))

            if center_on_root:
                # Snap the scrollbar perfectly to the root node
                root_center_x = zoomed_x_spacing // 2
                canvas_width = self.tree_canvas.winfo_width()
                if canvas_width > 1:
                    scroll_x = (root_center_x - (canvas_width / 2)) / (bbox[2] - bbox[0])
                    self.tree_canvas.xview_moveto(max(0.0, scroll_x))

    # --- Tooltips ---
    def create_tooltip(self):
        self.tooltip = tk.Label(self.root, text="", bg="#2c3e50", fg="white", font=("Segoe UI", 10), relief=tk.FLAT, padx=10, pady=6)
        self.tooltip.place_forget()

    def show_tooltip(self, node, event):
        parent_move = getattr(node, "parent_move_col", "Root")
        parent_move = parent_move if parent_move is not None else "Root"
        
        if getattr(node, "is_chance", False) or node.player == "CHANCE":
            player = "Environment (Chance)"
        else:
            player = "AI (Max)" if node.player == MAX_COMPUTER else "Human (Min)"
            
        best_move = getattr(node, "best_child", None)
        chosen_child = best_move.parent_move_col if best_move else "None"
        score_val = f"{node.score:.2f}" if getattr(node, "score", None) is not None else "N/A"

        text = (
            f"Player: {player}\n"
            f"Move Played: Col {parent_move}\n"
            f"Best Path: Col {chosen_child}\n"
            f"Score: {score_val}"
        )
        self.tooltip.config(text=text)
        x = self.root.winfo_pointerx() - self.root.winfo_rootx() + 15
        y = self.root.winfo_pointery() - self.root.winfo_rooty() + 15
        self.tooltip.place(x=x, y=y)

    def hide_tooltip(self, event=None):
        self.tooltip.place_forget()

    # --- Game Logic & Flow ---
    def update_turn_indicator(self):
        self.turn_indicator.delete("all")
        color = COLOR_COMPUTER if self.curr_node.player == MAX_COMPUTER else COLOR_HUMAN
        self.turn_indicator.create_oval(2, 2, 28, 28, fill=color, outline=TEXT_PRIMARY, width=2)

    def draw_board(self):
        self.canvas.delete("all")
        w = COL * CELL_SIZE + PADDING * 2
        h = ROW * CELL_SIZE + PADDING * 2
        self.canvas.create_rectangle(0, 0, w, h, fill=BG_BOARD, outline=BG_BOARD, width=0, tags="board")

        for r in range(ROW):
            for c in range(COL):
                x1 = c * CELL_SIZE + PADDING
                y1 = r * CELL_SIZE + PADDING
                x2 = x1 + CELL_SIZE
                y2 = y1 + CELL_SIZE
                v = self.curr_node.board_state[r][c]

                color = COLOR_EMPTY if v == EMPTY else (COLOR_HUMAN if v == MIN_HUMAN else COLOR_COMPUTER)

                self.canvas.create_oval(x1 + CHIP_MARGIN, y1 + CHIP_MARGIN + 4, x2 - CHIP_MARGIN, y2 - CHIP_MARGIN + 4, fill="#1f618d", outline="")
                self.canvas.create_oval(x1 + CHIP_MARGIN, y1 + CHIP_MARGIN, x2 - CHIP_MARGIN, y2 - CHIP_MARGIN, fill=color, outline="#1a5276", width=2)

    def on_click(self, event):
        if self.curr_node.player != MIN_HUMAN:
            return

        col = (event.x - PADDING) // CELL_SIZE
        if col < 0 or col >= COL:
            return

        row = self.curr_node.get_empty_row(col)
        if row is None:
            messagebox.showwarning("Column Full", "Choose another column.")
            return

        new_board = copy.deepcopy(self.curr_node.board_state)
        new_board[row][col] = MIN_HUMAN

        self.curr_node = Node(new_board, MAX_COMPUTER, 0, None)
        self.draw_board()
        self.update_turn_indicator()

        if self.curr_node.is_board_full():
            self.end_game()
            return

        self.computer_move()

    def computer_move(self):
        if self.curr_node.player != MAX_COMPUTER:
            return

        self.status_label.config(text="AI is calculating...")
        self.update_turn_indicator()
        threading.Thread(target=self._ai_worker, daemon=True).start()

    def _ai_worker(self):
        try:
            self.root_node_cache = self.curr_node
            t0 = time.perf_counter()
            next_node = self.algorithm(self.curr_node, self.depth)
            elapsed_ms = (time.perf_counter() - t0) * 1000

            self.root.after(0, self._apply_ai_move, next_node, elapsed_ms)
        except Exception as e:
            import traceback
            traceback.print_exc()
            self.root.after(0, lambda: messagebox.showerror("AI Thread Error", f"Algorithm crashed:\n{e}"))
            self.root.after(0, lambda: self.status_label.config(text="AI Error. Check Terminal."))

    def _apply_ai_move(self, next_node, elapsed_ms):
        try:
            self.time_var.set(f"AI Time: {elapsed_ms:.2f} ms")
            
            if self.depth <= 4:
                print_tree(self.root_node_cache, K=self.depth)

            if next_node is None:
                self.end_game()
                return

            self.curr_node = next_node
            self.draw_board()
            
            # Use our new zoom-aware rendering
            self.zoom_factor = 1.0 
            self.redraw_tree(center_on_root=True)

            if self.curr_node.is_board_full():
                self.end_game()
                return

            self.status_label.config(text="Your turn")
            self.update_turn_indicator()
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            messagebox.showerror("UI Drawing Error", f"Failed to draw the tree:\n{e}")

    # --- Tree Drawing Logistics ---
    def draw_tree(self, node, x, y, x_spacing, current_visual_depth=0):
        # Scale attributes dynamically based on current zoom
        node_w = TREE_NODE_WIDTH * self.zoom_factor
        node_h = TREE_NODE_HEIGHT * self.zoom_factor
        layer_h = TREE_LAYER_HEIGHT * self.zoom_factor
        font_size = max(5, int(9 * self.zoom_factor))
        outline_w = max(1, int(2 * self.zoom_factor))

        if not hasattr(node, "expanded"):
            node.expanded = True if current_visual_depth < 2 else False 

        if getattr(node, "score", None) is None:
            return

        valid_children = []
        if node.expanded and hasattr(node, "children") and node.children:
            valid_children = [c for c in node.children if getattr(c, 'score', None) is not None]

        child_positions = []
        if valid_children:
            n = len(valid_children)
            step = x_spacing / n
            start_x = x - (x_spacing / 2) + (step / 2)
            child_y = y + layer_h

            for i, child in enumerate(valid_children):
                child_x = start_x + i * step
                child_positions.append((child, child_x, child_y, step))

                is_best = hasattr(node, "best_child") and node.best_child == child
                line_color = COLOR_COMPUTER if is_best and node.player == MAX_COMPUTER else (COLOR_HUMAN if is_best else LINE_COLOR)
                line_width = max(1, int((3 if is_best else 1) * self.zoom_factor))
                
                start_line_y = y + node_h 
                self.tree_canvas.create_line(x, start_line_y, child_x, child_y, arrow=tk.LAST, width=line_width, fill=line_color)

        for child, cx, cy, step in child_positions:
            self.draw_tree(child, cx, cy, step * 0.95, current_visual_depth + 1)

        node_text = f"{node.score:.1f}"
        
        # --- CHANCE NODE (Circle) ---
        if getattr(node, "is_chance", False) or node.player == "CHANCE":
            color = "#2ecc71" 
            shape = self.tree_canvas.create_oval(
                x - node_w / 2, y,
                x + node_w / 2, y + node_h,
                fill=color, outline=TEXT_PRIMARY, width=outline_w
            )
            text_y = y + node_h / 2

        # --- MAX NODE (Triangle UP) ---
        elif node.player == MAX_COMPUTER:
            color = COLOR_COMPUTER
            points = [
                x, y,
                x - node_w / 2, y + node_h,
                x + node_w / 2, y + node_h
            ]
            shape = self.tree_canvas.create_polygon(points, fill=color, outline=TEXT_PRIMARY, width=outline_w)
            text_y = y + node_h / 1.5

        # --- MIN NODE (Triangle DOWN) ---
        else:
            color = COLOR_HUMAN
            points = [
                x, y + node_h,
                x - node_w / 2, y,
                x + node_w / 2, y
            ]
            shape = self.tree_canvas.create_polygon(points, fill=color, outline=TEXT_PRIMARY, width=outline_w)
            text_y = y + node_h / 3

        self.tree_canvas.create_text(x, text_y, text=node_text, font=("Segoe UI", font_size, "bold"), fill=TEXT_PRIMARY)

        hitbox = self.tree_canvas.create_rectangle(
            x - node_w / 2 - 5, y - 5,
            x + node_w / 2 + 5, y + node_h + 5,
            outline="", fill=""
        )

        self.tree_canvas.tag_bind(shape, "<Button-1>", lambda e, n=node: self.node_clicked(n))
        self.tree_canvas.tag_bind(hitbox, "<Button-1>", lambda e, n=node: self.node_clicked(n))
        self.tree_canvas.tag_bind(shape, "<Enter>", lambda e, n=node: self.show_tooltip(n, e))
        self.tree_canvas.tag_bind(hitbox, "<Enter>", lambda e, n=node: self.show_tooltip(n, e))
        self.tree_canvas.tag_bind(shape, "<Leave>", self.hide_tooltip)
        self.tree_canvas.tag_bind(hitbox, "<Leave>", self.hide_tooltip)

    def node_clicked(self, node):
        node.expanded = not getattr(node, "expanded", True)
        self.redraw_tree(center_on_root=False)

    def end_game(self):
        comp_score, human_score = self.curr_node.count_connect4()
        result = f"Computer Connect-4s: {comp_score}\nHuman Connect-4s: {human_score}\n\n"

        if comp_score > human_score:
            result += "🏆 Computer Wins!"
        elif human_score > comp_score:
            result += "🏆 Human Wins!"
        else:
            result += "🤝 It's a Tie!"

        messagebox.showinfo("Game Over", result)
        self.root.destroy()


def launch_gui():
    Connect4GUI()

if __name__ == "__main__":
    launch_gui()