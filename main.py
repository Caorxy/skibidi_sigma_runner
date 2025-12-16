import pygame
import random
import sys
import math

# --- Constants ---
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Colors (Neon/Vaporwave palette)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
NEON_GREEN = (57, 255, 20)
NEON_PURPLE = (176, 38, 255)
NEON_BLUE = (0, 255, 255)
RED = (255, 0, 0)
GOLD = (255, 215, 0)

# Physics
GRAVITY = 0.8
JUMP_FORCE = -15
SCROLL_SPEED = 5

# --- Setup ---
pygame.init()
pygame.mixer.init()
pygame.display.set_caption("SKIBIDI SIGMA RUNNER - OHIO EDITION")
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
clock = pygame.time.Clock()

# Fonts
font_large = pygame.font.SysFont("impact", 50)
font_small = pygame.font.SysFont("comic sans ms", 30)
font_pixel = pygame.font.SysFont("consolas", 20)

# --- Assets ---
def load_image(path, scale_size=None):
    try:
        img = pygame.image.load(path).convert_alpha()
        if scale_size:
            img = pygame.transform.scale(img, scale_size)
        return img
    except Exception as e:
        print(f"Error loading {path}: {e}")
        s = pygame.Surface(scale_size if scale_size else (50, 50))
        s.fill(NEON_GREEN)
        return s

def load_sound(path):
    try:
        return pygame.mixer.Sound(path)
    except:
        return None

# Load Images
try:
    player_img = load_image("assets/player.png", (64, 64))
    obstacle_img = load_image("assets/obstacle.png", (64, 64))
    fanum_img = load_image("assets/fanum_truck.png", (128, 85))
    grimace_img = load_image("assets/grimace.png", (48, 48))
    bg_img = load_image("assets/background.png", (800, 600))
    powerup_img = load_image("assets/powerup.png", (48, 48))
except:
    print("Assets not found, using placeholders.")

# Load Sounds
jump_sfx = load_sound("assets/jump.wav")
land_sfx = load_sound("assets/land.wav")
collect_sfx = load_sound("assets/collect.wav")
die_sfx = load_sound("assets/die.wav")

# Audio State
current_track = "normal"
def play_music(track_type):
    global current_track
    if current_track == track_type and pygame.mixer.music.get_busy():
        return
    
    current_track = track_type
    try:
        if track_type == "normal":
            pygame.mixer.music.load("assets/music.wav")
            pygame.mixer.music.set_volume(0.3)
        # Distinct tracks for distinct powerups
        elif track_type == "rizz": # Disco
            pygame.mixer.music.load("assets/music_disco.wav")
            pygame.mixer.music.set_volume(0.5)
        elif track_type == "mewing": # Heavenly
            pygame.mixer.music.load("assets/music_mewing.wav")
            pygame.mixer.music.set_volume(0.6)
            
        pygame.mixer.music.play(-1)
    except:
        pass

play_music("normal")

# --- Classes ---
class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = player_img
        self.rect = self.image.get_rect()
        self.rect.x = 100
        self.rect.y = SCREEN_HEIGHT - 150
        self.vel_y = 0
        self.jumps_left = 2
        self.invincible_until = 0

    def update(self):
        self.vel_y += GRAVITY
        self.rect.y += self.vel_y

        if self.rect.bottom >= SCREEN_HEIGHT - 50:
            self.rect.bottom = SCREEN_HEIGHT - 50
            if self.vel_y > 0:
                self.vel_y = 0
                self.jumps_left = 2
            
        current_time = pygame.time.get_ticks()
        # Blink only if invincible
        if self.invincible_until > current_time:
            if (current_time // 100) % 2 == 0:
                self.image = pygame.Surface((0,0), pygame.SRCALPHA)
            else:
                self.image = player_img
        else:
            self.image = player_img

    def draw_shield(self, surface):
        if self.invincible_until > pygame.time.get_ticks():
            pygame.draw.circle(surface, GOLD, self.rect.center, 40, 3)

    def jump(self):
        if self.jumps_left > 0:
            self.vel_y = JUMP_FORCE
            self.jumps_left -= 1
            if jump_sfx: jump_sfx.play()

class Obstacle(pygame.sprite.Sprite):
    def __init__(self, speed):
        super().__init__()
        obs_type = random.choice(["TOILET", "TOILET", "FANUM", "GRIMACE"])
        
        if obs_type == "TOILET":
            self.image = obstacle_img
            self.y_offset = 0
        elif obs_type == "FANUM":
            self.image = fanum_img
            self.y_offset = -20
        elif obs_type == "GRIMACE":
            self.image = grimace_img
            self.y_offset = 10
            
        self.rect = self.image.get_rect()
        self.rect.x = SCREEN_WIDTH + random.randint(0, 200)
        self.rect.bottom = SCREEN_HEIGHT - 50 + self.y_offset
        self.speed = speed

    def update(self):
        self.rect.x -= self.speed
        if self.rect.right < 0:
            self.kill()

class PowerUp(pygame.sprite.Sprite):
    def __init__(self, speed):
        super().__init__()
        self.image = powerup_img
        self.rect = self.image.get_rect()
        self.rect.x = SCREEN_WIDTH + random.randint(100, 500)
        self.rect.y = random.randint(SCREEN_HEIGHT - 350, SCREEN_HEIGHT - 200)
        self.speed = speed
        self.type = random.choice(["MEWING", "RIZZ"])

    def update(self):
        self.rect.x -= self.speed
        if self.rect.right < 0:
            self.kill()

# --- Game Functions ---
def draw_text_centered(text, font, color, y_offset=0):
    surface = font.render(text, True, color)
    rect = surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + y_offset))
    screen.blit(surface, rect)

brainrot_terms = ["SKIBIDI", "WHAT THE SIGMA", "L RIZZ", "MOGGED", "GYATT", "OHIO", "FANUM TAX", "GRIMACE", "GOONING", "EDGING STREAK"]

def main():
    running = True
    game_active = False
    
    player = Player()
    player_group = pygame.sprite.GroupSingle(player)
    obstacle_group = pygame.sprite.Group()
    powerup_group = pygame.sprite.Group()

    obstacle_timer = pygame.USEREVENT + 1
    pygame.time.set_timer(obstacle_timer, 1500)
    
    powerup_timer = pygame.USEREVENT + 2
    pygame.time.set_timer(powerup_timer, 5000)

    score = 0
    aura = 0
    bg_x = 0
    game_speed = 5
    score_multiplier = 1
    
    screen_shake = 0
    
    # Powerup State (Exclusive)
    active_powerup_type = None
    active_powerup_until = 0

    while running:
        current_time = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if game_active:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE or event.key == pygame.K_UP:
                        player.jump()
                
                if event.type == obstacle_timer:
                    obstacle_group.add(Obstacle(game_speed))
                
                if event.type == powerup_timer:
                    # ONLY SPAWN IF NO ACTIVE POWERUP
                    if active_powerup_type is None and random.random() < 0.4: 
                        powerup_group.add(PowerUp(game_speed))
            else:
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    game_active = True
                    obstacle_group.empty()
                    powerup_group.empty()
                    player.rect.bottom = SCREEN_HEIGHT - 50
                    score = 0
                    aura = 0
                    game_speed = 5
                    score_multiplier = 1
                    player.invincible_until = 0
                    screen_shake = 0
                    active_powerup_type = None
                    active_powerup_until = 0
                    play_music("normal")

        # --- Game Loop ---
        if game_active:
            # Shake Decay
            if screen_shake > 0: screen_shake -= 1

            # POWERUP EXPIRY Check
            if active_powerup_type and current_time > active_powerup_until:
                active_powerup_type = None
                play_music("normal")
                # Reset effects
                score_multiplier = 1 # Just in case

            # Determine Active Effects
            if active_powerup_type == "RIZZ":
                bg_hue = (current_time // 2) % 360 # Rainbow/Disco
                play_music("rizz")
            elif active_powerup_type == "MEWING":
                bg_hue = 50 # Gold/Yellow static
                play_music("mewing")
            else:
                bg_hue = None

            # Background Drawing
            if bg_hue is not None:
                # Tinted BG
                color = pygame.Color(0, 0, 0)
                color.hsla = (bg_hue, 50, 50, 100)
                screen.fill(color)
                bg_surf = bg_img.copy()
                bg_surf.set_alpha(100)
                screen.blit(bg_surf, (0, 0))
            else:
                # Normal scrolling
                bg_x -= 2
                if bg_x <= -SCREEN_WIDTH: bg_x = 0
                shake_x = random.randint(-screen_shake, screen_shake) if screen_shake > 0 else 0
                shake_y = random.randint(-screen_shake, screen_shake) if screen_shake > 0 else 0
                screen.blit(bg_img, (bg_x + shake_x, 0 + shake_y))
                screen.blit(bg_img, (bg_x + SCREEN_WIDTH + shake_x, 0 + shake_y))

            # Updates
            player_group.update()
            obstacle_group.update()
            powerup_group.update()
            
            score += 1 * score_multiplier
            if score % 500 == 0:
                game_speed += 1
                aura += 1000

            # Collisions
            if player.invincible_until < current_time:
                if pygame.sprite.spritecollide(player, obstacle_group, False):
                    if die_sfx: die_sfx.play()
                    screen_shake = 20
                    game_active = False 
            
            hits = pygame.sprite.spritecollide(player, powerup_group, True)
            for p in hits:
                if collect_sfx: collect_sfx.play()
                screen_shake = 10 
                
                # Activate Powerup (Exclusive)
                active_powerup_type = p.type
                active_powerup_until = current_time + 5000
                
                if p.type == "MEWING":
                    player.invincible_until = active_powerup_until
                    score += 500
                elif p.type == "RIZZ":
                    score_multiplier = 2

            # Draw
            # Draw GLOW behind powerups
            for powerup in powerup_group:
                # Pulsating size
                pulse = (math.sin(current_time * 0.01) + 1) * 5 + 30 
                glow_color = GOLD if powerup.type == "MEWING" else NEON_BLUE
                # Create a glow surface
                glow_surf = pygame.Surface((pulse*2, pulse*2), pygame.SRCALPHA)
                pygame.draw.circle(glow_surf, (*glow_color, 100), (pulse, pulse), pulse)
                screen.blit(glow_surf, (powerup.rect.centerx - pulse, powerup.rect.centery - pulse))

            player_group.draw(screen)
            player.draw_shield(screen)
            obstacle_group.draw(screen)
            powerup_group.draw(screen)

            # UI
            aura_text = font_small.render(f"AURA: {int(score)}", True, WHITE if active_powerup_type else NEON_GREEN)
            screen.blit(aura_text, (20, 20))

            if active_powerup_type:
                 # Main Mode Text logic
                 mode_title = ""
                 desc = ""
                 
                 if active_powerup_type == "MEWING":
                     mode_title = "OHIO MODE" # Invincibility
                     desc = "MEWING STREAK: INVINCIBILITY +500 PTS"
                 elif active_powerup_type == "RIZZ":
                     mode_title = "SIGMA MODE" # Score Boost
                     desc = "RIZZ BOOST: 2X POINTS SPEEDRUN"
                 
                 mod_text = font_large.render(mode_title, True, WHITE)
                 screen.blit(mod_text, (20, 60))
                     
                 desc_text = font_pixel.render(desc, True, WHITE)
                 screen.blit(desc_text, (20, 110))

            # Popups
            if score % 200 < 5:
                term = random.choice(brainrot_terms)
                rot_text = font_large.render(term, True, BLACK if active_powerup_type else NEON_PURPLE)
                screen.blit(rot_text, (random.randint(50, 600), random.randint(50, 400)))

        else:
            screen.fill((30, 30, 45))
            if score == 0:
                draw_text_centered("SKIBIDI SIGMA RUNNER", font_large, NEON_GREEN, -50) # Fixed title
                draw_text_centered("Press SPACE to Start Grinding", font_small, WHITE, 20)
            else:
                draw_text_centered("L RIZZ DETECTED", font_large, RED, -50)
                draw_text_centered(f"Final Aura: {int(score)}", font_small, WHITE, 10)
                draw_text_centered("Press SPACE to Respawn", font_small, NEON_PURPLE, 60)

        pygame.display.update()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
