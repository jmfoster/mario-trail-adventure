import pygame
import random
import sys

pygame.init()

SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 768
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
PINK = (255, 192, 203)
BROWN = (139, 69, 19)
ORANGE = (255, 165, 0)
DARK_GREEN = (0, 100, 0)
TAN = (210, 180, 140)

class GameState:
    MENU = "menu"
    CHARACTER_SELECT = "character_select"
    STEED_SELECT = "steed_select"
    WAGON_SELECT = "wagon_select"
    SUPPLIES = "supplies"
    TRAIL = "trail"
    TOWN = "town"
    HUNTING = "hunting"
    EVENT = "event"
    GAME_OVER = "game_over"
    WIN = "win"

class Character:
    def __init__(self, name, health=100, skill=50, color=(255, 255, 255)):
        self.name = name
        self.health = health
        self.skill = skill
        self.alive = True
        self.color = color

    def damage(self, amount):
        self.health -= amount
        if self.health <= 0:
            self.alive = False
            self.health = 0

class Steed:
    def __init__(self, name, speed, strength, cost, food_consumption):
        self.name = name
        self.speed = speed
        self.strength = strength
        self.cost = cost
        self.food_consumption = food_consumption

class Wagon:
    def __init__(self, name, speed_modifier, capacity, weight):
        self.name = name
        self.speed_modifier = speed_modifier
        self.capacity = capacity
        self.weight = weight

class Goomba:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.size = 30
        self.speed_x = random.uniform(-2, 2)
        self.speed_y = random.uniform(-2, 2)
        self.alive = True

    def update(self):
        if self.alive:
            self.x += self.speed_x
            self.y += self.speed_y

            # Bounce off screen edges
            if self.x < 0 or self.x > SCREEN_WIDTH - self.size:
                self.speed_x *= -1
            if self.y < 100 or self.y > SCREEN_HEIGHT - self.size:  # Keep below hunting UI
                self.speed_y *= -1

            # Keep in bounds
            self.x = max(0, min(SCREEN_WIDTH - self.size, self.x))
            self.y = max(100, min(SCREEN_HEIGHT - self.size, self.y))

    def draw(self, screen):
        if self.alive:
            # Brown Goomba body
            pygame.draw.ellipse(screen, BROWN, (self.x, self.y, self.size, self.size))
            pygame.draw.ellipse(screen, BLACK, (self.x, self.y, self.size, self.size), 2)

            # Angry eyes
            eye_size = self.size // 8
            eye_y = self.y + self.size // 3
            pygame.draw.circle(screen, WHITE, (self.x + self.size//3, eye_y), eye_size)
            pygame.draw.circle(screen, BLACK, (self.x + self.size//3, eye_y), eye_size//2)
            pygame.draw.circle(screen, WHITE, (self.x + 2*self.size//3, eye_y), eye_size)
            pygame.draw.circle(screen, BLACK, (self.x + 2*self.size//3, eye_y), eye_size//2)

            # Angry eyebrows
            pygame.draw.line(screen, BLACK,
                           (self.x + self.size//3 - eye_size, eye_y - eye_size//2),
                           (self.x + self.size//3 + eye_size//2, eye_y - eye_size), 2)
            pygame.draw.line(screen, BLACK,
                           (self.x + 2*self.size//3 - eye_size//2, eye_y - eye_size),
                           (self.x + 2*self.size//3 + eye_size, eye_y - eye_size//2), 2)

            # Fangs
            fang_y = self.y + 2*self.size//3
            pygame.draw.polygon(screen, WHITE, [
                (self.x + self.size//3, fang_y),
                (self.x + self.size//3 - self.size//12, fang_y + self.size//8),
                (self.x + self.size//3 + self.size//12, fang_y + self.size//8)
            ])
            pygame.draw.polygon(screen, WHITE, [
                (self.x + 2*self.size//3, fang_y),
                (self.x + 2*self.size//3 - self.size//12, fang_y + self.size//8),
                (self.x + 2*self.size//3 + self.size//12, fang_y + self.size//8)
            ])

    def is_clicked(self, mouse_x, mouse_y):
        return (self.alive and
                self.x <= mouse_x <= self.x + self.size and
                self.y <= mouse_y <= self.y + self.size)

class MarioTrailGame:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Mario Trail Adventure")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)

        self.state = GameState.MENU
        self.money = 1000
        self.food = 0
        self.ammunition = 0
        self.distance = 0
        self.target_distance = 3000  # Distance to Mushroom Kingdom
        self.towns_reached = 0

        # Initialize characters with colors
        self.characters = [
            Character("Mario", 100, 70, RED),
            Character("Luigi", 100, 60, GREEN),
            Character("Princess Peach", 100, 50, PINK),
            Character("Captain Toad", 100, 80, BLUE)
        ]

        # Secret characters (unlocked with up arrow)
        self.secret_characters = [
            Character("Bowser", 150, 90, DARK_GREEN),
            Character("Bowser Jr.", 120, 75, ORANGE)
        ]
        self.secrets_unlocked = False

        # Initialize steeds
        self.steeds = [
            Steed("Bull Rush", 80, 90, 500, 3),
            Steed("Yoshi", 60, 60, 200, 2)
        ]

        # Secret steed (unlocked with down arrow)
        self.secret_steed = Steed("Cow", 100, 120, 100, 1)  # Fast, strong, cheap, efficient
        self.secret_steed_unlocked = False

        # Initialize wagons
        self.wagons = [
            Wagon("Mini Wagon", 1.2, 1000, 200),
            Wagon("Mega Wagon", 0.8, 3000, 800)
        ]

        # Secret wagon (unlocked with right arrow)
        self.secret_wagon = Wagon("Engineless Kart", 1.5, 5000, 50)  # Fastest, highest capacity, lightest
        self.secret_wagon_unlocked = False

        self.selected_steed = None
        self.selected_wagon = None

        # Hunting variables
        self.goombas = []
        self.goomba_spawn_timer = 0

        # Event tracking
        self.event_results = []

        # Secret Fire Flower (unlocked with left arrow in supplies)
        self.secret_fire_flower = False
        self.secret_fire_flower_unlocked = False
        self.has_infinite_ammo = False

        # Game events
        self.events = [
            "Earthquake shakes the ground!",
            "Wildfire blocks the path!",
            "Tornado spotted ahead!",
            "Stampede of Goombas!",
            "River crossing required!",
            "Someone has dysentery!",
            "Broken wagon wheel!",
            "Lost on the trail!"
        ]

        self.running = True

    def draw_text(self, text, x, y, color=BLACK, font=None):
        if font is None:
            font = self.font
        text_surface = font.render(text, True, color)
        self.screen.blit(text_surface, (x, y))

    def draw_character_portrait(self, character, x, y, size=50):
        # Draw detailed character portraits based on character name
        if character.name == "Mario":
            self.draw_mario_portrait(x, y, size, character.alive)
        elif character.name == "Luigi":
            self.draw_luigi_portrait(x, y, size, character.alive)
        elif character.name == "Princess Peach":
            self.draw_peach_portrait(x, y, size, character.alive)
        elif character.name == "Captain Toad":
            self.draw_toad_portrait(x, y, size, character.alive)
        elif character.name == "Bowser":
            self.draw_bowser_portrait(x, y, size, character.alive)
        elif character.name == "Bowser Jr.":
            self.draw_bowser_jr_portrait(x, y, size, character.alive)

    def draw_mario_portrait(self, x, y, size, alive):
        # Face (skin color)
        face_color = (255, 220, 177) if alive else (150, 150, 150)
        pygame.draw.circle(self.screen, face_color, (x + size//2, y + size//2), size//2)
        pygame.draw.circle(self.screen, BLACK, (x + size//2, y + size//2), size//2, 2)

        # Red hat
        hat_color = RED if alive else (100, 0, 0)
        pygame.draw.ellipse(self.screen, hat_color, (x + size//8, y, 3*size//4, size//2))
        pygame.draw.circle(self.screen, hat_color, (x + size//2, y + size//4), size//3)

        # Hat emblem (M)
        if size > 30:
            self.draw_text("M", x + size//2 - 5, y + size//6, WHITE, self.small_font)

        # Mustache (brown)
        mustache_y = y + size//2 + size//8
        pygame.draw.ellipse(self.screen, BROWN, (x + size//4, mustache_y, size//2, size//8))

        # Eyes
        if alive:
            pygame.draw.circle(self.screen, WHITE, (x + size//3, y + size//3), size//12)
            pygame.draw.circle(self.screen, BLACK, (x + size//3, y + size//3), size//16)
            pygame.draw.circle(self.screen, WHITE, (x + 2*size//3, y + size//3), size//12)
            pygame.draw.circle(self.screen, BLACK, (x + 2*size//3, y + size//3), size//16)
        else:
            # X eyes for dead
            pygame.draw.line(self.screen, BLACK, (x + size//3 - size//16, y + size//3 - size//16),
                           (x + size//3 + size//16, y + size//3 + size//16), 2)
            pygame.draw.line(self.screen, BLACK, (x + size//3 + size//16, y + size//3 - size//16),
                           (x + size//3 - size//16, y + size//3 + size//16), 2)
            pygame.draw.line(self.screen, BLACK, (x + 2*size//3 - size//16, y + size//3 - size//16),
                           (x + 2*size//3 + size//16, y + size//3 + size//16), 2)
            pygame.draw.line(self.screen, BLACK, (x + 2*size//3 + size//16, y + size//3 - size//16),
                           (x + 2*size//3 - size//16, y + size//3 + size//16), 2)

        # Nose
        nose_color = (255, 200, 160) if alive else (120, 120, 120)
        pygame.draw.circle(self.screen, nose_color, (x + size//2, y + size//2), size//16)

        # Mouth
        if alive:
            pygame.draw.arc(self.screen, BLACK, (x + size//3, y + 2*size//3 - size//8, size//3, size//4), 0, 3.14, 2)

    def draw_luigi_portrait(self, x, y, size, alive):
        # Face (skin color)
        face_color = (255, 220, 177) if alive else (150, 150, 150)
        pygame.draw.circle(self.screen, face_color, (x + size//2, y + size//2), size//2)
        pygame.draw.circle(self.screen, BLACK, (x + size//2, y + size//2), size//2, 2)

        # Green hat
        hat_color = GREEN if alive else (0, 100, 0)
        pygame.draw.ellipse(self.screen, hat_color, (x + size//8, y, 3*size//4, size//2))
        pygame.draw.circle(self.screen, hat_color, (x + size//2, y + size//4), size//3)

        # Hat emblem (L)
        if size > 30:
            self.draw_text("L", x + size//2 - 5, y + size//6, WHITE, self.small_font)

        # Mustache (brown) - longer than Mario's
        mustache_y = y + size//2 + size//8
        pygame.draw.ellipse(self.screen, BROWN, (x + size//6, mustache_y, 2*size//3, size//8))

        # Eyes (larger than Mario's)
        if alive:
            pygame.draw.circle(self.screen, WHITE, (x + size//3, y + size//3), size//10)
            pygame.draw.circle(self.screen, BLACK, (x + size//3, y + size//3), size//14)
            pygame.draw.circle(self.screen, WHITE, (x + 2*size//3, y + size//3), size//10)
            pygame.draw.circle(self.screen, BLACK, (x + 2*size//3, y + size//3), size//14)
        else:
            # X eyes for dead
            pygame.draw.line(self.screen, BLACK, (x + size//3 - size//12, y + size//3 - size//12),
                           (x + size//3 + size//12, y + size//3 + size//12), 2)
            pygame.draw.line(self.screen, BLACK, (x + size//3 + size//12, y + size//3 - size//12),
                           (x + size//3 - size//12, y + size//3 + size//12), 2)
            pygame.draw.line(self.screen, BLACK, (x + 2*size//3 - size//12, y + size//3 - size//12),
                           (x + 2*size//3 + size//12, y + size//3 + size//12), 2)
            pygame.draw.line(self.screen, BLACK, (x + 2*size//3 + size//12, y + size//3 - size//12),
                           (x + 2*size//3 - size//12, y + size//3 + size//12), 2)

        # Nose (longer than Mario's)
        nose_color = (255, 200, 160) if alive else (120, 120, 120)
        pygame.draw.ellipse(self.screen, nose_color, (x + size//2 - size//20, y + size//2 - size//20, size//10, size//12))

        # Mouth
        if alive:
            pygame.draw.arc(self.screen, BLACK, (x + size//3, y + 2*size//3 - size//8, size//3, size//4), 0, 3.14, 2)

    def draw_peach_portrait(self, x, y, size, alive):
        # Face (skin color)
        face_color = (255, 220, 177) if alive else (150, 150, 150)
        pygame.draw.circle(self.screen, face_color, (x + size//2, y + size//2), size//2)
        pygame.draw.circle(self.screen, BLACK, (x + size//2, y + size//2), size//2, 2)

        # Blonde hair
        hair_color = YELLOW if alive else (150, 150, 0)
        # Hair sides
        pygame.draw.ellipse(self.screen, hair_color, (x, y + size//6, size//3, size//2))
        pygame.draw.ellipse(self.screen, hair_color, (x + 2*size//3, y + size//6, size//3, size//2))
        # Hair top
        pygame.draw.ellipse(self.screen, hair_color, (x + size//6, y, 2*size//3, size//3))

        # Crown (golden)
        crown_color = YELLOW if alive else (100, 100, 0)
        crown_y = y + size//12
        # Crown base
        pygame.draw.rect(self.screen, crown_color, (x + size//4, crown_y, size//2, size//12))
        # Crown points
        points = [
            (x + size//4, crown_y),
            (x + size//3, crown_y - size//12),
            (x + size//2, crown_y - size//8),
            (x + 2*size//3, crown_y - size//12),
            (x + 3*size//4, crown_y)
        ]
        pygame.draw.polygon(self.screen, crown_color, points)
        pygame.draw.polygon(self.screen, BLACK, points, 1)

        # Jewel on crown
        if size > 30:
            pygame.draw.circle(self.screen, PINK, (x + size//2, crown_y - size//16), size//24)

        # Eyes (larger, more feminine)
        if alive:
            pygame.draw.ellipse(self.screen, WHITE, (x + size//3 - size//16, y + size//3, size//8, size//12))
            pygame.draw.circle(self.screen, BLUE, (x + size//3, y + size//3 + size//24), size//20)
            pygame.draw.ellipse(self.screen, WHITE, (x + 2*size//3 - size//16, y + size//3, size//8, size//12))
            pygame.draw.circle(self.screen, BLUE, (x + 2*size//3, y + size//3 + size//24), size//20)
            # Eyelashes
            pygame.draw.line(self.screen, BLACK, (x + size//3 - size//20, y + size//3 - size//24),
                           (x + size//3 - size//16, y + size//3 - size//20), 1)
            pygame.draw.line(self.screen, BLACK, (x + 2*size//3 + size//20, y + size//3 - size//24),
                           (x + 2*size//3 + size//16, y + size//3 - size//20), 1)
        else:
            # X eyes for dead
            pygame.draw.line(self.screen, BLACK, (x + size//3 - size//16, y + size//3 - size//16),
                           (x + size//3 + size//16, y + size//3 + size//16), 2)
            pygame.draw.line(self.screen, BLACK, (x + size//3 + size//16, y + size//3 - size//16),
                           (x + size//3 - size//16, y + size//3 + size//16), 2)
            pygame.draw.line(self.screen, BLACK, (x + 2*size//3 - size//16, y + size//3 - size//16),
                           (x + 2*size//3 + size//16, y + size//3 + size//16), 2)
            pygame.draw.line(self.screen, BLACK, (x + 2*size//3 + size//16, y + size//3 - size//16),
                           (x + 2*size//3 - size//16, y + size//3 + size//16), 2)

        # Small nose
        nose_color = (255, 200, 160) if alive else (120, 120, 120)
        pygame.draw.circle(self.screen, nose_color, (x + size//2, y + size//2), size//20)

        # Lipstick (pink lips)
        if alive:
            pygame.draw.ellipse(self.screen, PINK, (x + size//2 - size//12, y + 2*size//3, size//6, size//12))

        # Mouth
        if alive:
            pygame.draw.arc(self.screen, BLACK, (x + size//3, y + 2*size//3 - size//12, size//3, size//6), 0, 3.14, 1)

    def draw_toad_portrait(self, x, y, size, alive):
        # Face (skin color)
        face_color = (255, 220, 177) if alive else (150, 150, 150)
        pygame.draw.circle(self.screen, face_color, (x + size//2, y + size//2), size//2)
        pygame.draw.circle(self.screen, BLACK, (x + size//2, y + size//2), size//2, 2)

        # Blue vest/shirt
        vest_color = BLUE if alive else (0, 0, 100)
        pygame.draw.ellipse(self.screen, vest_color, (x + size//4, y + 2*size//3, size//2, size//3))

        # White mushroom cap with red spots
        cap_color = WHITE if alive else (200, 200, 200)
        spot_color = RED if alive else (100, 0, 0)

        # Cap shape
        pygame.draw.ellipse(self.screen, cap_color, (x + size//6, y - size//12, 2*size//3, size//2))
        pygame.draw.ellipse(self.screen, BLACK, (x + size//6, y - size//12, 2*size//3, size//2), 2)

        # Red spots on cap
        pygame.draw.circle(self.screen, spot_color, (x + size//3, y + size//8), size//16)
        pygame.draw.circle(self.screen, spot_color, (x + 2*size//3, y + size//6), size//20)
        pygame.draw.circle(self.screen, spot_color, (x + size//2, y + size//12), size//24)

        # Headlamp (distinctive Toad feature)
        lamp_color = YELLOW if alive else (100, 100, 0)
        pygame.draw.circle(self.screen, lamp_color, (x + size//2, y + size//8), size//16)
        pygame.draw.circle(self.screen, WHITE, (x + size//2, y + size//8), size//20)
        pygame.draw.circle(self.screen, BLACK, (x + size//2, y + size//8), size//16, 1)

        # Eyes (large, round)
        if alive:
            pygame.draw.circle(self.screen, WHITE, (x + size//3, y + size//3), size//10)
            pygame.draw.circle(self.screen, BLACK, (x + size//3, y + size//3), size//16)
            pygame.draw.circle(self.screen, WHITE, (x + 2*size//3, y + size//3), size//10)
            pygame.draw.circle(self.screen, BLACK, (x + 2*size//3, y + size//3), size//16)
        else:
            # X eyes for dead
            pygame.draw.line(self.screen, BLACK, (x + size//3 - size//12, y + size//3 - size//12),
                           (x + size//3 + size//12, y + size//3 + size//12), 2)
            pygame.draw.line(self.screen, BLACK, (x + size//3 + size//12, y + size//3 - size//12),
                           (x + size//3 - size//12, y + size//3 + size//12), 2)
            pygame.draw.line(self.screen, BLACK, (x + 2*size//3 - size//12, y + size//3 - size//12),
                           (x + 2*size//3 + size//12, y + size//3 + size//12), 2)
            pygame.draw.line(self.screen, BLACK, (x + 2*size//3 + size//12, y + size//3 - size//12),
                           (x + 2*size//3 - size//12, y + size//3 + size//12), 2)

        # Small nose
        nose_color = (255, 200, 160) if alive else (120, 120, 120)
        pygame.draw.circle(self.screen, nose_color, (x + size//2, y + size//2), size//20)

        # Mouth (cheerful expression)
        if alive:
            pygame.draw.arc(self.screen, BLACK, (x + size//3, y + 2*size//3 - size//8, size//3, size//4), 0, 3.14, 2)

    def draw_bowser_portrait(self, x, y, size, alive):
        # Face (green/tan skin)
        face_color = TAN if alive else (150, 150, 150)
        pygame.draw.circle(self.screen, face_color, (x + size//2, y + size//2), size//2)
        pygame.draw.circle(self.screen, BLACK, (x + size//2, y + size//2), size//2, 2)

        # Green shell/body on sides
        shell_color = DARK_GREEN if alive else (0, 50, 0)
        pygame.draw.ellipse(self.screen, shell_color, (x, y + size//3, size//4, size//2))
        pygame.draw.ellipse(self.screen, shell_color, (x + 3*size//4, y + size//3, size//4, size//2))

        # Spiky shell details
        spike_color = YELLOW if alive else (100, 100, 0)
        # Left spikes
        pygame.draw.polygon(self.screen, spike_color, [
            (x + size//8, y + size//2),
            (x, y + size//2 - size//12),
            (x + size//12, y + size//2 + size//12)
        ])
        # Right spikes
        pygame.draw.polygon(self.screen, spike_color, [
            (x + 7*size//8, y + size//2),
            (x + size, y + size//2 - size//12),
            (x + 11*size//12, y + size//2 + size//12)
        ])

        # Horns on head
        horn_color = WHITE if alive else (200, 200, 200)
        pygame.draw.polygon(self.screen, horn_color, [
            (x + size//3, y + size//8),
            (x + size//3 - size//16, y + size//4),
            (x + size//3 + size//16, y + size//4)
        ])
        pygame.draw.polygon(self.screen, horn_color, [
            (x + 2*size//3, y + size//8),
            (x + 2*size//3 - size//16, y + size//4),
            (x + 2*size//3 + size//16, y + size//4)
        ])

        # Red hair/mane
        hair_color = RED if alive else (100, 0, 0)
        pygame.draw.ellipse(self.screen, hair_color, (x + size//4, y, size//2, size//3))

        # Menacing eyes
        if alive:
            pygame.draw.circle(self.screen, RED, (x + size//3, y + size//3), size//12)
            pygame.draw.circle(self.screen, BLACK, (x + size//3, y + size//3), size//16)
            pygame.draw.circle(self.screen, RED, (x + 2*size//3, y + size//3), size//12)
            pygame.draw.circle(self.screen, BLACK, (x + 2*size//3, y + size//3), size//16)
            # Angry eyebrows
            pygame.draw.line(self.screen, BLACK,
                           (x + size//3 - size//12, y + size//3 - size//12),
                           (x + size//3 + size//12, y + size//3 - size//8), 3)
            pygame.draw.line(self.screen, BLACK,
                           (x + 2*size//3 - size//12, y + size//3 - size//8),
                           (x + 2*size//3 + size//12, y + size//3 - size//12), 3)
        else:
            # X eyes for dead
            pygame.draw.line(self.screen, BLACK, (x + size//3 - size//12, y + size//3 - size//12),
                           (x + size//3 + size//12, y + size//3 + size//12), 2)
            pygame.draw.line(self.screen, BLACK, (x + size//3 + size//12, y + size//3 - size//12),
                           (x + size//3 - size//12, y + size//3 + size//12), 2)
            pygame.draw.line(self.screen, BLACK, (x + 2*size//3 - size//12, y + size//3 - size//12),
                           (x + 2*size//3 + size//12, y + size//3 + size//12), 2)
            pygame.draw.line(self.screen, BLACK, (x + 2*size//3 + size//12, y + size//3 - size//12),
                           (x + 2*size//3 - size//12, y + size//3 + size//12), 2)

        # Large nose
        nose_color = (255, 200, 160) if alive else (120, 120, 120)
        pygame.draw.ellipse(self.screen, nose_color, (x + size//2 - size//12, y + size//2 - size//16, size//6, size//8))

        # Fierce mouth with fangs
        if alive:
            pygame.draw.arc(self.screen, BLACK, (x + size//3, y + 2*size//3 - size//8, size//3, size//4), 3.14, 6.28, 3)
            # Fangs
            pygame.draw.polygon(self.screen, WHITE, [
                (x + size//3 + size//8, y + 2*size//3),
                (x + size//3 + size//12, y + 2*size//3 + size//12),
                (x + size//3 + size//6, y + 2*size//3 + size//12)
            ])
            pygame.draw.polygon(self.screen, WHITE, [
                (x + 2*size//3 - size//8, y + 2*size//3),
                (x + 2*size//3 - size//6, y + 2*size//3 + size//12),
                (x + 2*size//3 - size//12, y + 2*size//3 + size//12)
            ])

    def draw_bowser_jr_portrait(self, x, y, size, alive):
        # Face (lighter tan skin)
        face_color = (255, 230, 200) if alive else (150, 150, 150)
        pygame.draw.circle(self.screen, face_color, (x + size//2, y + size//2), size//2)
        pygame.draw.circle(self.screen, BLACK, (x + size//2, y + size//2), size//2, 2)

        # Orange bandana/mask around head
        bandana_color = ORANGE if alive else (150, 80, 0)
        pygame.draw.ellipse(self.screen, bandana_color, (x + size//6, y + size//4, 2*size//3, size//6))

        # Small horns (like dad's)
        horn_color = WHITE if alive else (200, 200, 200)
        pygame.draw.polygon(self.screen, horn_color, [
            (x + size//3, y + size//6),
            (x + size//3 - size//20, y + size//3),
            (x + size//3 + size//20, y + size//3)
        ])
        pygame.draw.polygon(self.screen, horn_color, [
            (x + 2*size//3, y + size//6),
            (x + 2*size//3 - size//20, y + size//3),
            (x + 2*size//3 + size//20, y + size//3)
        ])

        # Blue hair (different from Bowser's red)
        hair_color = BLUE if alive else (0, 0, 100)
        pygame.draw.ellipse(self.screen, hair_color, (x + size//3, y, size//3, size//4))

        # Mischievous eyes
        if alive:
            pygame.draw.circle(self.screen, WHITE, (x + size//3, y + size//3), size//10)
            pygame.draw.circle(self.screen, BLACK, (x + size//3, y + size//3), size//16)
            pygame.draw.circle(self.screen, WHITE, (x + 2*size//3, y + size//3), size//10)
            pygame.draw.circle(self.screen, BLACK, (x + 2*size//3, y + size//3), size//16)
            # Playful eyebrows (less angry than Bowser)
            pygame.draw.line(self.screen, BLACK,
                           (x + size//3 - size//16, y + size//3 - size//16),
                           (x + size//3 + size//16, y + size//3 - size//12), 2)
            pygame.draw.line(self.screen, BLACK,
                           (x + 2*size//3 - size//16, y + size//3 - size//12),
                           (x + 2*size//3 + size//16, y + size//3 - size//16), 2)
        else:
            # X eyes for dead
            pygame.draw.line(self.screen, BLACK, (x + size//3 - size//12, y + size//3 - size//12),
                           (x + size//3 + size//12, y + size//3 + size//12), 2)
            pygame.draw.line(self.screen, BLACK, (x + size//3 + size//12, y + size//3 - size//12),
                           (x + size//3 - size//12, y + size//3 + size//12), 2)
            pygame.draw.line(self.screen, BLACK, (x + 2*size//3 - size//12, y + size//3 - size//12),
                           (x + 2*size//3 + size//12, y + size//3 + size//12), 2)
            pygame.draw.line(self.screen, BLACK, (x + 2*size//3 + size//12, y + size//3 - size//12),
                           (x + 2*size//3 - size//12, y + size//3 + size//12), 2)

        # Small nose
        nose_color = (255, 210, 180) if alive else (120, 120, 120)
        pygame.draw.circle(self.screen, nose_color, (x + size//2, y + size//2), size//20)

        # Mischievous grin with small fangs
        if alive:
            pygame.draw.arc(self.screen, BLACK, (x + size//3, y + 2*size//3 - size//12, size//3, size//6), 0, 3.14, 2)
            # Small fangs
            pygame.draw.polygon(self.screen, WHITE, [
                (x + size//2 - size//12, y + 2*size//3),
                (x + size//2 - size//16, y + 2*size//3 + size//16),
                (x + size//2 - size//20, y + 2*size//3 + size//16)
            ])
            pygame.draw.polygon(self.screen, WHITE, [
                (x + size//2 + size//12, y + 2*size//3),
                (x + size//2 + size//20, y + 2*size//3 + size//16),
                (x + size//2 + size//16, y + 2*size//3 + size//16)
            ])

    def draw_menu(self):
        self.screen.fill(WHITE)
        self.draw_text("MARIO TRAIL ADVENTURE", SCREEN_WIDTH//2 - 200, 100, BLACK, self.font)
        self.draw_text("Press SPACE to Start", SCREEN_WIDTH//2 - 120, 300)
        self.draw_text("Press Q to Quit", SCREEN_WIDTH//2 - 80, 350)

    def draw_character_select(self):
        self.screen.fill(WHITE)
        self.draw_text("YOUR PARTY:", 50, 50)
        y_offset = 120
        for i, char in enumerate(self.characters):
            # Draw character portrait
            self.draw_character_portrait(char, 50, y_offset + i * 80, 60)

            # Draw character info next to portrait
            status = "ALIVE" if char.alive else "DEAD"
            color = GREEN if char.alive else RED
            self.draw_text(f"{char.name}: Health {char.health} - {status}",
                         130, y_offset + i * 80 + 10, color)
            self.draw_text(f"Skill: {char.skill}",
                         130, y_offset + i * 80 + 35, BLACK)

        # Show secret character unlock message
        if self.secrets_unlocked:
            self.draw_text("SECRET CHARACTERS UNLOCKED!", 50, 500, RED)

        self.draw_text("Press SPACE to continue to steed selection", 50, 530)

    def draw_steed_select(self):
        self.screen.fill(WHITE)
        self.draw_text("CHOOSE YOUR STEED:", 50, 50)

        for i, steed in enumerate(self.steeds):
            y = 150 + i * 120
            self.draw_text(f"{i+1}. {steed.name}", 50, y)
            self.draw_text(f"Speed: {steed.speed}", 70, y + 30, BLUE)
            self.draw_text(f"Strength: {steed.strength}", 70, y + 50, BLUE)
            self.draw_text(f"Cost: ${steed.cost}", 70, y + 70, RED)
            self.draw_text(f"Food/Day: {steed.food_consumption}", 70, y + 90, BLACK)

        self.draw_text(f"Your Money: ${self.money}", 50, 500)

        # Show secret steed option if unlocked
        if self.secret_steed_unlocked:
            # Display secret steed option
            y = 150 + len(self.steeds) * 120
            self.draw_text(f"{len(self.steeds)+1}. {self.secret_steed.name} (SECRET!)", 50, y, RED)
            self.draw_text(f"Speed: {self.secret_steed.speed}", 70, y + 30, BLUE)
            self.draw_text(f"Strength: {self.secret_steed.strength}", 70, y + 50, BLUE)
            self.draw_text(f"Cost: ${self.secret_steed.cost}", 70, y + 70, RED)
            self.draw_text(f"Food/Day: {self.secret_steed.food_consumption}", 70, y + 90, BLACK)

    def draw_wagon_select(self):
        self.screen.fill(WHITE)
        self.draw_text("CHOOSE YOUR WAGON:", 50, 50)

        for i, wagon in enumerate(self.wagons):
            y = 150 + i * 120
            self.draw_text(f"{i+1}. {wagon.name}", 50, y)
            self.draw_text(f"Speed Modifier: {wagon.speed_modifier}x", 70, y + 30, BLUE)
            self.draw_text(f"Capacity: {wagon.capacity} lbs", 70, y + 50, BLUE)
            self.draw_text(f"Weight: {wagon.weight} lbs", 70, y + 70, BLACK)

        # Show secret wagon option if unlocked
        if self.secret_wagon_unlocked:
            # Display secret wagon option
            y = 150 + len(self.wagons) * 120
            self.draw_text(f"{len(self.wagons)+1}. {self.secret_wagon.name} (SECRET!)", 50, y, RED)
            self.draw_text(f"Speed Modifier: {self.secret_wagon.speed_modifier}x", 70, y + 30, BLUE)
            self.draw_text(f"Capacity: {self.secret_wagon.capacity} lbs", 70, y + 50, BLUE)
            self.draw_text(f"Weight: {self.secret_wagon.weight} lbs", 70, y + 70, BLACK)

    def draw_supplies(self):
        self.screen.fill(WHITE)
        self.draw_text("BUY SUPPLIES:", 50, 50)
        self.draw_text(f"Money: ${self.money}", 50, 100)
        self.draw_text(f"Food: {self.food} lbs", 50, 130)
        self.draw_text(f"Ammunition: {self.ammunition}", 50, 160)

        self.draw_text("F - Buy Food (10 lbs for $20)", 50, 250)
        self.draw_text("A - Buy Ammunition (50 bullets for $10)", 50, 280)

        # Show secret Fire Flower option if unlocked
        if self.secret_fire_flower_unlocked:
            if not self.secret_fire_flower:
                self.draw_text("S - Buy SECRET Fire Flower (Infinite Ammo for $100)", 50, 310, RED)
            else:
                self.draw_text("SECRET Fire Flower: INFINITE AMMO!", 50, 310, GREEN)

        self.draw_text("SPACE - Start Journey", 50, 350)

    def draw_trail(self):
        self.screen.fill(WHITE)
        self.draw_text("ON THE TRAIL", 50, 50)

        # Progress bar
        progress = self.distance / self.target_distance
        bar_width = 400
        bar_height = 30
        pygame.draw.rect(self.screen, BLACK, (50, 100, bar_width, bar_height), 2)
        pygame.draw.rect(self.screen, GREEN, (52, 102, int((bar_width-4) * progress), bar_height-4))

        self.draw_text(f"Distance: {self.distance}/{self.target_distance} miles", 50, 150)
        self.draw_text(f"Towns Reached: {self.towns_reached}/3", 50, 180)

        # Party status
        self.draw_text("PARTY STATUS:", 50, 220)
        y_offset = 250
        for i, char in enumerate(self.characters):
            # Draw small character portrait
            self.draw_character_portrait(char, 50, y_offset + i * 60, 40)

            # Draw character info next to portrait
            if char.alive:
                self.draw_text(f"{char.name}: Health {char.health}", 100, y_offset + i * 60 + 5, GREEN)
            else:
                self.draw_text(f"{char.name}: DEAD", 100, y_offset + i * 60 + 5, RED)

        y_offset = 250 + len(self.characters) * 60

        # Supplies
        self.draw_text(f"Food: {self.food} lbs", 50, y_offset + 20)
        self.draw_text(f"Ammunition: {self.ammunition}", 50, y_offset + 50)

        self.draw_text("H - Hunt for food", 50, y_offset + 100)
        self.draw_text("SPACE - Continue on trail", 50, y_offset + 130)

    def draw_hunting(self):
        self.screen.fill(WHITE)
        self.draw_text("HUNTING WITH FIRE FLOWER", 50, 50)
        self.draw_text("Click on Goombas to shoot them!", 50, 80)
        if self.has_infinite_ammo:
            self.draw_text("Ammunition: INFINITE (Fire Flower Power!)", 50, 110, RED)
        else:
            self.draw_text(f"Ammunition: {self.ammunition}", 50, 110)
        self.draw_text(f"Food collected: {self.food} lbs", 50, 140)
        self.draw_text("Press ESC to return to trail", 50, 170)

        # Update and draw Goombas
        self.update_hunting()
        for goomba in self.goombas:
            goomba.draw(self.screen)

    def update_hunting(self):
        # Spawn new Goombas periodically
        self.goomba_spawn_timer += 1
        if self.goomba_spawn_timer > 120 and len(self.goombas) < 5:  # Spawn every 2 seconds, max 5
            x = random.randint(50, SCREEN_WIDTH - 80)
            y = random.randint(200, SCREEN_HEIGHT - 80)
            self.goombas.append(Goomba(x, y))
            self.goomba_spawn_timer = 0

        # Update Goomba positions
        for goomba in self.goombas:
            goomba.update()

        # Remove dead Goombas after a short delay
        self.goombas = [goomba for goomba in self.goombas if goomba.alive]

    def draw_event(self, event_text):
        self.screen.fill(WHITE)
        self.draw_text("RANDOM EVENT!", SCREEN_WIDTH//2 - 100, 100, RED)
        self.draw_text(event_text, 50, 150)

        # Show event results
        y_offset = 200
        for result in self.event_results:
            if "avoided" in result or "saved" in result:
                color = GREEN
            elif "damage" in result:
                color = ORANGE
            elif "killed" in result:
                color = RED
            else:
                color = BLACK
            self.draw_text(result, 50, y_offset, color)
            y_offset += 30

        self.draw_text("Press SPACE to continue", 50, y_offset + 50)

    def draw_town(self):
        self.screen.fill(WHITE)
        self.draw_text(f"WELCOME TO TOWN #{self.towns_reached + 1}", 50, 50)
        self.draw_text("You can resupply here!", 50, 100)
        self.draw_text(f"Money: ${self.money}", 50, 150)
        self.draw_text(f"Food: {self.food} lbs", 50, 180)
        self.draw_text(f"Ammunition: {self.ammunition}", 50, 210)

        self.draw_text("F - Buy Food (10 lbs for $25)", 50, 280)
        self.draw_text("A - Buy Ammunition (50 bullets for $15)", 50, 310)
        self.draw_text("SPACE - Leave town", 50, 360)

    def draw_game_over(self):
        self.screen.fill(RED)
        self.draw_text("GAME OVER", SCREEN_WIDTH//2 - 80, SCREEN_HEIGHT//2 - 50, WHITE)
        self.draw_text("Press R to restart or Q to quit", SCREEN_WIDTH//2 - 150, SCREEN_HEIGHT//2)

    def draw_win(self):
        self.screen.fill(GREEN)
        self.draw_text("YOU REACHED THE MUSHROOM KINGDOM!", SCREEN_WIDTH//2 - 200, SCREEN_HEIGHT//2 - 50, WHITE)
        self.draw_text("Press R to restart or Q to quit", SCREEN_WIDTH//2 - 150, SCREEN_HEIGHT//2)

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.KEYDOWN:
                if self.state == GameState.MENU:
                    if event.key == pygame.K_SPACE:
                        self.state = GameState.CHARACTER_SELECT
                    elif event.key == pygame.K_q:
                        self.running = False
                    elif event.key == pygame.K_UP:
                        if not self.secrets_unlocked:
                            self.characters.extend(self.secret_characters)
                            self.secrets_unlocked = True

                elif self.state == GameState.CHARACTER_SELECT:
                    if event.key == pygame.K_SPACE:
                        self.state = GameState.STEED_SELECT
                    elif event.key == pygame.K_UP:
                        if not self.secrets_unlocked:
                            self.characters.extend(self.secret_characters)
                            self.secrets_unlocked = True

                elif self.state == GameState.STEED_SELECT:
                    if event.key == pygame.K_1 and self.money >= self.steeds[0].cost:
                        self.selected_steed = self.steeds[0]
                        self.money -= self.steeds[0].cost
                        self.state = GameState.WAGON_SELECT
                    elif event.key == pygame.K_2 and self.money >= self.steeds[1].cost:
                        self.selected_steed = self.steeds[1]
                        self.money -= self.steeds[1].cost
                        self.state = GameState.WAGON_SELECT
                    elif event.key == pygame.K_3 and self.secret_steed_unlocked and self.money >= self.secret_steed.cost:
                        self.selected_steed = self.secret_steed
                        self.money -= self.secret_steed.cost
                        self.state = GameState.WAGON_SELECT
                    elif event.key == pygame.K_DOWN:
                        if not self.secret_steed_unlocked:
                            self.secret_steed_unlocked = True

                elif self.state == GameState.WAGON_SELECT:
                    if event.key == pygame.K_1:
                        self.selected_wagon = self.wagons[0]
                        self.state = GameState.SUPPLIES
                    elif event.key == pygame.K_2:
                        self.selected_wagon = self.wagons[1]
                        self.state = GameState.SUPPLIES
                    elif event.key == pygame.K_3 and self.secret_wagon_unlocked:
                        self.selected_wagon = self.secret_wagon
                        self.state = GameState.SUPPLIES
                    elif event.key == pygame.K_RIGHT:
                        if not self.secret_wagon_unlocked:
                            self.secret_wagon_unlocked = True

                elif self.state == GameState.SUPPLIES:
                    if event.key == pygame.K_f and self.money >= 20:
                        self.money -= 20
                        self.food += 10
                    elif event.key == pygame.K_a and self.money >= 10:
                        self.money -= 10
                        self.ammunition += 50
                    elif event.key == pygame.K_s and self.secret_fire_flower_unlocked and not self.secret_fire_flower and self.money >= 100:
                        self.money -= 100
                        self.secret_fire_flower = True
                        self.has_infinite_ammo = True
                        self.ammunition = 999  # Display infinite ammo
                    elif event.key == pygame.K_LEFT:
                        if not self.secret_fire_flower_unlocked:
                            self.secret_fire_flower_unlocked = True
                    elif event.key == pygame.K_SPACE:
                        self.state = GameState.TRAIL

                elif self.state == GameState.TRAIL:
                    if event.key == pygame.K_h and (self.ammunition > 0 or self.has_infinite_ammo):
                        self.state = GameState.HUNTING
                    elif event.key == pygame.K_SPACE:
                        self.advance_trail()

                elif self.state == GameState.TOWN:
                    if event.key == pygame.K_f and self.money >= 25:
                        self.money -= 25
                        self.food += 10
                    elif event.key == pygame.K_a and self.money >= 15:
                        self.money -= 15
                        self.ammunition += 50
                    elif event.key == pygame.K_SPACE:
                        self.towns_reached += 1
                        if self.towns_reached >= 3:
                            self.state = GameState.WIN
                        else:
                            self.state = GameState.TRAIL

                elif self.state == GameState.EVENT:
                    if event.key == pygame.K_SPACE:
                        self.state = GameState.TRAIL

                elif self.state == GameState.HUNTING:
                    if event.key == pygame.K_ESCAPE:
                        self.goombas = []  # Clear Goombas when leaving hunting
                        self.state = GameState.TRAIL

                elif self.state in [GameState.GAME_OVER, GameState.WIN]:
                    if event.key == pygame.K_r:
                        self.restart_game()
                    elif event.key == pygame.K_q:
                        self.running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if self.state == GameState.HUNTING and (self.ammunition > 0 or self.has_infinite_ammo):
                    mouse_x, mouse_y = pygame.mouse.get_pos()

                    # Only consume ammo if not infinite
                    if not self.has_infinite_ammo:
                        self.ammunition -= 1

                    hit_goomba = False

                    # Check if any Goomba was clicked
                    for goomba in self.goombas:
                        if goomba.is_clicked(mouse_x, mouse_y):
                            goomba.alive = False
                            food_gained = random.randint(15, 35)
                            self.food += food_gained
                            hit_goomba = True
                            break

                    # Miss penalty - no food if you don't hit a Goomba
                    if not hit_goomba:
                        pass  # No food gained for missing

    def advance_trail(self):
        # Consume food
        food_consumed = len([c for c in self.characters if c.alive]) + self.selected_steed.food_consumption
        self.food = max(0, self.food - food_consumed)

        # Check for starvation
        if self.food <= 0:
            for char in self.characters:
                if char.alive and random.random() < 0.3:  # 30% chance of damage when no food
                    char.damage(20)

        # Advance distance
        base_speed = self.selected_steed.speed * self.selected_wagon.speed_modifier
        distance_gained = random.randint(int(base_speed * 0.8), int(base_speed * 1.2))
        self.distance += distance_gained

        # Check for events
        if random.random() < 0.3:  # 30% chance of event
            self.current_event = random.choice(self.events)
            self.handle_random_event()
            self.state = GameState.EVENT
            return

        # Check for town
        if self.distance >= (self.towns_reached + 1) * 1000 and self.towns_reached < 3:
            self.state = GameState.TOWN
            return

        # Check win condition
        if self.distance >= self.target_distance:
            self.state = GameState.WIN
            return

        # Check game over
        if not any(char.alive for char in self.characters):
            self.state = GameState.GAME_OVER

    def handle_random_event(self):
        # Skill-based event handling - each character uses their skill to avoid damage
        damage = random.randint(15, 35)
        self.event_results = []

        alive_chars = [c for c in self.characters if c.alive]
        if alive_chars:
            for char in alive_chars:
                # Character's skill is their percentage chance to avoid damage
                avoid_chance = char.skill  # 50-80% chance based on character
                roll = random.randint(1, 100)

                if roll <= avoid_chance:
                    # Character avoided damage using their skill
                    self.event_results.append(f"{char.name} used their skill to avoid harm!")
                else:
                    # Character takes damage
                    char.damage(damage)
                    if char.alive:
                        self.event_results.append(f"{char.name} took {damage} damage!")
                    else:
                        self.event_results.append(f"{char.name} was killed by the disaster!")

            # If everyone avoided damage, show that
            if not any("damage" in result or "killed" in result for result in self.event_results):
                self.event_results.append("Your party's skills saved everyone from harm!")

    def restart_game(self):
        self.__init__()

    def run(self):
        while self.running:
            self.handle_events()

            self.screen.fill(WHITE)

            if self.state == GameState.MENU:
                self.draw_menu()
            elif self.state == GameState.CHARACTER_SELECT:
                self.draw_character_select()
            elif self.state == GameState.STEED_SELECT:
                self.draw_steed_select()
            elif self.state == GameState.WAGON_SELECT:
                self.draw_wagon_select()
            elif self.state == GameState.SUPPLIES:
                self.draw_supplies()
            elif self.state == GameState.TRAIL:
                self.draw_trail()
            elif self.state == GameState.HUNTING:
                self.draw_hunting()
            elif self.state == GameState.EVENT:
                self.draw_event(self.current_event)
            elif self.state == GameState.TOWN:
                self.draw_town()
            elif self.state == GameState.GAME_OVER:
                self.draw_game_over()
            elif self.state == GameState.WIN:
                self.draw_win()

            pygame.display.flip()
            self.clock.tick(60)

        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = MarioTrailGame()
    game.run()