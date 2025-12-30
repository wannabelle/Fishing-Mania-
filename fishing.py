import pygame
import random
import json
import os

pygame.init()

#Music
pygame.mixer.music.load('music.mp3')
# Play the music on repeat (-1 means infinite loop)
pygame.mixer.music.play(-1)

# Screen dimensions
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Online Pygame Fishing Game")

# Colors
WATER_COLOR = (70, 130, 180)
ROD_COLOR = (139, 69, 19)
FISH_COLORS = [
    (255, 99, 71), (255, 215, 0), (0, 255, 127),
    (138, 43, 226), (255, 105, 180)
]
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
LIGHT_BLUE = (173, 216, 230)

# Load a nicer font
font = pygame.font.SysFont('Arial Rounded MT Bold', 36)
big_font = pygame.font.SysFont('Arial Rounded MT Bold', 72)

# Game variables
clock = pygame.time.Clock()
score = 0
leaderboard = []

# Load leaderboard from file
LEADERBOARD_FILE = 'leaderboard.json'
if os.path.exists(LEADERBOARD_FILE):
    with open(LEADERBOARD_FILE, 'r') as f:
        leaderboard = json.load(f)

def save_leaderboard():
    with open(LEADERBOARD_FILE, 'w') as f:
        json.dump(leaderboard, f)

# Ask for username before starting
import pygame

pygame.init()

WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Username Input")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 48)
WHITE = (255, 255, 255)

def get_username():
    username = ""
    input_active = True
    input_box = pygame.Rect(WIDTH // 2 - 200, HEIGHT // 2 - 30, 400, 60)
    cursor_visible = True
    cursor_timer = 0

    while input_active:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    if username.strip() != "":
                        input_active = False
                elif event.key == pygame.K_BACKSPACE:
                    username = username[:-1]
                elif len(event.unicode) == 1 and event.unicode.isprintable():
                    username += event.unicode

        # Blink cursor
        cursor_timer += clock.get_time()
        if cursor_timer >= 500:
            cursor_visible = not cursor_visible
            cursor_timer = 0

        # Draw background
        screen.fill((0, 0, 128))
        # Draw prompt
        prompt = font.render("Type in username:", True, WHITE)
        screen.blit(prompt, (WIDTH // 2 - prompt.get_width() // 2, HEIGHT // 2 - 100))
        # Draw input box
        pygame.draw.rect(screen, WHITE, input_box, 2)
        # Render username text
        text_surface = font.render(username, True, WHITE)
        screen.blit(text_surface, (input_box.x + 10, input_box.y + 10))
        # Draw cursor
        if cursor_visible:
            cursor_x = input_box.x + 10 + text_surface.get_width() + 2
            cursor_y = input_box.y + 15
            pygame.draw.line(screen, WHITE, (cursor_x, cursor_y), (cursor_x, cursor_y + text_surface.get_height()), 2)

        pygame.display.flip()
        clock.tick(30)
    return username.strip()


username = get_username()

# Fish class (bigger and faster)
class Fish:
    def __init__(self):
        self.size = random.randint(40, 70)
        self.x = -self.size
        self.y = random.randint(50, HEIGHT - 150)
        self.speed = random.uniform(3, 6)  # faster
        self.color = random.choice(FISH_COLORS)
        self.shape = random.choice(['ellipse', 'polygon'])

    def move(self):
        self.x += self.speed

    def draw(self):
        if self.shape == 'ellipse':
            pygame.draw.ellipse(screen, self.color, (self.x, self.y, self.size, self.size // 2))
        else:
            points = [
                (self.x, self.y + self.size // 4),
                (self.x + self.size, self.y),
                (self.x + self.size, self.y + self.size // 2)
            ]
            pygame.draw.polygon(screen, self.color, points)

    def off_screen(self):
        return self.x > WIDTH + self.size

# Fish list
fishes = [Fish() for _ in range(7)]

# Bobber position
bobber_x = WIDTH // 2
bobber_y = HEIGHT // 2
bobber_radius = 12
is_casting = False

# Timer
GAME_TIME = 20  # seconds
start_ticks = pygame.time.get_ticks()

def draw_scene():
    screen.fill(WATER_COLOR)
    # Draw water surface and bottom
    pygame.draw.rect(screen, LIGHT_BLUE, (0, 0, WIDTH, 50))
    pygame.draw.rect(screen, WATER_COLOR, (0, HEIGHT - 50, WIDTH, 50))
    # Draw rod
    pygame.draw.line(screen, ROD_COLOR, (WIDTH // 2, 0), (bobber_x, bobber_y), 4)
    # Draw bobber
    pygame.draw.circle(screen, BLACK, (int(bobber_x), int(bobber_y)), bobber_radius)
    # Draw fishes
    for fish in fishes:
        fish.draw()
    # Draw score and timer
    elapsed_seconds = (pygame.time.get_ticks() - start_ticks) / 1000
    remaining = max(0, int(GAME_TIME - elapsed_seconds))
    score_text = font.render(f"Score: {score}", True, WHITE)
    timer_text = font.render(f"Time: {remaining}s", True, WHITE)
    high_score_display = max(score, max([entry['score'] for entry in leaderboard], default=0))
    high_score_text = font.render(f"High Score: {high_score_display}", True, WHITE)
    screen.blit(score_text, (10, 10))
    screen.blit(timer_text, (WIDTH - 150, 10))
    # If time's up
    if remaining == 0:
        game_over()

def handle_input():
    global is_casting, bobber_x, bobber_y
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            return False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            bobber_x, bobber_y = mouse_x, mouse_y
            is_casting = True
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return False
    return True

def check_catch():
    global score
    caught = False
    for fish in fishes:
        if abs(fish.x + fish.size/2 - bobber_x) < 30 and abs(fish.y + fish.size/4 - bobber_y) < 30:
            score += 10
            caught = True
            fishes.remove(fish)
            fishes.append(Fish())
    if caught:
        # Update high score in leaderboard
        pass

def game_over():
    global running, score
    # Save score to leaderboard
    leaderboard.append({'name': username, 'score': score})
    # Save to file
    save_leaderboard()

    # Show game over screen with leaderboard
    overlay = pygame.Surface((WIDTH, HEIGHT))
    overlay.set_alpha(200)
    overlay.fill((0, 0, 0))
    screen.blit(overlay, (0, 0))
    game_over_text = big_font.render("Time's Up!", True, WHITE)
    final_score_text = font.render(f"Your Score: {score}", True, WHITE)
    # Sort leaderboard
    sorted_lb = sorted(leaderboard, key=lambda x: x['score'], reverse=True)
    # Show top 5
    top_scores = sorted_lb[:5]
    y_offset = HEIGHT // 3
    screen.blit(game_over_text, ((WIDTH - game_over_text.get_width()) // 2, y_offset))
    screen.blit(final_score_text, ((WIDTH - final_score_text.get_width()) // 2, y_offset + 100))
    title_lb = font.render("Leaderboard:", True, WHITE)
    screen.blit(title_lb, (WIDTH//2 - title_lb.get_width()//2, y_offset + 160))
    for i, entry in enumerate(top_scores):
        entry_text = font.render(f"{i+1}. {entry['name']} - {entry['score']}", True, WHITE)
        screen.blit(entry_text, (WIDTH//2 - entry_text.get_width()//2, y_offset + 200 + i*40))
    restart_text = font.render("Press R to Restart, Q to Quit", True, WHITE)
    screen.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, y_offset + 400))
    pygame.display.flip()

    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                waiting = False
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    reset_game()
                    waiting = False
                elif event.key == pygame.K_q:
                    waiting = False
                    running = False

def reset_game():
    global score, start_ticks, fishes
    score = 0
    start_ticks = pygame.time.get_ticks()
    fishes.clear()
    for _ in range(7):
        fishes.append(Fish())

# Main game loop
running = True
while running:
    if (pygame.time.get_ticks() - start_ticks) >= GAME_TIME * 1000:
        game_over()
        continue

    if not handle_input():
        break

    # Move fish
    for fish in fishes:
        fish.move()
        if fish.off_screen():
            fishes.remove(fish)
            fishes.append(Fish())

    # Check for catch
    if is_casting:
        check_catch()
        is_casting = False

    draw_scene()
    pygame.display.flip()
    clock.tick(60)

pygame.quit()


#LINK SLIDES：https://docs.google.com/presentation/d/1aW2wR9fw2p7Vc8zSM5WVxS6iF_0Gub7Gc1zaSH90neQ/edit?usp=sharing