import pygame
import networkx as nx
import matplotlib.pyplot as plt
import random

# Game constants
TILE_VALUES = {"clue": 1, "red_herring": 0, "dead_end": -1}
TURNS = 5
WIDTH, HEIGHT = 600, 600  # Screen dimensions

# Initialize pygame
pygame.init()
pygame.mixer.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Detective Duel AI Visualization")



# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)   # Player
RED = (255, 0, 0)     # AI
def play_game():
   
    hidden_board = generate_board()
    visible_board = [[" " for _ in range(3)] for _ in range(3)]
    available = [(i, j) for i in range(3) for j in range(3)]
    player_score = 0
    ai_score = 0

    screen.fill(BLACK)
    draw_board(visible_board)

  
    print("Initial board:")
    for row in hidden_board:
        print(row)
    pygame.display.update()
    pygame.time.wait(4000)  # Wait for 4 seconds before proceeding

    # Shuffle columns after the reveal
    hidden_board = generate_board()

    # Start the game
    for turn in range(TURNS):
        print(f"\n--- Turn {turn + 1} ---")

        # Player move
        clicked = False
        while not clicked:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return
                
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mouse_x, mouse_y = event.pos
                    row = mouse_y // (HEIGHT // 3)
                    col = mouse_x // (WIDTH // 3)
                    if (row, col) in available:
                        clicked = True
                        player_tile = hidden_board[row][col]
                        player_score += TILE_VALUES[player_tile]
                        visible_board[row][col] = "P"
                        available.remove((row, col))
                        print(f"You revealed: {player_tile.upper()} → Score: {player_score}")
                        draw_board(visible_board)

        # AI move
        if available:
            ai_move = best_ai_move(hidden_board, ai_score, player_score, available)
            ai_tile = hidden_board[ai_move[0]][ai_move[1]]
            ai_score += TILE_VALUES[ai_tile]
            visible_board[ai_move[0]][ai_move[1]] = "A"
            available.remove(ai_move)
            print(f"AI chooses: {ai_move[0]} {ai_move[1]}")
            print(f"AI revealed: {ai_tile.upper()} → AI Score: {ai_score}")
            draw_board(visible_board)

    # Game over
    print("\n--- Final Results ---")
    draw_board(visible_board)
    print(f"Your Score: {player_score}")
    print(f"AI Score: {ai_score}")
    if ai_score > player_score:
        print(" AI wins the duel!")
    elif ai_score < player_score:
        print("🕵️ You win the case!")
    else:
        print(" It's a tie!")

# Generate randomized board shuffled columns
def generate_board():
    # Predefined tile list (no shuffling here)
    tiles = ["clue", "clue", "clue", "clue", "dead_end", "dead_end", "dead_end", "red_herring", "red_herring"]
    
    # Fill board row by row without shuffling
    board = [tiles[i:i+3] for i in range(0, 9, 3)]

    # Only shuffle columns
    for col in range(3):
        column = [board[row][col] for row in range(3)]
        random.shuffle(column)
        for row in range(3):
            board[row][col] = column[row]
            
    return board


# Draw board
def draw_board(visible_board):
    block_size = WIDTH // 3
    for row in range(3):
        for col in range(3):
            pygame.draw.rect(screen, WHITE, (col * block_size, row * block_size, block_size, block_size))
            pygame.draw.rect(screen, BLACK, (col * block_size, row * block_size, block_size, block_size), 3)
            if visible_board[row][col] != " ":
                font = pygame.font.SysFont(None, 55)
                color = GREEN if visible_board[row][col] == "P" else RED
                text = font.render(visible_board[row][col], True, color)
                screen.blit(text, (col * block_size + block_size // 3, row * block_size + block_size // 3))
    pygame.display.update()

# Intro screen
def show_intro():
   
    screen.fill(BLACK)
    font_title = pygame.font.SysFont("Arial", 40)
    font_body = pygame.font.SysFont("Arial", 24)

    title = font_title.render("🕵️ Detective Duel: AI Showdown", True, WHITE)
    desc1 = font_body.render("Uncover clues to outsmart the AI in a race for information!", True, WHITE)
    desc2 = font_body.render("Each cell contains a clue (+1), red herring (0), or dead end (-1).", True, WHITE)
    desc3 = font_body.render("You and the AI take turns revealing tiles for 5 rounds.", True, WHITE)
    desc4 = font_body.render("Click anywhere to begin your investigation.", True, GREEN)

    screen.blit(title, (50, 100))
    screen.blit(desc1, (50, 180))
    screen.blit(desc2, (50, 220))
    screen.blit(desc3, (50, 260))
    screen.blit(desc4, (50, 340))

    pygame.display.update()
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                waiting = False

# Minimax AI
def minimax(hidden, depth, is_max, ai_score, player_score, avail):
    if depth == 0 or not avail:
        return ai_score - player_score
    if is_max:
        best = float("-inf")
        for (i, j) in avail:
            new_avail = avail.copy()
            new_avail.remove((i, j))
            value = TILE_VALUES[hidden[i][j]]
            score = minimax(hidden, depth-1, False, ai_score + value, player_score, new_avail)
            best = max(best, score)
        return best
    
    else:
        
        best = float("inf")
        for (i, j) in avail:
            new_avail = avail.copy()
            new_avail.remove((i, j))
            value = TILE_VALUES[hidden[i][j]]
            score = minimax(hidden, depth-1, True, ai_score, player_score + value, new_avail)
            best = min(best, score)
        return best

# AI chooses move
def best_ai_move(hidden, ai_score, player_score, avail):
    best_val = float("-inf")
    best_move = None
    move_scores = []

    for (i, j) in  avail:
        temp_avail = avail.copy()
        temp_avail.remove((i, j))
        value = TILE_VALUES[hidden[i][j]]
        score = minimax(hidden, 1, False, ai_score + value, player_score, temp_avail)
        move_scores.append(((i, j), score))
        
        if score > best_val:
            best_val = score
            best_move = (i, j)

    # Visualize decision tree
    tree = nx.DiGraph()
    root = "Root State"
    for move, score in move_scores:
        label = f"Move {move} (Score: {score})"
        tree.add_edge(root, label)

    pos = nx.spring_layout(tree, seed=42)
    plt.figure(figsize=(10, 6))
    node_colors = []
    for node in tree.nodes():
        if str(best_move) in node:
            node_colors.append('lightgreen')
        elif node == root:
            node_colors.append('lightgray')
        else:
            node_colors.append('skyblue')

    nx.draw(tree, pos, with_labels=True, node_color=node_colors,
            node_size=3000, font_size=10, font_weight='bold', edge_color='gray')
    plt.title("Minimax Decision Tree (Depth 2)")
    plt.show()

    return best_move

#  Main game loop



# Run game
if __name__ == "__main__":
    show_intro()
    play_game()
