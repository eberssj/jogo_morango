import pygame
from pgzero.actor import Actor
from pygame import Rect

WIDTH = 800
HEIGHT = 600
pygame.display.set_mode((WIDTH, HEIGHT))
window = pygame.display.get_wm_info()["window"]
try:
    import ctypes
    ctypes.windll.user32.SetWindowPos(window, 0, 250, 80, 0, 0, 0x0001)
except:
    pass

# Game state
in_menu = True
in_game = False

# Menu assets
menu_background = Actor("fundo", center=(400, 300))
btn_play = Actor("jogar", center=(400, 280))
btn_play.scale = 0.55

btn_sound_on = Actor("som", topleft=(680, 500))
btn_sound_on.scale = 0.65
btn_sound_off = Actor("sem_som", topleft=(680, 500))
btn_sound_off.scale = 0.65

sound_enabled = True

try:
    pygame.mixer.music.load(r"sounds/8bit Betty - Was that away message for me_.mp3")
    pygame.mixer.music.set_volume(0.6)
    pygame.mixer.music.play(-1)
except:
    pass

# Game constants
WORLD_WIDTH = 7200
SCALE = 0.60
LEFT_BOUND = 150
RIGHT_BOUND = WORLD_WIDTH - 100
CAMERA_ZOOM = 0.6
BACKGROUND_COLOR = (252, 219, 179)

# Game variables
score = 0
lives = 3
invincibility_timer = 0
player_dead = False
game_over_timer = 0
victory = False
victory_timer = 0
coins = []

pygame.font.init()
score_font = pygame.font.SysFont("consolas", 36, bold=True)

# Player
player = Actor("heroi_parado", (200, 400))
player.scale = SCALE
player.vx = player.vy = 0
player.on_ground = False
player.alpha = 255

run_frames = ["heroi_andando1", "heroi_andando2"]
run_index = 0
run_timer = 0

GRAVITY = 1200
MOVE_SPEED = 300 / SCALE
JUMP_SPEED = 580 / SCALE
MAX_FALL_SPEED = 1000

# Platforms
PLATFORM_SIZE = 128
GROUND_Y = 550
GRASS_TOLERANCE = 120
platforms = []

for i in range(57):
    x = i * PLATFORM_SIZE
    plat = Actor("plataforma_meiocima", (x, GROUND_Y))
    plat.scale = SCALE
    plat.y = int(GROUND_Y)
    platforms.append(plat)

def create_platform(x, y, length=3):
    for i in range(length):
        px = x + i * PLATFORM_SIZE
        plat = Actor("plataforma_meiocima", (px, y))
        plat.scale = SCALE
        plat.y = int(y)
        platforms.append(plat)

BASE_HEIGHT = GROUND_Y - 180
create_platform(1800, BASE_HEIGHT - 180, 4)
create_platform(2800, BASE_HEIGHT - 360, 5)
create_platform(3800, BASE_HEIGHT - 540, 4)
create_platform(4800, BASE_HEIGHT - 300, 6)

# House (goal)
house = Actor("casa")
house.scale = SCALE * 2.0
house.x = 6600
house.bottom = GROUND_Y - 160

# Enemies
enemies = []

def create_enemy(x, ground_y):
    enemy = Actor("inimigo_parado", (x, ground_y - 100))
    enemy.scale = SCALE
    enemy.bottom = ground_y
    enemy.state = "idle"
    enemy.vx = enemy.vy = 0
    enemy.alpha = 255
    enemy.frame_index = 0
    enemy.frame_timer = 0
    enemies.append(enemy)

create_enemy(1200, GROUND_Y)
create_enemy(2200, BASE_HEIGHT - 180)
create_enemy(3200, BASE_HEIGHT - 360)
create_enemy(4200, BASE_HEIGHT - 540)
create_enemy(5000, GROUND_Y)
create_enemy(1500, GROUND_Y)
create_enemy(3500, BASE_HEIGHT - 360)

# Helper functions
def platform_rect(plat):
    tolerance = GRASS_TOLERANCE * plat.scale
    return Rect(plat.left, plat.top + tolerance, plat.width, plat.height - tolerance)

def player_rect():
    return Rect(player.left, player.top, player.width, player.height)

def enemy_rect(e):
    return Rect(e.left, e.top, e.width, e.height)

ENEMY_SPEED = 120 / SCALE
CHASE_RANGE = 450
enemy_attack_frames = ["inimigo_ataque", "inimigo_ataque2"]

def update_enemies(dt):
    global score, lives, invincibility_timer, player_dead
    if player_dead or victory:
        return

    for enemy in enemies[:]:
        if enemy.state == "dead":
            enemy.y += 80 * dt
            enemy.alpha -= 150 * dt
            if enemy.alpha <= 0:
                enemy.alpha = 0
            continue

        distance = abs(enemy.x - player.x)
        if distance < CHASE_RANGE:
            enemy.state = "chase"
            enemy.vx = ENEMY_SPEED if player.x > enemy.x else -ENEMY_SPEED
            enemy.scale_x = 1 if player.x > enemy.x else -1
            enemy.frame_timer += dt
            if enemy.frame_timer > 0.18:
                enemy.frame_timer = 0
                enemy.frame_index = (enemy.frame_index + 1) % 2
            enemy.image = enemy_attack_frames[enemy.frame_index]
        else:
            enemy.state = "idle"
            enemy.vx = 0
            enemy.image = "inimigo_parado"
            enemy.frame_timer = 0

        enemy.x += enemy.vx * dt

        if player_rect().colliderect(enemy_rect(enemy)):
            pr = player_rect()
            er = enemy_rect(enemy)
            overlap_x = min(pr.right, er.right) - max(pr.left, er.left)
            overlap_y = min(pr.bottom, er.bottom) - max(pr.top, er.top)

            if overlap_x < overlap_y:
                player.x -= overlap_x + 2 if pr.centerx < er.centerx else -(overlap_x + 2)
            else:
                player.y -= overlap_y if pr.centery < er.centery else -overlap_y

            if player.vy > 200 and player.bottom <= enemy.top + 30:
                enemy.state = "dead"
                enemy.image = "inimigo_morto"
                enemy.vx = enemy.vy = 0
                coins.append(Coin(enemy.x, enemy.y - 40))
                score += 100
                player.vy = -320
            elif invincibility_timer <= 0:
                lives -= 1
                invincibility_timer = 2.0
                player.vx = -450 if player.x < enemy.x else 450
                if lives <= 0:
                    player_dead = True
                    player.image = "heroi_morto"
                    player.vy = -200
                    player.vx = 0

        enemy.vy += GRAVITY * dt
        if enemy.vy > MAX_FALL_SPEED:
            enemy.vy = MAX_FALL_SPEED
        enemy.y += enemy.vy * dt
        for plat in platforms:
            if enemy_rect(enemy).colliderect(platform_rect(plat)) and enemy.vy > 0:
                enemy.bottom = platform_rect(plat).top - 1
                enemy.vy = 0

class Coin:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.vy = -320
        self.alpha = 255

    def update(self, dt):
        self.y += self.vy * dt
        self.vy += 800 * dt
        self.alpha -= 100 * dt
        if self.alpha < 0:
            self.alpha = 0

    def draw(self, surface, cam_x, cam_y):
        if self.alpha <= 0:
            return
        img = images.moeda.copy()
        img.set_alpha(int(self.alpha))
        surface.blit(img, (self.x - cam_x - 32, self.y - cam_y - 32))

camera_x = 0
camera_y = -250

def update(dt):
    global in_menu, in_game, run_index, run_timer, camera_x, camera_y
    global invincibility_timer, game_over_timer, victory, victory_timer

    if in_menu:
        if btn_play.collidepoint(pygame.mouse.get_pos()):
            btn_play.scale = 0.60
        else:
            btn_play.scale = 0.55
        return

    if player_dead:
        player.vy += GRAVITY * dt
        player.y += player.vy * dt
        player.alpha -= 80 * dt
        if player.alpha < 0:
            player.alpha = 0
        game_over_timer += dt
        for coin in coins[:]:
            coin.update(dt)
            if coin.alpha <= 0:
                coins.remove(coin)
        return

    if victory:
        victory_timer += dt
        for coin in coins[:]:
            coin.update(dt)
            if coin.alpha <= 0:
                coins.remove(coin)
        return

    player.vx = 0
    if keyboard.a:
        player.vx = -MOVE_SPEED
    if keyboard.d:
        player.vx = MOVE_SPEED
    if (keyboard.w or keyboard.space) and player.on_ground:
        player.vy = -JUMP_SPEED
        player.on_ground = False

    if abs(player.vx) > 10:
        run_timer += dt
        if run_timer > 0.12:
            run_timer = 0
            run_index = (run_index + 1) % len(run_frames)
        player.image = run_frames[run_index]
        player.scale_x = -1 if player.vx < 0 else 1
    else:
        player.image = "heroi_parado"
        player.scale_x = 1

    player.vy += GRAVITY * dt
    if player.vy > MAX_FALL_SPEED:
        player.vy = MAX_FALL_SPEED

    player.x += player.vx * dt
    resolve_horizontal_collisions()
    player.x = max(LEFT_BOUND, min(player.x, RIGHT_BOUND))

    player.on_ground = False
    player.y += player.vy * dt
    resolve_vertical_collisions()

    render_w = WIDTH / CAMERA_ZOOM
    render_h = HEIGHT / CAMERA_ZOOM
    target_x = player.x - render_w * 0.5
    target_x = max(0, min(target_x, WORLD_WIDTH - render_w))
    camera_x += (target_x - camera_x) * 0.12

    target_y = -250
    if player.y < GROUND_Y - 250:
        target_y = player.y - render_h * 0.55
    camera_y += (target_y - camera_y) * 0.1
    camera_y = max(-700, min(camera_y, -100))

    if invincibility_timer > 0:
        invincibility_timer -= dt
        player.alpha = 120 if int(invincibility_timer * 15) % 2 else 255
    else:
        player.alpha = 255

    update_enemies(dt)
    for coin in coins[:]:
        coin.update(dt)
        if coin.alpha <= 0:
            coins.remove(coin)

    if not victory and player.x >= 6670:
        victory = True
        victory_timer = 0

def resolve_horizontal_collisions():
    pr = player_rect()
    for plat in platforms:
        pl = platform_rect(plat)
        if pr.colliderect(pl):
            if player.vx > 0:
                player.right = pl.left
            if player.vx < 0:
                player.left = pl.right

def resolve_vertical_collisions():
    pr = player_rect()
    for plat in platforms:
        pl = platform_rect(plat)
        if pr.colliderect(pl):
            if player.vy > 0:
                player.bottom = pl.top - 1
                player.vy = 0
                player.on_ground = True
            if player.vy < 0:
                player.top = pl.bottom
                player.vy = 0

def on_mouse_down(pos):
    global in_menu, in_game, sound_enabled

    if in_menu:
        if btn_play.collidepoint(pos):
            pygame.mixer.music.stop()
            in_menu = False
            in_game = True
        if btn_sound_on.collidepoint(pos) or btn_sound_off.collidepoint(pos):
            sound_enabled = not sound_enabled
            if sound_enabled:
                pygame.mixer.music.unpause()
            else:
                pygame.mixer.music.pause()

def draw():
    if in_menu:
        screen.blit("fundo", (0, 0))
        btn_play.draw()
        (btn_sound_on if sound_enabled else btn_sound_off).draw()
        return

    render_w = int(WIDTH / CAMERA_ZOOM)
    render_h = int(HEIGHT / CAMERA_ZOOM)
    world_surface = pygame.Surface((render_w, render_h))
    world_surface.fill(BACKGROUND_COLOR)

    sky = images.ceu
    for dx in [-1, 0, 1]:
        for dy in [-1, 0, 1]:
            world_surface.blit(sky,
                (dx * sky.get_width() - camera_x * 0.3,
                 dy * sky.get_height() - camera_y * 0.1))

    for plat in platforms:
        world_surface.blit(images.load(plat.image), (plat.x - camera_x, plat.y - camera_y))

    for coin in coins:
        coin.draw(world_surface, camera_x, camera_y)

    for enemy in enemies:
        img = images.load(enemy.image)
        img.set_alpha(int(enemy.alpha))
        world_surface.blit(img, (enemy.x - camera_x, enemy.y - camera_y))

    world_surface.blit(images.casa, (house.x - camera_x, house.y - camera_y))

    player_img = images.load(player.image)
    player_img.set_alpha(int(player.alpha))
    world_surface.blit(player_img, (player.x - camera_x, player.y - camera_y))

    screen.blit(pygame.transform.smoothscale(world_surface, (WIDTH, HEIGHT)), (0, 0))

    if score_font:
        text = score_font.render(f"Score: {score}", True, (13, 31, 46))
        screen.blit(text, (22, 18))
        screen.blit(score_font.render(f"Score: {score}", True, (0, 0, 0)), (24, 20))

    for i in range(lives):
        heart = pygame.transform.scale(images.vida, (50, 50))
        screen.blit(heart, (25 + i * 60, 70))

    if player_dead and game_over_timer > 3:
        screen.blit(pygame.transform.scale(images.gameover, (WIDTH, HEIGHT)), (0, 0))

    if victory and victory_timer > 1:
        screen.blit(pygame.transform.scale(images.fim, (WIDTH, HEIGHT)), (0, 0))