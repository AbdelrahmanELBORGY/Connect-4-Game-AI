import math
import copy
import sys
sys.stdout.reconfigure(encoding='utf-8')

ROW = 6
COL = 7
EMPTY = 0
MIN_HUMAN = -1
MAX_COMPUTER = 1

expanded = 0


class Node():
    def __init__(self, board_state, player, depth, parent_move_col):
        self.board_state = board_state
        self.player = player
        self.depth = depth
        self.parent_move_col = parent_move_col
        self.children = []
        self.score = None

    def count_connect4(self):
        countMAX = 0
        countMIN = 0
        board = self.board_state
        for r in range(ROW):
            for c in range(COL):
                v = board[r][c]
                if v == EMPTY:
                    continue
                # Horizontal
                if c <= COL - 4 and v == board[r][c+1] == board[r][c+2] == board[r][c+3]:
                    if v == MAX_COMPUTER:
                        countMAX += 1
                    else:
                        countMIN += 1
                # Vertical
                if r <= ROW - 4 and v == board[r+1][c] == board[r+2][c] == board[r+3][c]:
                    if v == MAX_COMPUTER:
                        countMAX += 1
                    else:
                        countMIN += 1
                # Diagonal down-right
                if r <= ROW - 4 and c <= COL - 4 and v == board[r+1][c+1] == board[r+2][c+2] == board[r+3][c+3]:
                    if v == MAX_COMPUTER:
                        countMAX += 1
                    else:
                        countMIN += 1
                # Diagonal down-left
                if r <= ROW - 4 and c >= 3 and v == board[r+1][c-1] == board[r+2][c-2] == board[r+3][c-3]:
                    if v == MAX_COMPUTER:
                        countMAX += 1
                    else:
                        countMIN += 1
        return countMAX, countMIN

    def terminal_test(self):
        return self.is_board_full()

    def utility(self):
        comp_4s, human_4s = self.count_connect4()
        if comp_4s - human_4s > 0:
            return 10000000
        elif comp_4s - human_4s < 0:
            return -10000000
        return comp_4s - human_4s

    def heuristic(self):
        column_weights = [1, 2, 3, 5, 3, 2, 1] 
        computer_threats3, human_threats3, computer_threats2, human_threats2 = self.count_pattern()
        comp_4s, human_4s = self.count_connect4()

        # Static, aggressive weights
        w4, w3, w2 = 5000, 500, 200 

        score = w4 * (comp_4s - human_4s) + \
                w3 * (computer_threats3 - human_threats3) + \
                w2 * (computer_threats2 - human_threats2)

        # Positional bonus based on the AI's existing discs, independent of whose turn it is
        for r in range(ROW):
            for c in range(COL):
                if self.board_state[r][c] == MAX_COMPUTER:
                    score += 10 * column_weights[c]
                elif self.board_state[r][c] == MIN_HUMAN:
                    score -= 10 * column_weights[c]

        return score

    def count_pattern(self):
        countMAX3 = countMIN3 = countMAX2 = countMIN2 = 0
        board = self.board_state

        # Horizontal
        for r in range(ROW):
            for c in range(COL - 3):
                window = [board[r][c], board[r][c+1], board[r][c+2], board[r][c+3]]
                s = sum(window)
                if EMPTY in window and window.count(EMPTY) == 1:
                    zero_index = window.index(EMPTY)
                    if s == 3 * MAX_COMPUTER:
                        zero_col = c + zero_index
                        if self.get_empty_row(zero_col) == r:
                            countMAX3 += 5
                        else:
                            countMAX3 += 2
                    elif s == 3 * MIN_HUMAN:
                        zero_col = c + zero_index
                        if self.get_empty_row(zero_col) == r:
                            countMIN3 += 5
                        else:
                            countMIN3 += 2
                elif window.count(EMPTY) == 2:
                    if s == 2 * MAX_COMPUTER:
                        countMAX2 += 1
                    elif s == 2 * MIN_HUMAN:
                        countMIN2 += 1

        # Vertical
        for c in range(COL):
            for r in range(ROW - 3):
                window = [board[r][c], board[r+1][c], board[r+2][c], board[r+3][c]]
                s = sum(window)
                if EMPTY in window and window.count(EMPTY) == 1:
                    zero_index = window.index(0)
                    if s == 3 * MAX_COMPUTER:
                        zero_row = r + zero_index
                        if self.get_empty_row(c) == zero_row:
                            countMAX3 += 5
                        else:
                            countMAX3 += 2
                    elif s == 3 * MIN_HUMAN:
                        zero_row = r + zero_index
                        if self.get_empty_row(c) == zero_row:
                            countMIN3 += 5
                        else:
                            countMIN3 += 2
                elif window.count(EMPTY) == 2:
                    if s == 2 * MAX_COMPUTER:
                        countMAX2 += 1
                    elif s == 2 * MIN_HUMAN:
                        countMIN2 += 1

        # Diagonal top-left to bottom-right
        for r in range(ROW - 3):
            for c in range(COL - 3):
                window = [board[r][c], board[r+1][c+1], board[r+2][c+2], board[r+3][c+3]]
                s = sum(window)
                if EMPTY in window and window.count(EMPTY) == 1:
                    zero_index = window.index(0)
                    if s == 3 * MAX_COMPUTER:
                        zero_row = r + zero_index
                        zero_col = c + zero_index
                        if self.get_empty_row(zero_col) == zero_row:
                            countMAX3 += 5
                        else:
                            countMAX3 += 2
                    elif s == 3 * MIN_HUMAN:
                        zero_row = r + zero_index
                        zero_col = c + zero_index
                        if self.get_empty_row(zero_col) == zero_row:
                            countMIN3 += 5
                        else:
                            countMIN3 += 2
                elif window.count(EMPTY) == 2:
                    if s == 2 * MAX_COMPUTER:
                        countMAX2 += 1
                    elif s == 2 * MIN_HUMAN:
                        countMIN2 += 1

        # Diagonal bottom-left to top-right
        for r in range(ROW - 3):
            for c in range(3, COL):
                window = [board[r][c], board[r+1][c-1], board[r+2][c-2], board[r+3][c-3]]
                s = sum(window)
                if EMPTY in window and window.count(EMPTY) == 1:
                    zero_index = window.index(0)
                    if s == 3 * MAX_COMPUTER:
                        zero_row = r + zero_index
                        zero_col = c - zero_index
                        if self.get_empty_row(zero_col) == zero_row:
                            countMAX3 += 5
                        else:
                            countMAX3 += 2
                    elif s == 3 * MIN_HUMAN:
                        zero_row = r + zero_index
                        zero_col = c - zero_index
                        if self.get_empty_row(zero_col) == zero_row:
                            countMIN3 += 5
                        else:
                            countMIN3 += 2
                elif window.count(EMPTY) == 2:
                    if s == 2 * MAX_COMPUTER:
                        countMAX2 += 1
                    elif s == 2 * MIN_HUMAN:
                        countMIN2 += 1

        return countMAX3, countMIN3, countMAX2, countMIN2

    def evaluation_fn(self):
        self.score = self.utility() if self.terminal_test() else self.heuristic()
        return self.score

    def get_children(self):
        self.children = []
        for col in range(COL):
            row = self.get_empty_row(col)
            if row is not None:
                new_board_state = copy.deepcopy(self.board_state)
                next_player = MAX_COMPUTER if self.player == MIN_HUMAN else MIN_HUMAN
                new_board_state[row][col] = self.player
                self.children.append(Node(new_board_state, next_player, self.depth + 1, col))

    def print_board(self, highlight=None):
        for r in range(ROW):
            row = str(r) + ' |'
            for c in range(COL):
                v = self.board_state[r][c]
                row += ' . ' if v == EMPTY else (' X ' if v == MIN_HUMAN else ' O ')
            if highlight and r in highlight:
                row += ' ' + str(highlight[r])
            print(row + '|')
        print('    ' + '  '.join(str(i) for i in range(COL)))

    def full_column(self, col):
        return self.board_state[0][col] != EMPTY

    def is_board_full(self):
        return EMPTY not in set(self.board_state[0])

    def get_empty_row(self, col):
        for row in range(ROW - 1, -1, -1):
            if self.board_state[row][col] == EMPTY:
                return row
        return None


# ---------- Minimax Classes ----------

class Minimax():
    def Maximize(state, K):
        if state.terminal_test() or state.depth == K:
            return None, state.evaluation_fn()
        global expanded
        expanded += 1
        max_child, max_utility = None, -math.inf
        state.get_children()
        for child in state.children:
            _, utility = Minimax.Minimize(child, K)
            if utility > max_utility:
                max_child, max_utility = child, utility
        state.score = max_utility
        state.best_child = max_child
        return max_child, max_utility

    def Minimize(state, K):
        if state.terminal_test() or state.depth == K:
            return None, state.evaluation_fn()
        global expanded
        expanded += 1
        min_child, min_utility = None, math.inf
        state.get_children()
        for child in state.children:
            _, utility = Minimax.Maximize(child, K)
            if utility < min_utility:
                min_child, min_utility = child, utility
        state.score = min_utility
        state.best_child = min_child
        return min_child, min_utility

    def Decision(state, K):
        global expanded
        expanded = 0
        child, val = Minimax.Maximize(state, K)
        print(expanded)
        return child


class Minimax_Alpha_beta():
    def Maximize(state, alpha, beta, K):
        if state.terminal_test() or state.depth == K:
            return None, state.evaluation_fn()
        global expanded
        expanded += 1
        max_child, max_utility = None, -math.inf
        state.get_children()
        for child in state.children:
            _, utility = Minimax_Alpha_beta.Minimize(child, alpha, beta, K)
            if utility > max_utility:
                max_child, max_utility = child, utility
            alpha = max(alpha, max_utility)
            state.score = max_utility
            state.best_child = max_child
            if alpha >= beta:
                break
        return max_child, max_utility

    def Minimize(state, alpha, beta, K):
        if state.terminal_test() or state.depth == K:
            return None, state.evaluation_fn()
        global expanded
        expanded += 1
        min_child, min_utility = None, math.inf
        state.get_children()
        for child in state.children:
            _, utility = Minimax_Alpha_beta.Maximize(child, alpha, beta, K)
            if utility < min_utility:
                min_child, min_utility = child, utility
            beta = min(beta, min_utility)
            state.score = min_utility
            state.best_child = min_child
            if alpha >= beta:
                break
        return min_child, min_utility

    def Decision(state, K):
        global expanded
        expanded = 0
        child, val = Minimax_Alpha_beta.Maximize(state, -math.inf, math.inf, K)
        print(expanded)
        return child

import random

class Expectiminimax():
    def Maximize(state, K):
        if state.terminal_test() or state.depth == K:
            return None, state.evaluation_fn()
        
        global expanded
        expanded += 1
        max_child, max_utility = None, -math.inf
        
        state.children = []
        for col in range(COL):
            if state.get_empty_row(col) is not None:
                # 1. CREATE EXPLICIT CHANCE NODE
                chance_node = Node(copy.deepcopy(state.board_state), "CHANCE", state.depth, col)
                state.children.append(chance_node)
                
                # 2. EVALUATE CHANCE NODE (This populates its 3 outcome children)
                expected_utility = Expectiminimax.Chance_Node_Eval(chance_node, col, K, is_max=True)
                chance_node.score = expected_utility
                
                if expected_utility > max_utility:
                    max_child, max_utility = chance_node, expected_utility
                    
        state.score = max_utility
        state.best_child = max_child # Required for the GUI to draw the yellow line
        return max_child, max_utility

    def Minimize(state, K):
        if state.terminal_test() or state.depth == K:
            return None, state.evaluation_fn()
        
        global expanded
        expanded += 1
        min_child, min_utility = None, math.inf
        
        state.children = []
        for col in range(COL):
            if state.get_empty_row(col) is not None:
                # 1. CREATE EXPLICIT CHANCE NODE
                chance_node = Node(copy.deepcopy(state.board_state), "CHANCE", state.depth, col)
                state.children.append(chance_node)
                
                # 2. EVALUATE CHANCE NODE (This populates its 3 outcome children)
                expected_utility = Expectiminimax.Chance_Node_Eval(chance_node, col, K, is_max=False)
                chance_node.score = expected_utility
                
                if expected_utility < min_utility:
                    min_child, min_utility = chance_node, expected_utility
                    
        state.score = min_utility
        state.best_child = min_child
        return min_child, min_utility

    def Chance_Node_Eval(chance_node, intended_col, K, is_max):
        probs = {intended_col: 0.6}
        left, right = intended_col - 1, intended_col + 1

        # Handle edges (0.4 rule)
        if left < 0:
            probs[right] = 0.4
        elif right >= COL:
            probs[left] = 0.4
        else:
            probs[left] = 0.2
            probs[right] = 0.2

        expected_value = 0
        current_player = MAX_COMPUTER if is_max else MIN_HUMAN
        next_player = MIN_HUMAN if is_max else MAX_COMPUTER

        for actual_col, prob in probs.items():
            row = chance_node.get_empty_row(actual_col)
            if row is not None:
                new_board = copy.deepcopy(chance_node.board_state)
                new_board[row][actual_col] = current_player
                
                # Create the actual outcome node
                actual_node = Node(new_board, next_player, chance_node.depth + 1, actual_col)
                chance_node.children.append(actual_node) # Add to tree for GUI!
                
                if is_max:
                    _, utility = Expectiminimax.Minimize(actual_node, K)
                else:
                    _, utility = Expectiminimax.Maximize(actual_node, K)
                    
                actual_node.score = utility
                expected_value += prob * utility
            else:
                # Penalty if probability forces piece into a full column
                penalty = -10000 if is_max else 10000
                
                # Create a dummy node just so the GUI can display the failed slip
                dummy_node = Node(copy.deepcopy(chance_node.board_state), next_player, chance_node.depth + 1, actual_col)
                dummy_node.score = penalty
                chance_node.children.append(dummy_node)
                
                expected_value += prob * penalty

        return expected_value

    def Decision(state, K):
        global expanded
        expanded = 0
        
        # The AI decides which Chance Node provides the best Expected Utility
        best_chance_node, val = Expectiminimax.Maximize(state, K)
        intended_col = best_chance_node.parent_move_col
        
        # --- SIMULATE THE SLIP FOR THE ACTUAL GAME ---
        rand = random.random()
        
        if intended_col == 0:
            final_col = intended_col if rand < 0.6 else intended_col + 1
        elif intended_col == COL - 1:
            final_col = intended_col if rand < 0.6 else intended_col - 1
        else:
            if rand < 0.6: final_col = intended_col
            elif rand < 0.8: final_col = intended_col - 1
            else: final_col = intended_col + 1
            
        # Apply the final column to the actual game board
        row = state.get_empty_row(final_col)
        
        if row is not None:
            new_board = copy.deepcopy(state.board_state)
            new_board[row][final_col] = MAX_COMPUTER
            actual_next_state = Node(new_board, MIN_HUMAN, state.depth + 1, final_col)
        else:
            # If the piece slipped into a full column, the turn is wasted
            actual_next_state = Node(copy.deepcopy(state.board_state), MIN_HUMAN, state.depth + 1, final_col)
            
        return actual_next_state

# ---------- Utilities ----------

def print_tree(node, visual_layer=0):
    indent = "│   " * visual_layer
    move_text = f"(Move: {node.parent_move_col})" if getattr(node, "parent_move_col", None) is not None else "(Root)"
    
    if getattr(node, "score", None) is None:
        print(f"{indent}├── Layer {visual_layer} {move_text} | Value: PRUNED")
        return 

    score_text = f"{node.score:.2f}"
    player_name = "CHANCE" if (getattr(node, "is_chance", False) or node.player == "CHANCE") else node.player
    print(f"{indent}├── Layer {visual_layer} {move_text} | Value: {score_text} | Player: {player_name}")

    if hasattr(node, "children"):
        for child in node.children:
            print_tree(child, visual_layer + 1)


def play(algorithm=None, k=None):
    empty_board = [[EMPTY] * COL for _ in range(ROW)]
    curr_node = Node(empty_board, MAX_COMPUTER, 0, None)

    while not curr_node.is_board_full():
        curr_node.print_board()

        if curr_node.player == MIN_HUMAN:
            while True:
                try:
                    col = int(input("Enter your move (0-6): "))
                    if col < 0 or col >= COL:
                        print("Invalid column. Choose a number between 0 and 6.")
                        continue
                    row = curr_node.get_empty_row(col)
                    if row is not None:
                        new_board_state = copy.deepcopy(curr_node.board_state)
                        new_board_state[row][col] = MIN_HUMAN
                        curr_node = Node(new_board_state, MAX_COMPUTER, 0, None)
                        break
                    else:
                        print("Column is full. Try again.")
                except ValueError:
                    print("Please enter a valid integer.")
        else:
            print("\nComputer thinking...\n")
            child = algorithm(curr_node, k)
            print("Expanded nodes:", expanded)
            print_tree(curr_node, K=k)
            curr_node = child

    curr_node.print_board()
    comp_score, human_score = curr_node.count_connect4()
    print(f"Computer connect-4s: {comp_score}")
    print(f"Human connect-4s: {human_score}")
    if comp_score - human_score > 0:
        print("Computer Wins")
    elif comp_score - human_score < 0:
        print("Human Wins")
    else:
        print("Tie")


if __name__ == "__main__":
    from gui import launch_gui
    launch_gui()
