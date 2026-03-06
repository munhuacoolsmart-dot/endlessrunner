import pygame
import random

# 1. INITIALIZE ENGINE
pygame.init()
WIDTH, HEIGHT = 500, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock() # Controls FPS

# 2. COLORS & ASSETS
WHITE = (255, 255, 255)
YELLOW = (254, 228, 64)
RED = (239, 35, 60)
SKY = (76, 201, 240)

# 3. PLAYER OBJECT (Sprite-based)
player_rect = pygame.Rect(WIDTH//2 - 25, HEIGHT - 150, 50, 80)
lane = 1
lanes = [100, 250, 400]

# 4. GAME VARIABLES
running = True
speed = 5
score = 0
obstacles = [] # List of Rect objects

def spawn_obstacle():
    l = random.choice([0, 1, 2])
    # Create a rectangle at the top of the screen
    return {"rect": pygame.Rect(lanes[l]-20, 0, 40, 40), "lane": l}

# --- 5. THE MAIN GAME LOOP ---
while running:
    screen.fill(SKY) # Clear screen
    
    # A. EVENT HANDLING (Keyboard/Mouse)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT and lane > 0: lane -= 1
            if event.key == pygame.K_RIGHT and lane < 2: lane += 1

    # B. UPDATE PLAYER POSITION
    player_rect.centerx = lanes[lane]

    # C. SPAWN & MOVE OBSTACLES
    if random.random() < 0.02:
        obstacles.append(spawn_obstacle())

    for obs in obstacles[:]:
        obs["rect"].y += speed
        
        # PERSPECTIVE SCALING (Simulated)
        # In Pygame, we can actually stretch and scale the Rect!
        scale = 1 + (obs["rect"].y / HEIGHT)
        draw_width = 40 * scale
        
        # D. COLLISION DETECTION
        if player_rect.colliderect(obs["rect"]):
            print(f"GAME OVER! Score: {score}")
            running = False

        # E. DRAWING
        pygame.draw.rect(screen, RED, obs["rect"])
        
        # Remove if off-screen
        if obs["rect"].y > HEIGHT:
            obstacles.remove(obs)
            score += 1

    # F. DRAW PLAYER
    pygame.draw.rect(screen, YELLOW, player_rect)
    
    # G. REFRESH SCREEN
    pygame.display.flip()
    clock.tick(60) # Constant 60 Frames Per Second

pygame.quit()