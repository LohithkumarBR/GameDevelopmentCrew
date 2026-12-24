import pygame
import sys
import random

# Initialize Pygame
pygame.init()

# Screen dimensions
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 450
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Rooftop Runaway: Anime Dash")

# Clock & FPS
clock = pygame.time.Clock()
FPS = 60

# Colors (Cyberpunk / Anime Sunset Vibe)
BG_TOP = (15, 10, 30)
BG_BOTTOM = (50, 20, 60)
ROOF_COLOR = (40, 45, 65)
ROOF_EDGE = (255, 100, 150)
PLAYER_COLOR = (0, 240, 255)
SCARF_COLOR = (255, 50, 150)
OBSTACLE_COLOR = (255, 80, 80)
SLIDE_OBSTACLE_COLOR = (255, 200, 50)
ORB_COLOR = (255, 240, 50)
TEXT_COLOR = (255, 255, 255)

# Fonts
font_small = pygame.font.SysFont("Arial", 20, bold=True)
font_large = pygame.font.SysFont("Arial", 40, bold=True)

# Game Variables
score = 0
high_score = 0
game_speed = 6.0
elapsed_time = 0
game_over = False

# Player Attributes
player_x = 150
player_y = 300
player_width = 30
player_height = 50
player_vy = 0
gravity = 0.8
jump_force = -13.0
is_jumping = False
can_double_jump = False
is_sliding = False
slide_timer = 0

# Procedural World Lists
rooftops = []
obstacles = []
orbs = []

def reset_game():
    global score, game_speed, elapsed_time, game_over, player_y, player_vy, is_jumping, can_double_jump, is_sliding, slide_timer, rooftops, obstacles, orbs
    score = 0
    game_speed = 6.0
    elapsed_time = 0
    game_over = False
    player_y = 300
    player_vy = 0
    is_jumping = False
    can_double_jump = False
    is_sliding = False
    slide_timer = 0
    
    rooftops = []
    obstacles = []
    orbs = []
    
    # Initial starting platform
    rooftops.append({'x': 0, 'y': 350, 'width': 900, 'height': 150})

# Initialize first setup
reset_game()

# Main Game Loop
while True:
    dt = clock.tick(FPS) / 1000.0  # Delta time
    
    # ---------------------------------
    # EVENT HANDLING
    # ---------------------------------
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
            
        if event.type == pygame.KEYDOWN:
            if game_over:
                if event.key == pygame.K_RETURN:
                    reset_game()
            else:
                # Jump / Double Jump
                if event.key == pygame.K_SPACE or event.key == pygame.K_UP:
                    if not is_jumping:
                        player_vy = jump_force
                        is_jumping = True
                        can_double_jump = True
                        is_sliding = False
                    elif can_double_jump:
                        player_vy = jump_force * 0.85
                        can_double_jump = False
                        is_sliding = False
                        
                # Slide
                if event.key == pygame.K_DOWN:
                    if not is_jumping:
                        is_sliding = True
                        slide_timer = 35  # Frames to slide
                    else:
                        # Fast fall / stomp
                        player_vy = 12

    # ---------------------------------
    # UPDATE GAME STATE
    # ---------------------------------
    if not game_over:
        elapsed_time += dt
        score += int(game_speed * 0.5)
        
        # Difficulty scaling every 30 seconds
        game_speed = 6.0 + (elapsed_time // 30) * 1.5
        
        # Slide timer countdown
        if is_sliding:
            slide_timer -= 1
            if slide_timer <= 0:
                is_sliding = False
                
        # Player Physics
        player_vy += gravity
        player_y += player_vy
        
        # Determine current player hit box based on state
        current_height = player_height // 2 if is_sliding else player_height
        current_y = player_y + (player_height // 2) if is_sliding else player_y
        player_rect = pygame.Rect(player_x, current_y, player_width, current_height)
        
        # --- ROOFTOP GENERATION & MANAGEMENT ---
        # Move rooftops
        for roof in rooftops:
            roof['x'] -= game_speed
            
        # Remove off-screen rooftops
        rooftops = [roof for roof in rooftops if roof['x'] + roof['width'] > -100]
        
        # Generate new rooftops if needed
        if len(rooftops) == 0 or rooftops[-1]['x'] + rooftops[-1]['width'] < SCREEN_WIDTH + 300:
            last_roof = rooftops[-1] if rooftops else {'x': SCREEN_WIDTH, 'y': 350, 'width': 400}
            gap = random.randint(80, int(130 + game_speed * 4))
            width = random.randint(300, 700)
            new_x = last_roof['x'] + last_roof['width'] + gap
            
            # Keep building height variation relatively smooth
            new_y = random.randint(320, 380)
            rooftops.append({'x': new_x, 'y': new_y, 'width': width, 'height': SCREEN_HEIGHT - new_y})
            
            # Chance to spawn obstacle or orb on the new roof
            if random.random() < 0.7:
                obs_type = random.choice(['ac', 'slide'])
                obs_x = new_x + random.randint(100, width - 100)
                if obs_type == 'ac':
                    obstacles.append({'x': obs_x, 'y': new_y - 35, 'width': 30, 'height': 35, 'type': 'ac'})
                else:
                    obstacles.append({'x': obs_x, 'y': new_y - 85, 'width': 40, 'height': 20, 'type': 'slide'})
                    
            if random.random() < 0.8:
                for i in range(random.randint(1, 3)):
                    orbs.append({'x': new_x + 50 + (i * 35), 'y': new_y - random.randint(60, 120), 'radius': 8, 'collected': False})

        # --- OBSTACLE & ORB MANAGEMENT ---
        for obs in obstacles:
            obs['x'] -= game_speed
        obstacles = [obs for obs in obstacles if obs['x'] + obs['width'] > -50]
        
        for orb in orbs:
            orb['x'] -= game_speed
        orbs = [orb for orb in orbs if orb['x'] > -50 and not orb['collected']]

        # --- PLATFORM COLLISION ---
        on_platform = False
        for roof in rooftops:
            roof_rect = pygame.Rect(roof['x'], roof['y'], roof['width'], 15) # Only top part is solid
            # Check if player is falling onto the roof from above
            if player_rect.colliderect(roof_rect) and player_vy >= 0 and player_y + current_height - player_vy <= roof['y'] + 10:
                player_y = roof['y'] - current_height
                player_vy = 0
                is_jumping = False
                can_double_jump = False
                on_platform = True
                break
                
        # --- GAP / DEATH CHECK ---
        # If player falls below screen or isn't on any platform while below platform level
        if player_y > SCREEN_HEIGHT:
            game_over = True

        # --- OBSTACLE COLLISION ---
        for obs in obstacles:
            obs_rect = pygame.Rect(obs['x'], obs['y'], obs['width'], obs['height'])
            if player_rect.colliderect(obs_rect):
                game_over = True

        # --- ORB COLLECTION ---
        for orb in orbs:
            orb_rect = pygame.Rect(orb['x'] - orb['radius'], orb['y'] - orb['radius'], orb['radius']*2, orb['radius']*2)
            if player_rect.colliderect(orb_rect):
                orb['collected'] = True
                score += 200

        if score > high_score:
            high_score = score

    # ---------------------------------
    # DRAWING / RENDERING
    # ---------------------------------
    # Background gradient fill (Simulated with horizontal slices or solid block)
    screen.fill(BG_TOP)
    pygame.draw.rect(screen, BG_BOTTOM, (0, SCREEN_HEIGHT // 2, SCREEN_WIDTH, SCREEN_HEIGHT // 2))

    # Draw Rooftops
    for roof in rooftops:
        roof_rect = pygame.Rect(roof['x'], roof['y'], roof['width'], roof['height'])
        pygame.draw.rect(screen, ROOF_COLOR, roof_rect)
        # Neon roof edge line
        pygame.draw.line(screen, ROOF_EDGE, (roof['x'], roof['y']), (roof['x'] + roof['width'], roof['y']), 4)
        
        # Draw windows on buildings for background city aesthetic
        for wx in range(int(roof['x']) + 20, int(roof['x']) + roof['width'] - 30, 40):
            for wy in range(roof['y'] + 30, SCREEN_HEIGHT - 30, 50):
                pygame.draw.rect(screen, (70, 75, 100), (wx, wy, 16, 24))

    # Draw Obstacles
    for obs in obstacles:
        if obs['type'] == 'ac':
            pygame.draw.rect(screen, OBSTACLE_COLOR, (obs['x'], obs['y'], obs['width'], obs['height']), border_radius=4)
            # AC Vents detail
            pygame.draw.line(screen, (200, 50, 50), (obs['x'] + 5, obs['y'] + 10), (obs['x'] + obs['width'] - 5, obs['y'] + 10), 3)
        else:
            # Slide obstacle (Clothesline / Billboard bar)
            pygame.draw.rect(screen, SLIDE_OBSTACLE_COLOR, (obs['x'], obs['y'], obs['width'], obs['height']), border_radius=2)
            pygame.draw.line(screen, (200, 150, 0), (obs['x'], obs['y'] + obs['height']//2), (obs['x'] + obs['width'], obs['y'] + obs['height']//2), 2)

    # Draw Energy Orbs
    for orb in orbs:
        if not orb['collected']:
            pygame.draw.circle(screen, ORB_COLOR, (int(orb['x']), int(orb['y'])), orb['radius'])
            pygame.draw.circle(screen, (255, 255, 255), (int(orb['x']) - 2, int(orb['y']) - 2), 2)

    # Draw Player
    player_draw_rect = pygame.Rect(player_x, current_y, player_width, current_height)
    pygame.draw.rect(screen, PLAYER_COLOR, player_draw_rect, border_radius=6)
    
    # Glowing Scarf / Anime Details
    scarf_start = (player_x, current_y + 10)
    scarf_end = (player_x - 20 - random.randint(0, 10), current_y + 15 + int(player_vy * 0.5))
    pygame.draw.line(screen, SCARF_COLOR, scarf_start, scarf_end, 5)

    # Draw HUD (Score & Speed)
    score_surface = font_small.render(f"SCORE: {score}", True, TEXT_COLOR)
    high_score_surface = font_small.render(f"HIGH SCORE: {high_score}", True, TEXT_COLOR)
    speed_surface = font_small.render(f"SPEED: {int(game_speed)}x", True, TEXT_COLOR)
    
    screen.blit(score_surface, (20, 20))
    screen.blit(high_score_surface, (20, 45))
    screen.blit(speed_surface, (SCREEN_WIDTH - 130, 20))

    # Game Over Screen Overlay
    if game_over:
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 0))
        
        go_text = font_large.render("ROOFTOP RUNAWAY", True, (255, 100, 150))
        sub_text = font_small.render("Press [ENTER] to Retry", True, TEXT_COLOR)
        
        screen.blit(go_text, (SCREEN_WIDTH // 2 - go_text.get_width() // 2, SCREEN_HEIGHT // 2 - 40))
        screen.blit(sub_text, (SCREEN_WIDTH // 2 - sub_text.get_width() // 2, SCREEN_HEIGHT // 2 + 10))

    pygame.display.flip()