# 🔴 Connect-4 AI: Adversarial Search & Visualizer 🟡

A Python-based Connect-4 game featuring an intelligent adversarial AI and a fully interactive, real-time **Search Tree Visualizer**. 

This project explores game theory algorithms by allowing users to play against an AI, while seamlessly visualizing exactly how the AI "thinks" and evaluates future moves in the background.

## Features

* **Interactive Modern GUI:** Built with Python's `tkinter` and `ttk` for a clean, tabbed interface.
* **Live Search Tree Visualization:** Switch tabs to explore the AI's exact decision tree.
  * **Dynamic Nodes:** MAX (Yellow Triangles), MIN (Red Triangles), and CHANCE (Green Circles).
  * **Smart Controls:** Click nodes to expand/collapse branches. Hold `Ctrl + Scroll` to zoom in/out, and `Right-Click + Drag` to pan around massive trees.
  * **Hover Insights:** Hover over any node to see its calculated heuristic score and parent move.
* **Three AI Algorithms:**
  * **Standard Minimax:** Explores all possible futures up to depth $K$.
  * **Alpha-Beta Pruning:** Optimizes the search by pruning mathematically irrelevant branches.
  * **Expectiminimax (Stochastic Environment):** Simulates a variation of Connect-4 where pieces have a % chance to "slip" into adjacent columns, forcing the AI to play safely.
* **Highly Optimized:** * **Transposition Tables (Memoization):** Hashes and caches previously evaluated board states to prevent redundant calculations, saving millions of nodes in Expectiminimax.
  * **Multithreading:** AI calculations run on a background daemon thread, ensuring the GUI remains fully responsive during deep, computationally heavy searches.

## The Heuristic Function
Because the game tree is too large to explore to a terminal state on every turn, the AI uses a highly tuned heuristic function to evaluate intermediate boards:
* Prioritizes immediate winning lines ($W_4$) over creating 3-in-a-row threats ($W_3$).
* Applies a **Positional Bonus** based on column weights, heavily favoring the center column (which holds the highest mathematical value in Connect-4) to encourage early-game board control.
* Applies massive penalties for aiming near full columns in Expectiminimax to prevent "wasted" turns.

## 🚀 Installation & Usage

This project relies purely on Python's standard library. No external dependencies (like `pip install`) are required!

**1. Clone the repository:**
```bash
git clone https://github.com/AbdelrahmanELBORGY/Connect-4-Game-AI.git
```
**2. Run the graphical interface:**

```bash
python gui.py
```
## 🎮 How to Play
1. Launch the application and select your desired Algorithm and Search Depth (K).

Note: For standard Python without Alpha-Beta, depths 3-5 are recommended for quick responses. Alpha-Beta can handle deeper searches much faster.

2. Click Start Game.

3. On the Game Board tab, click any column to drop your red piece.

4. The AI will calculate its move. While it thinks, or after it moves, switch to the AI Search Tree tab to explore the mathematical breakdown of the board state.

## 🛠️ Technologies Used
Language: Python

Libraries: tkinter (GUI), threading (Concurrency), math, copy

Concepts: Game Theory, Adversarial Search, Heuristic Evaluation, UI/UX Rendering
