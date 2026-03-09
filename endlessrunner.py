import turtle
import time
import random
import os

# --- 1. ENGINE & DATA ---
screen = turtle.Screen()
screen.setup(800, 600)
screen.bgcolor("#0b090a")
screen.tracer(0)

# --- 2. CHARACTER SELECTOR ---
# We use a simple text input to define player stats
selection = screen.textinput("CHARACTER SELECT", "1: Scout (Fast, 3 Dashes)\n2: Titan (Slow, Shield Starts Active)")

if selection == "1":
    P_COLOR, P_SPEED, MAX_DASH = "#00f5d4", 9, 3
else:
    P_COLOR, P_SPEED, MAX_DASH = "#7209b7", 5, 1

# Game State
GRAVITY = -1.2
BASE_SCROLL = 6
scroll_speed = BASE_SCROLL
score = 0
level = 1
game_on = True

# Power-up & Physics State
shield_active = (selection == "2")
shield_timer = 500 if shield_active else 0
dash_charges = MAX_DASH
coyote_frames = 0

# Boss State
boss_hp = 50
boss_direction = 1

# Object Pools
platforms, hazards, stars, mountains = [], [], [], []

# --- 3. THE WORLD CLASSES ---
class Sprite(turtle.Turtle):
    def __init__(self, shape, color, x, y):
        super().__init__(shape=shape)
        self.penup(); self.color(color); self.goto(x, y)

class Block(Sprite):
    def __init__(self, x, y, w):
        super().__init__("square", "#660708", x, y)
        self.shapesize(1, w/20); self.w = w
        platforms.append(self)

class Hazard(Sprite):
    def __init__(self, x, y):
        super().__init__("triangle", "#ff4d6d", x, y + 20)
        self.setheading(90); hazards.append(self)

# --- 4. THE ACTORS ---
player = Sprite("square", P_COLOR, -150, 0)
player.dy = 0; player.dx = 0; player.dash_cooldown = 0

boss = Sprite("square", "#9b2226", 1000, 150)
boss.shapesize(5, 8); boss.active = False

# Setup Parallax Background
for i in range(5):
    m = Sprite("triangle", "#1a0602", i * 300 - 400, -100)
    m.shapesize(15, 20); mountains.append(m)

for _ in range(25):
    s = Sprite("circle", "white", random.randint(-400, 400), random.randint(-300, 300))
    s.shapesize(0.1, 0.1); stars.append(s)

# --- 5. INPUTS ---
def jump():
    global coyote_frames
    if coyote_frames > 0:
        player.dy = 16; coyote_frames = 0

def dash():
    global dash_charges
    if dash_charges > 0:
        player.setx(player.xcor() + 120); dash_charges -= 1
        if dash_charges == 0: player.dash_cooldown = 80

screen.listen()
screen.onkeypress(jump, "space")
screen.onkeypress(dash, "Shift_L")
screen.onkeypress(lambda: setattr(player, 'dx', P_SPEED), "Right")
screen.onkeypress(lambda: setattr(player, 'dx', -P_SPEED), "Left")
screen.onkeyrelease(lambda: setattr(player, 'dx', 0), "Right")
screen.onkeyrelease(lambda: setattr(player, 'dx', 0), "Left")

Block(0, -200, 600)

# --- 6. MAIN LOOP ---
ui = turtle.Turtle(); ui.hideturtle(); ui.penup(); ui.color("white")

while game_on:
    # A. LEVEL SCALING
    scroll_speed = BASE_SCROLL + (score // 4000)
    if score > 8000 and level == 1: 
        level = 2; screen.bgcolor("#1a1a2e") # Change world look
    
    # B. PARALLAX ENGINE
    for s in stars:
        s.setx(s.xcor() - (scroll_speed * 0.05))
        if s.xcor() < -400: s.setx(400)
    for m in mountains:
        m.setx(m.xcor() - (scroll_speed * 0.15))
        if m.xcor() < -600: m.setx(600)

    # C. BOSS TRIGGER
    if score > 5000 and not boss.active:
        boss.active = True; boss.goto(800, 150)

    # D. COYOTE TIME & GRAVITY
    if coyote_frames > 0: coyote_frames -= 1
    player.dy += GRAVITY
    player.sety(player.ycor() + player.dy)
    player.setx(player.xcor() + player.dx)

    # E. COLLISION (AABB)
    
    on_platform = False
    for p in platforms[:]:
        p.setx(p.xcor() - scroll_speed)
        if abs(player.xcor() - p.xcor()) < (p.w/2 + 15):
            if player.ycor() - 15 < p.ycor() + 10 and player.dy <= 0:
                if player.ycor() > p.ycor():
                    player.sety(p.ycor() + 20); player.dy = 0
                    on_platform = True; coyote_frames = 10 
        if p.xcor() < -600: p.hideturtle(); platforms.remove(p)

    # F. HAZARDS & BOSS LOGIC
    for h in hazards[:]:
        h.setx(h.xcor() - scroll_speed)
        if player.distance(h) < 28:
            if not shield_active: game_on = False
        if h.xcor() < -500: h.hideturtle(); hazards.remove(h)

    if boss.active:
        boss.sety(boss.ycor() + (boss_direction * 3))
        if abs(boss.ycor()) > 220: boss_direction *= -1
        if boss.xcor() > 250: boss.setx(boss.xcor() - 1)
        
        if player.distance(boss) < 85:
            if shield_active:
                boss_hp -= 1; player.dy = 18 # Bounce
            else: game_on = False
        if boss_hp <= 0: boss.active = False; boss.hideturtle(); score += 10000

    # G. PROCEDURAL GENERATION
    if not boss.active and (not platforms or platforms[-1].xcor() < 400):
        nx, ny = 800, random.randint(-180, 50)
        Block(nx, ny, random.randint(200, 450))
        if random.random() < 0.3: Hazard(nx, ny)

    # H. DASH RECHARGE & SHIELD
    if player.dash_cooldown > 0:
        player.dash_cooldown -= 1
        if player.dash_cooldown == 0: dash_charges = MAX_DASH
    
    if shield_active:
        shield_timer -= 1
        player.alpha = 0.5 # Logic for flicker
        if shield_timer <= 0: shield_active = False; player.color(P_COLOR)

    # I. UI & DEATH
    score += 1
    ui.clear(); ui.goto(-370, 260)
    ui.write(f"LVL {level} | SCORE: {score} | DASH: {dash_charges}", font=("Courier", 14, "bold"))
    
    if player.ycor() < -350 or player.xcor() < -410: game_on = False
    screen.update(); time.sleep(0.015)

# --- 7. FINALE ---
ui.goto(0, 0); ui.write("LEGENDARY RUN ENDED", align="center", font=("Courier", 32, "bold"))
screen.update(); time.sleep(2); screen.exitonclick()
