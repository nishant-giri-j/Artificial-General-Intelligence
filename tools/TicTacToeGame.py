import sys
import time
import subprocess
import threading
import json
import random

import os

# Tic Tac Toe Game
board = ['1', '2', '3', '4', '5', '6', '7', '8', '9']
current_player = 'X'

def print_board():
    for i in board:
        print(i, end=' ')
    print()

def make_move(position):
    global current_player
    if board[int(position) - 1] == 'X' or board[int(position) - 1] == 'O':
        return