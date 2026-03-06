import turtle
import time
import random
import os

# --- 1. ENGINE & FILE I/O ---
screen = turtle.Screen()
screen.setup(800, 600)
screen.bgcolor("#0b090a")
screen.title("SHADOW RUNNER: OVERDRIVE")
screen.tracer(0)

def load_hi():
    if os.path.exists("runner_save.txt"):
        with open("runner_save.txt", "r") as f:
            try: return int(f.read())
            except: return 0
    return 0

# Game Constants
GRAVITY = -1.2
BASE_SCROLL = 5
scroll_speed = BASE_SCROLL
score = 0
hi_score = load_hi()
game_on = True

# Object Pools
platforms, coins, hazards = [], [], []

# --- 2. CLASS ARCHITECTURE ---
class Block(turtle.Turtle):
    def __init__(self, x, y, w):
        super().__init__(shape="square")
        self.penup(); self.color("#660708")
        self.shapesize(1, w/20); self.goto(x, y)
        self.w = w; platforms.append(self)

class Hazard(turtle.Turtle): # SPIKES
    def __init__(self, x, y):
        super().__init__(shape="triangle")
        self.penup(); self.color("#ff4d6d")
        self.setheading(90); self.goto(x, y + 20)
        hazards.append(self)

class Coin(turtle.Turtle):
    def __init__(self, x, y):
        super().__init__(shape="circle")
        self.penup(); self.color("#ffb703")
        self.shapesize(0.7, 0.7); self.goto(x, y + 35)
        coins.append(self)

# --- 3. THE PLAYER (With Dash Logic) ---
player = turtle.Turtle(shape="square")
player.color("#e5383b"); player.penup(); player.goto(-100, 0)
player.dy = 0; player.dx = 0; player.dash_cooldown = 0

def jump():
    if player.dy == 0: player.dy = 17

def dash():
    if player.dash_cooldown == 0:
        player.setx(player.xcor() + 120)
        player.dash_cooldown = 50 # Frames until next dash

def move_r(): player.dx = 7
def move_l(): player.dx = -7
def stop(): player.dx = 0

screen.listen()
screen.onkeypress(jump, "space")
screen.onkeypress(dash, "Shift_L")
screen.onkeypress(move_r, "Right"); screen.onkeypress(move_l, "Left")
screen.onkeyrelease(stop, "Right"); screen.onkeyrelease(stop, "Left")

# Start Terrain
Block(0, -200, 500)

# --- 4. MAIN GAME LOOP ---
ui = turtle.Turtle(); ui.hideturtle(); ui.penup(); ui.color("white")

while game_on:
    scroll_speed = BASE_SCROLL + (score // 1500)
    if player.dash_cooldown > 0: player.dash_cooldown -= 1

    # World Movement
    for obj in platforms + coins + hazards:
        obj.setx(obj.xcor() - scroll_speed)

    # Procedural Generation
    if platforms[-1].xcor() < 400:
        nx, ny, nw = 850, random.randint(-180, 60), random.randint(150, 400)
        Block(nx, ny, nw)
        if random.random() < 0.6: Coin(nx, ny)
        if random.random() < 0.3: Hazard(nx + random.randint(-50, 50), ny)

    # Physics & Collision
    player.dy += GRAVITY
    player.sety(player.ycor() + player.dy)
    player.setx(player.xcor() + player.dx)

    # AABB Platform Collision
    for p in platforms:
        if abs(player.xcor() - p.xcor()) < (p.w/2 + 15):
            if player.ycor() - 15 < p.ycor() + 10 and player.dy < 0:
                player.sety(p.ycor() + 20); player.dy = 0

    # Coin & Spike Collision
    for c in coins[:]:
        if player.distance(c) < 35:
            c.hideturtle(); coins.remove(c); score += 500
    
    for h in hazards:
        if player.distance(h) < 25: game_on = False

    # Death Checks
    if player.ycor() < -320 or player.xcor() < -395: game_on = False

    # UI Update
    score += 1
    ui.clear(); ui.goto(-370, 260)
    ui.write(f"SCORE: {score}  HI: {hi_score}  DASH: {'OK' if player.dash_cooldown==0 else 'WAIT'}", font=("Courier", 14, "bold"))

    screen.update()
    time.sleep(0.015)

# --- 5. GAME OVER & SAVE ---
if score > hi_score:
    with open("runner_save.txt", "w") as f: f.write(str(score))

ui.goto(0, 0); ui.write(f"GAME OVER\nFINAL: {score}", align="center", font=("Courier", 30, "bold"))
screen.update()
screen.exitonclick()