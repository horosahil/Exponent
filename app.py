import streamlit as st
import numpy as np
import random

# -------------------------
# Game Logic (Functional)
# -------------------------
def initialize_board(size=4):
    board = np.zeros((size, size), dtype=int)
    board = add_new_tile(board)
    board = add_new_tile(board)
    return board

def add_new_tile(board):
    empty_cells = list(zip(*np.where(board == 0)))
    if empty_cells:
        x, y = random.choice(empty_cells)
        board[x, y] = random.choice([2, 4])
    return board

def slide_and_merge(row):
    """Slide non-zero tiles left and merge identical tiles."""
    new_row = [i for i in row if i != 0]
    merged_row = []
    skip = False
    for i in range(len(new_row)):
        if skip:
            skip = False
            continue
        if i+1 < len(new_row) and new_row[i] == new_row[i+1]:
            merged_row.append(new_row[i]*2)
            skip = True
        else:
            merged_row.append(new_row[i])
    merged_row += [0]*(len(row)-len(merged_row))
    return merged_row

def move_board(board, direction):
    rotated = np.rot90(board, -direction)
    new_board = np.array([slide_and_merge(row) for row in rotated])
    return np.rot90(new_board, direction)

def game_over(board):
    if np.any(board == 0):
        return False
    for direction in range(4):
        if not np.array_equal(board, move_board(board, direction)):
            return False
    return True

def game_won(board):
    return np.any(board == 2048)

# -------------------------
# Streamlit UI
# -------------------------
st.title("2048 Game")

# Initialize session state
if 'board' not in st.session_state:
    st.session_state.board = initialize_board()
if 'score' not in st.session_state:
    st.session_state.score = 0

# Display board
st.write("Score:", st.session_state.score)
st.dataframe(st.session_state.board)

# Buttons for moves
cols = st.columns(4)
directions = ["Up", "Left", "Down", "Right"]
dir_map = {"Up": 0, "Right": 1, "Down": 2, "Left": 3}

for col, dir_name in zip(cols, directions):
    if col.button(dir_name):
        new_board = move_board(st.session_state.board, dir_map[dir_name])
        if not np.array_equal(new_board, st.session_state.board):
            st.session_state.board = add_new_tile(new_board)
            st.session_state.score = np.sum(st.session_state.board)
        if game_won(st.session_state.board):
            st.success("🎉 You reached 2048! You won!")
        elif game_over(st.session_state.board):
            st.error("Game Over! No more moves possible.")

# Restart button
if st.button("Restart Game"):
    st.session_state.board = initialize_board()
    st.session_state.score = 0
