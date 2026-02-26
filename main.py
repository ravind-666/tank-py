import pygame
import math
import random

# Initialize Pygame
pygame.init()
pygame.mixer.init()

# Constants
SCREEN_WIDTH = 1400
SCREEN_HEIGHT = 800
FPS = 60
GRAVITY = 0.3

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
BLUE = (0, 100, 255)
DARK_BLUE = (0, 50, 150)
GREEN = (0, 255, 0)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
SKY_BLUE = (135, 206, 235)
LIGHT_GREEN = (144, 238, 144)
SAND = (238, 214, 175)
DARK_RED = (150, 0, 0)
BROWN = (101, 67, 33)
DARK_BROWN = (70, 50, 20)
CYAN = (0, 200, 200)
GRASS_GREEN = (34, 139, 34)
DARK_GRASS = (0, 100, 0)
GOLD = (255, 215, 0)
SILVER = (192, 192, 192)
BRONZE = (205, 127, 50)
PURPLE = (160, 32, 240)
DARK_PURPLE = (75, 0, 130)
LIME = (50, 205, 50)
MAGENTA = (255, 0, 255)

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("⚔️ TANK BATTLE ULTIMATE DELUXE ⚔️")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 28)
large_font = pygame.font.Font(None, 48)
small_font = pygame.font.Font(None, 18)
title_font = pygame.font.Font(None, 36)
huge_font = pygame.font.Font(None, 72)
tiny_font = pygame.font.Font(None, 14)

# Bullet Types
BULLET_TYPES = {
    1: {
        'name': 'STD',
        'color': YELLOW,
        'damage': 30,
        'area_damage': 20,
        'impact_radius': 50,
        'description': 'Balanced'
    },
    2: {
        'name': 'EXP',
        'color': ORANGE,
        'damage': 50,
        'area_damage': 35,
        'impact_radius': 100,
        'description': 'AoE'
    },
    3: {
        'name': 'PRC',
        'color': CYAN,
        'damage': 20,
        'area_damage': 10,
        'impact_radius': 30,
        'description': 'Fast'
    },
    4: {
        'name': 'SPL',
        'color': MAGENTA,
        'damage': 25,
        'area_damage': 15,
        'impact_radius': 40,
        'description': '3-way'
    },
    5: {
        'name': 'CLU',
        'color': BRONZE,
        'damage': 40,
        'area_damage': 30,
        'impact_radius': 80,
        'description': 'Chain'
    },
    6: {
        'name': 'BOU',
        'color': LIME,
        'damage': 35,
        'area_damage': 20,
        'impact_radius': 45,
        'description': 'Bounces'
    }
}

TANK_TYPES = {
    'attacker': {
        'name': 'ATTACKER',
        'health': 150,
        'damage_multiplier': 1.3,
        'color': RED,
        'description': 'High Damage',
        'icon': '⚡',
        'ability': 'OVERCHARGE',
        'ability_desc': '+50% DMG'
    },
    'defender': {
        'name': 'DEFENDER',
        'health': 200,
        'damage_multiplier': 0.8,
        'color': BLUE,
        'description': 'High HP',
        'icon': '🛡️',
        'ability': 'SHIELD',
        'ability_desc': 'Block 50'
    }
}


class Wind:
    """Dynamic wind system"""
    def __init__(self):
        self.strength = 0
        self.direction = 0
        self.update_timer = 0
        self.update_interval = 60
        self.randomize()
    
    def randomize(self):
        self.strength = random.uniform(-5, 5)
        self.direction = random.choice([-1, 1])
    
    def update(self):
        self.update_timer += 1
        if self.update_timer > self.update_interval:
            self.randomize()
            self.update_timer = 0
    
    def get_force(self):
        return self.strength * self.direction
    
    def draw(self, surface):
        wind_text = tiny_font.render(f"Wind: {self.strength:.1f}", True, CYAN)
        surface.blit(wind_text, (SCREEN_WIDTH - 140, 8))


class Crater:
    """Destructible terrain crater"""
    def __init__(self, x, y, radius):
        self.x = x
        self.y = y
        self.radius = radius
        self.creation_time = pygame.time.get_ticks()
        self.lifetime = 5000
    
    def is_alive(self):
        return pygame.time.get_ticks() - self.creation_time < self.lifetime
    
    def draw(self, surface):
        pygame.draw.circle(surface, DARK_BROWN, (int(self.x), int(self.y)), int(self.radius), 3)
        pygame.draw.circle(surface, (50, 40, 30), (int(self.x), int(self.y)), int(self.radius * 0.7))


class Particle:
    """Visual particle"""
    def __init__(self, x, y, vx, vy, color, lifetime=30, size=5):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.size = size
    
    def update(self):
        self.vy += GRAVITY * 0.5
        self.x += self.vx
        self.y += self.vy
        self.lifetime -= 1
        self.size = max(1, self.size * 0.95)
    
    def draw(self, surface):
        if self.lifetime > 0:
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), int(self.size))
    
    def is_alive(self):
        return self.lifetime > 0


class TrajectoryLine:
    """Shows projectile trajectory"""
    def __init__(self, tank):
        self.tank = tank
        self.points = []
    
    def update(self):
        """Update trajectory line"""
        self.points = []
        x, y = self.tank.x, self.tank.y
        
        power_factor = self.tank.power / 50.0
        vx = (power_factor * 8) * math.cos(math.radians(self.tank.angle))
        vy = -(power_factor * 8) * math.sin(math.radians(self.tank.angle))
        
        for i in range(50):
            self.points.append((int(x), int(y)))
            vy += GRAVITY
            x += vx
            y += vy
            if y > SCREEN_HEIGHT:
                break
    
    def draw(self, surface):
        """Draw trajectory line safely"""
        if self.points and len(self.points) >= 2:
            try:
                pygame.draw.lines(surface, (255, 255, 100), self.points, 2)
                for point in self.points[::5]:
                    pygame.draw.circle(surface, YELLOW, point, 2)
            except (TypeError, ValueError):
                pass


class SpecialAbility:
    """Tank special ability"""
    def __init__(self, name, cooldown, effect):
        self.name = name
        self.cooldown = cooldown
        self.current_cooldown = 0
        self.effect = effect
        self.active = False
    
    def use(self):
        if self.current_cooldown == 0:
            self.active = True
            self.current_cooldown = self.cooldown
            return True
        return False
    
    def update(self):
        if self.current_cooldown > 0:
            self.current_cooldown -= 1
    
    def is_ready(self):
        return self.current_cooldown == 0


class SolidGround:
    """Destructible ground platform"""
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.type = "solid"
        self.color = SAND
        self.border_color = DARK_BROWN
        self.rect = pygame.Rect(x, y, width, height)
        self.craters = []
    
    def add_crater(self, x, y, radius):
        self.craters.append(Crater(x, y, radius))
    
    def draw(self, surface):
        pygame.draw.rect(surface, self.color, self.rect)
        pygame.draw.line(surface, (255, 255, 200), (self.x, self.y), (self.x + self.width, self.y), 5)
        pygame.draw.rect(surface, self.border_color, self.rect, 3)
        
        for i in range(0, self.width, 50):
            pygame.draw.line(surface, DARK_BROWN, 
                           (self.x + i, self.y),
                           (self.x + i + 25, self.y + self.height), 2)
        
        for i in range(0, self.width, 80):
            pygame.draw.circle(surface, DARK_BROWN, (self.x + i + 20, self.y + 15), 8)
        
        shadow_surf = pygame.Surface((self.width, 15))
        shadow_surf.set_alpha(100)
        shadow_surf.fill((0, 0, 0))
        surface.blit(shadow_surf, (self.x, self.y + self.height))
        
        for crater in self.craters[:]:
            if crater.is_alive():
                crater.draw(surface)
            else:
                self.craters.remove(crater)
    
    def get_height_at_x(self, x):
        if x < self.x or x > self.x + self.width:
            return None
        
        for crater in self.craters:
            dist = math.sqrt((x - crater.x)**2 + (self.y - crater.y)**2)
            if dist < crater.radius:
                return self.y - crater.radius + (crater.radius - dist)
        
        return self.y
    
    def check_collision_point(self, x, y):
        if self.rect.collidepoint(x, y):
            return True
        if x >= self.x and x <= self.x + self.width and y >= self.y - 20 and y <= self.y + self.height:
            return True
        return False


class GrassGround:
    """Destructible grass ground"""
    def __init__(self, y):
        self.y = y
        self.type = "ground"
        self.rect = pygame.Rect(0, y, SCREEN_WIDTH, SCREEN_HEIGHT - y)
        self.craters = []
    
    def add_crater(self, x, y, radius):
        self.craters.append(Crater(x, y, radius))
    
    def draw(self, surface):
        pygame.draw.rect(surface, GRASS_GREEN, self.rect)
        pygame.draw.line(surface, DARK_GRASS, (0, self.y), (SCREEN_WIDTH, self.y), 4)
        
        for i in range(0, SCREEN_WIDTH, 20):
            for j in range(0, SCREEN_HEIGHT - self.y, 30):
                pygame.draw.line(surface, DARK_GRASS, 
                               (i, self.y + j),
                               (i + 10, self.y + j + 15), 1)
        
        for i in range(0, SCREEN_WIDTH, 40):
            for j in range(self.y, SCREEN_HEIGHT, 60):
                pygame.draw.polygon(surface, (0, 100, 0), [
                    (i, j),
                    (i + 5, j - 12),
                    (i + 10, j)
                ])
        
        for crater in self.craters[:]:
            if crater.is_alive():
                crater.draw(surface)
            else:
                self.craters.remove(crater)
    
    def get_height_at_x(self, x):
        for crater in self.craters:
            dist = math.sqrt((x - crater.x)**2 + (self.y - crater.y)**2)
            if dist < crater.radius:
                return self.y - crater.radius + (crater.radius - dist)
        return self.y
    
    def check_collision_point(self, x, y):
        if y >= self.y:
            return True
        return False


class Projectile:
    """Enhanced projectile with wind physics"""
    def __init__(self, x, y, vx, vy, bullet_type=1, power=1.0, damage_multiplier=1.0, wind=None):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        
        self.bullet_type = bullet_type
        self.bullet_info = BULLET_TYPES.get(bullet_type, BULLET_TYPES[1])
        self.color = self.bullet_info['color']
        self.damage = int(self.bullet_info['damage'] * power * damage_multiplier)
        self.area_damage = int(self.bullet_info['area_damage'] * power * damage_multiplier)
        self.impact_radius = self.bullet_info['impact_radius']
        
        self.radius = 8
        self.active = True
        self.lifetime = 0
        self.max_lifetime = 500
        self.trail = []
        self.power = power
        self.wind = wind
        self.bounces = 0
        self.max_bounces = 2 if bullet_type == 6 else 0
    
    def update(self):
        if self.wind:
            self.vx += self.wind.get_force() * 0.01
        
        self.vy += GRAVITY
        self.x += self.vx
        self.y += self.vy
        self.lifetime += 1
        
        if self.lifetime % 1 == 0:
            self.trail.append((int(self.x), int(self.y)))
            if len(self.trail) > 25:
                self.trail.pop(0)
        
        if self.lifetime > self.max_lifetime or self.y > SCREEN_HEIGHT:
            self.active = False
    
    def draw(self, surface):
        for i in range(len(self.trail) - 1):
            pos1 = self.trail[i]
            pos2 = self.trail[i + 1]
            size = int(self.radius * 0.7 * (i / max(len(self.trail), 1)))
            pygame.draw.line(surface, self.color, pos1, pos2, max(2, size))
        
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius + 8)
        pygame.draw.circle(surface, WHITE, (int(self.x), int(self.y)), self.radius + 5)
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius)
    
    def get_rect(self):
        return pygame.Rect(self.x - self.radius, self.y - self.radius, 
                          self.radius * 2, self.radius * 2)


class Explosion:
    """Enhanced explosion"""
    def __init__(self, x, y, size=40, color=ORANGE):
        self.x = x
        self.y = y
        self.radius = 0
        self.max_radius = size
        self.lifetime = 35
        self.max_lifetime = 35
        self.color = color
    
    def update(self):
        self.lifetime -= 1
        self.radius = (self.max_radius * (1 - self.lifetime / self.max_lifetime))
    
    def draw(self, surface):
        if self.lifetime > 0:
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), int(self.radius), 6)
            pygame.draw.circle(surface, YELLOW, (int(self.x), int(self.y)), int(self.radius * 0.7), 4)
            pygame.draw.circle(surface, WHITE, (int(self.x), int(self.y)), int(self.radius * 0.4), 3)
            pygame.draw.circle(surface, ORANGE, (int(self.x), int(self.y)), int(self.radius * 0.2), 2)
    
    def is_alive(self):
        return self.lifetime > 0


class CameraShake:
    """Screen shake effect"""
    def __init__(self, intensity, duration):
        self.intensity = intensity
        self.duration = duration
        self.timer = duration
    
    def update(self):
        self.timer -= 1
    
    def get_offset(self):
        if self.timer > 0:
            return (random.randint(-int(self.intensity), int(self.intensity)),
                   random.randint(-int(self.intensity), int(self.intensity)))
        return (0, 0)
    
    def is_active(self):
        return self.timer > 0


class Tank:
    """Enhanced tank with abilities"""
    def __init__(self, x, y, player_num, tank_type='attacker'):
        self.x = x
        self.y = y
        self.player_num = player_num
        self.tank_type = tank_type
        
        self.tank_info = TANK_TYPES[tank_type]
        self.max_health = self.tank_info['health']
        self.health = self.max_health
        self.damage_multiplier = self.tank_info['damage_multiplier']
        
        self.width = 70
        self.height = 48
        self.barrel_length = 55
        self.hitbox_radius = 45
        
        self.vx = 0
        self.vy = 0
        self.on_ground = False
        
        self.angle = 45 if player_num == 1 else 135
        self.power = 50
        self.max_power = 100
        self.selected_bullet = 1
        self.damage_flash = 0
        
        self.can_move = True
        self.has_shot = False
        self.move_distance = 0
        self.max_move_distance = 200
        
        if player_num == 1:
            self.color = BLUE
            self.dark_color = DARK_BLUE
            self.accent_color = ORANGE
        else:
            self.color = RED
            self.dark_color = DARK_RED
            self.accent_color = YELLOW
        
        self.barrel_color = GRAY
        self.flash = 0
        
        # Initialize ALL ability attributes for both types
        self.ability = SpecialAbility('ABILITY', 180, {})
        self.shield_active = False
        self.shield_health = 0
        self.overcharge_active = False
        
        # Set ability based on type
        ability_name = self.tank_info['ability']
        if ability_name == 'SHIELD':
            self.ability = SpecialAbility('SHIELD', 180, {'type': 'shield'})
        else:
            self.ability = SpecialAbility('OVERCHARGE', 180, {'type': 'overcharge'})
        
        # Ultimate meter
        self.ultimate_charge = 0
        self.max_ultimate = 100
        
        # Trajectory
        self.trajectory = TrajectoryLine(self)
    
    def handle_input(self, keys, is_turn, wind=None):
        """Handle input"""
        if not is_turn:
            return None
        
        # Bullet selection
        if keys[pygame.K_1]:
            self.selected_bullet = 1
        elif keys[pygame.K_2]:
            self.selected_bullet = 2
        elif keys[pygame.K_3]:
            self.selected_bullet = 3
        elif keys[pygame.K_4]:
            self.selected_bullet = 4
        elif keys[pygame.K_5]:
            self.selected_bullet = 5
        elif keys[pygame.K_6]:
            self.selected_bullet = 6
        
        # Ability activation
        if keys[pygame.K_e]:
            self.use_ability()
        
        if self.player_num == 1:
            if keys[pygame.K_a] and self.can_move and self.move_distance < self.max_move_distance:
                self.vx = -3
                self.move_distance += 3
            elif keys[pygame.K_d] and self.can_move and self.move_distance < self.max_move_distance:
                self.vx = 3
                self.move_distance += 3
            else:
                self.vx = 0
            
            if keys[pygame.K_w]:
                self.angle = min(170, self.angle + 2)
            if keys[pygame.K_s]:
                self.angle = max(10, self.angle - 2)
            
            if keys[pygame.K_UP]:
                self.power = min(self.max_power, self.power + 1)
            if keys[pygame.K_DOWN]:
                self.power = max(10, self.power - 1)
            
            if keys[pygame.K_SPACE] and not self.has_shot:
                return self.shoot(wind)
        else:
            if keys[pygame.K_LEFT] and self.can_move and self.move_distance < self.max_move_distance:
                self.vx = -3
                self.move_distance += 3
            elif keys[pygame.K_RIGHT] and self.can_move and self.move_distance < self.max_move_distance:
                self.vx = 3
                self.move_distance += 3
            else:
                self.vx = 0
            
            if keys[pygame.K_UP]:
                self.angle = min(170, self.angle + 2)
            if keys[pygame.K_DOWN]:
                self.angle = max(10, self.angle - 2)
            
            if keys[pygame.K_w]:
                self.power = min(self.max_power, self.power + 1)
            if keys[pygame.K_s]:
                self.power = max(10, self.power - 1)
            
            if keys[pygame.K_RETURN] and not self.has_shot:
                return self.shoot(wind)
        
        return None
    
    def use_ability(self):
        """Use special ability"""
        if self.ability.use():
            if self.tank_info['ability'] == 'SHIELD':
                self.shield_active = True
                self.shield_health = 50
            else:
                self.overcharge_active = True
                self.damage_multiplier *= 1.5
    
    def update(self, platforms):
        """Update tank"""
        self.vy += GRAVITY
        self.x += self.vx
        self.y += self.vy
        
        self.on_ground = False
        
        for platform in platforms:
            height = platform.get_height_at_x(self.x)
            if height is not None:
                if self.y + self.height >= height - 10 and self.vy >= 0:
                    self.y = height - self.height
                    self.vy = 0
                    self.on_ground = True
        
        if self.y > SCREEN_HEIGHT + 100 or self.x < -50 or self.x > SCREEN_WIDTH + 50:
            return False
        
        if self.flash > 0:
            self.flash -= 1
        if self.damage_flash > 0:
            self.damage_flash -= 1
        
        self.ability.update()
        self.trajectory.update()
        
        return True
    
    def shoot(self, wind=None):
        """Fire projectile"""
        self.has_shot = True
        self.flash = 10
        self.ultimate_charge = min(self.max_ultimate, self.ultimate_charge + 30)
        
        rad = math.radians(self.angle)
        power_factor = self.power / 50.0
        
        if self.overcharge_active:
            power_factor *= 1.5
            self.overcharge_active = False
            self.damage_multiplier /= 1.5
        
        speed = 8 * power_factor
        
        if self.selected_bullet == 3:
            speed *= 1.5
        
        barrel_x = self.x + self.barrel_length * math.cos(rad)
        barrel_y = self.y - self.barrel_length * math.sin(rad)
        
        vx = speed * math.cos(rad)
        vy = -speed * math.sin(rad)
        
        projectiles = []
        
        # Handle split shot
        if self.selected_bullet == 4:
            for offset in [-0.2, 0, 0.2]:
                new_rad = rad + offset
                new_vx = speed * math.cos(new_rad)
                new_vy = -speed * math.sin(new_rad)
                projectiles.append(Projectile(barrel_x, barrel_y, new_vx, new_vy, 
                                             self.selected_bullet, power_factor, 
                                             self.damage_multiplier, wind))
        else:
            projectiles.append(Projectile(barrel_x, barrel_y, vx, vy, 
                                         self.selected_bullet, power_factor, 
                                         self.damage_multiplier, wind))
        
        return projectiles
    
    def take_damage(self, damage):
        """Take damage"""
        if self.shield_active and self.shield_health > 0:
            self.shield_health -= damage
            if self.shield_health < 0:
                self.health += self.shield_health
                self.shield_active = False
        else:
            self.health -= damage
        
        if self.health < 0:
            self.health = 0
        self.damage_flash = 20
        self.ultimate_charge = min(self.max_ultimate, self.ultimate_charge + 20)
    
    def reset_turn(self):
        self.has_shot = False
        self.move_distance = 0
        self.can_move = True
    
    def reset_health(self):
        self.health = self.max_health
        self.damage_flash = 0
        self.shield_active = False
        self.shield_health = 0
        self.overcharge_active = False
        self.ultimate_charge = 0
    
    def get_hitbox_rect(self):
        return pygame.Rect(self.x - self.hitbox_radius, self.y - self.hitbox_radius,
                          self.hitbox_radius * 2, self.hitbox_radius * 2)
    
    def draw(self, surface):
        """Draw tank"""
        shadow_surf = pygame.Surface((self.width, 6))
        shadow_surf.set_alpha(120)
        shadow_surf.fill((0, 0, 0))
        surface.blit(shadow_surf, (self.x - self.width // 2 + 5, self.y + self.height + 5))
        
        tank_rect = pygame.Rect(self.x - self.width // 2, self.y, self.width, self.height)
        
        if self.damage_flash > 0:
            pygame.draw.rect(surface, WHITE, tank_rect)
        else:
            pygame.draw.rect(surface, self.color, tank_rect)
        
        pygame.draw.rect(surface, self.color, tank_rect, 5)
        pygame.draw.rect(surface, self.dark_color, tank_rect, 2)
        
        # Tracks
        track_color = self.dark_color
        pygame.draw.rect(surface, track_color, (self.x - self.width // 2, self.y + self.height - 14, self.width, 14))
        
        for i in range(0, self.width, 14):
            pygame.draw.circle(surface, DARK_GRAY, 
                             (int(self.x - self.width // 2 + i), int(self.y + self.height - 7)), 4)
        
        # Turret
        turret_radius = 22
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), turret_radius)
        pygame.draw.circle(surface, self.dark_color, (int(self.x), int(self.y)), turret_radius, 4)
        
        pygame.draw.circle(surface, WHITE, (int(self.x - 7), int(self.y - 7)), 6)
        
        # Barrel
        rad = math.radians(self.angle)
        barrel_end_x = self.x + self.barrel_length * math.cos(rad)
        barrel_end_y = self.y - self.barrel_length * math.sin(rad)
        
        if self.flash > 0:
            pygame.draw.line(surface, self.accent_color, (self.x, self.y), (barrel_end_x, barrel_end_y), 12)
        
        pygame.draw.line(surface, self.barrel_color, (self.x, self.y), (barrel_end_x, barrel_end_y), 6)
        
        bullet_info = BULLET_TYPES.get(self.selected_bullet, BULLET_TYPES[1])
        pygame.draw.circle(surface, bullet_info['color'], (int(barrel_end_x), int(barrel_end_y)), 5)
        
        # Shield
        if self.shield_active:
            pygame.draw.circle(surface, CYAN, (int(self.x), int(self.y)), self.hitbox_radius + 10, 3)
        
        # Trajectory
        if self.trajectory.points and len(self.trajectory.points) >= 2:
            self.trajectory.draw(surface)
    
    def is_alive(self):
        return self.health > 0


class ProceduralMap:
    """Procedurally generated terrain"""
    @staticmethod
    def generate(round_num, seed=None):
        if seed:
            random.seed(seed)
        
        platforms = []
        num_platforms = 4 + round_num
        
        for i in range(num_platforms):
            x = (SCREEN_WIDTH / (num_platforms + 1)) * (i + 1) - 100
            y = random.randint(250, SCREEN_HEIGHT - 300)
            width = random.randint(150, 300)
            platforms.append(SolidGround(x, y, width, 50))
        
        return platforms


class Game:
    """Main game class"""
    def __init__(self, tank1_type='attacker', tank2_type='defender'):
        self.tank1_type = tank1_type
        self.tank2_type = tank2_type
        
        self.current_round = 1
        self.max_rounds = 3
        self.player1_wins = 0
        self.player2_wins = 0
        
        self.wind = Wind()
        self.camera_shake = None
        
        self.reset_round()
    
    def reset_round(self):
        """Reset for new round"""
        self.platforms = ProceduralMap.generate(self.current_round)
        self.grass_ground = GrassGround(SCREEN_HEIGHT - 100)
        
        pos1 = (150, SCREEN_HEIGHT - 250)
        pos2 = (SCREEN_WIDTH - 150, SCREEN_HEIGHT - 250)
        
        self.tank1 = Tank(pos1[0], pos1[1], 1, self.tank1_type)
        self.tank2 = Tank(pos2[0], pos2[1], 2, self.tank2_type)
        
        self.current_turn = 1
        self.turn_count = 0
        self.turn_timer = 0
        
        self.projectiles = []
        self.particles = []
        self.explosions = []
        self.game_over = False
        self.winner = None
        self.hit_message = None
        self.hit_message_timer = 0
        self.fall_off_message = None
        self.fall_off_timer = 0
        
        self.wind = Wind()
    
    def check_bullet_platform_collision(self, projectile):
        """Check collision"""
        for platform in self.platforms:
            if platform.check_collision_point(projectile.x, projectile.y):
                return True
        
        if self.grass_ground.check_collision_point(projectile.x, projectile.y):
            return True
        
        return False
    
    def create_crater(self, x, y, radius):
        """Create crater"""
        for platform in self.platforms:
            if isinstance(platform, SolidGround):
                if (x >= platform.x and x <= platform.x + platform.width):
                    platform.add_crater(x, y, radius)
        
        if y >= self.grass_ground.y:
            self.grass_ground.add_crater(x, y, radius)
    
    def update(self, keys):
        """Update game"""
        if self.game_over:
            return
        
        self.wind.update()
        
        if self.camera_shake and not self.camera_shake.is_active():
            self.camera_shake = None
        if self.camera_shake:
            self.camera_shake.update()
        
        current_tank = self.tank1 if self.current_turn == 1 else self.tank2
        
        projectiles = current_tank.handle_input(keys, True, self.wind)
        if projectiles:
            if isinstance(projectiles, list):
                self.projectiles.extend(projectiles)
            else:
                self.projectiles.append(projectiles)
        
        tank1_alive = self.tank1.update(self.platforms)
        tank2_alive = self.tank2.update(self.platforms)
        
        if not tank1_alive:
            self.game_over = True
            self.winner = 2
            self.player2_wins += 1
            self.fall_off_message = "PLAYER 1 FELL!"
            self.fall_off_timer = 180
            return
        
        if not tank2_alive:
            self.game_over = True
            self.winner = 1
            self.player1_wins += 1
            self.fall_off_message = "PLAYER 2 FELL!"
            self.fall_off_timer = 180
            return
        
        # Update projectiles
        for projectile in self.projectiles[:]:
            projectile.update()
            
            if not projectile.active:
                self.projectiles.remove(projectile)
                continue
            
            proj_rect = projectile.get_rect()
            tank1_hitbox = self.tank1.get_hitbox_rect()
            tank2_hitbox = self.tank2.get_hitbox_rect()
            
            # Tank 1 hit
            if proj_rect.colliderect(tank1_hitbox):
                dist = math.sqrt((projectile.x - self.tank1.x)**2 + (projectile.y - self.tank1.y)**2)
                if dist < self.tank1.hitbox_radius:
                    self.tank1.take_damage(projectile.damage)
                    projectile.active = False
                    self.explosions.append(Explosion(projectile.x, projectile.y, size=85, color=projectile.color))
                    self.create_crater(projectile.x, projectile.y, projectile.impact_radius * 0.5)
                    self.create_particle_burst(projectile.x, projectile.y, projectile.color, 25)
                    self.camera_shake = CameraShake(5, 10)
                    self.hit_message = f"HIT! -{projectile.damage}"
                    self.hit_message_timer = 120
                    continue
            
            # Tank 2 hit
            if proj_rect.colliderect(tank2_hitbox):
                dist = math.sqrt((projectile.x - self.tank2.x)**2 + (projectile.y - self.tank2.y)**2)
                if dist < self.tank2.hitbox_radius:
                    self.tank2.take_damage(projectile.damage)
                    projectile.active = False
                    self.explosions.append(Explosion(projectile.x, projectile.y, size=85, color=projectile.color))
                    self.create_crater(projectile.x, projectile.y, projectile.impact_radius * 0.5)
                    self.create_particle_burst(projectile.x, projectile.y, projectile.color, 25)
                    self.camera_shake = CameraShake(5, 10)
                    self.hit_message = f"HIT! -{projectile.damage}"
                    self.hit_message_timer = 120
                    continue
            
            # Platform collision
            if self.check_bullet_platform_collision(projectile):
                impact_x, impact_y = projectile.x, projectile.y
                projectile.active = False
                
                self.explosions.append(Explosion(impact_x, impact_y, size=projectile.impact_radius * 0.8, color=projectile.color))
                self.create_crater(impact_x, impact_y, projectile.impact_radius * 0.5)
                self.create_particle_burst(impact_x, impact_y, projectile.color, 18)
                self.camera_shake = CameraShake(3, 8)
                
                # Area damage
                impact_radius = projectile.impact_radius
                
                tank1_dist = math.sqrt((self.tank1.x - impact_x)**2 + (self.tank1.y - impact_y)**2)
                if tank1_dist < impact_radius:
                    area_damage = int(projectile.area_damage * (1 - tank1_dist / impact_radius))
                    if area_damage > 0:
                        self.tank1.take_damage(area_damage)
                
                tank2_dist = math.sqrt((self.tank2.x - impact_x)**2 + (self.tank2.y - impact_y)**2)
                if tank2_dist < impact_radius:
                    area_damage = int(projectile.area_damage * (1 - tank2_dist / impact_radius))
                    if area_damage > 0:
                        self.tank2.take_damage(area_damage)
        
        # Update particles
        for particle in self.particles[:]:
            particle.update()
            if not particle.is_alive():
                self.particles.remove(particle)
        
        # Update explosions
        for explosion in self.explosions[:]:
            explosion.update()
            if not explosion.is_alive():
                self.explosions.remove(explosion)
        
        if self.hit_message_timer > 0:
            self.hit_message_timer -= 1
        
        if self.fall_off_timer > 0:
            self.fall_off_timer -= 1
        
        self.turn_timer += 1
        
        if current_tank.has_shot:
            if self.turn_timer > 90:
                current_tank.reset_turn()
                self.current_turn = 3 - self.current_turn
                self.turn_timer = 0
                self.turn_count += 1
        
        # Check death
        if not self.tank1.is_alive():
            self.game_over = True
            self.winner = 2
            self.player2_wins += 1
        elif not self.tank2.is_alive():
            self.game_over = True
            self.winner = 1
            self.player1_wins += 1
    
    def create_particle_burst(self, x, y, color, count=15):
        """Create particles"""
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(2, 12)
            vx = speed * math.cos(angle)
            vy = speed * math.sin(angle)
            particle = Particle(x, y, vx, vy, color, lifetime=70, size=random.randint(3, 8))
            self.particles.append(particle)
    
    def draw_compact_health_bar(self, surface, tank, x, y):
        """Draw compact health bar"""
        # Compact design - minimal space
        bar_width = 160
        
        # Background box
        bg_rect = pygame.Rect(x, y, bar_width + 10, 55)
        pygame.draw.rect(surface, BLACK, bg_rect)
        pygame.draw.rect(surface, tank.color, bg_rect, 2)
        
        # Tank name
        name_text = tiny_font.render(f"P{tank.player_num} {tank.tank_info['icon']}", True, tank.color)
        surface.blit(name_text, (x + 4, y + 3))
        
        # Health bar
        health_rect = pygame.Rect(x + 4, y + 18, bar_width, 12)
        pygame.draw.rect(surface, DARK_GRAY, health_rect)
        
        health_percent = tank.health / tank.max_health
        health_fill = pygame.Rect(x + 4, y + 18, bar_width * health_percent, 12)
        
        if health_percent > 0.5:
            color = GREEN
        elif health_percent > 0.25:
            color = ORANGE
        else:
            color = RED
        
        pygame.draw.rect(surface, color, health_fill)
        pygame.draw.rect(surface, tank.color, health_rect, 1)
        
        # HP Text
        hp_text = tiny_font.render(f"{int(tank.health)}/{tank.max_health}", True, WHITE)
        surface.blit(hp_text, (x + 4, y + 33))
    
    def draw(self, surface):
        """Draw everything"""
        surface.fill(SKY_BLUE)
        
        # Gradient sky
        for y in range(0, SCREEN_HEIGHT, 10):
            progress = y / SCREEN_HEIGHT
            color = (135 + int(70 * progress), 206 - int(70 * progress), 235)
            pygame.draw.line(surface, color, (0, y), (SCREEN_WIDTH, y), 10)
        
        self.grass_ground.draw(surface)
        
        for platform in self.platforms:
            platform.draw(surface)
        
        for explosion in self.explosions:
            explosion.draw(surface)
        
        for projectile in self.projectiles:
            projectile.draw(surface)
        
        for particle in self.particles:
            particle.draw(surface)
        
        self.tank1.draw(surface)
        self.tank2.draw(surface)
        
        # ===== COMPACT UI =====
        
        # Score bar (top)
        score_bar = pygame.Rect(SCREEN_WIDTH // 2 - 150, 5, 300, 28)
        pygame.draw.rect(surface, BLACK, score_bar)
        pygame.draw.rect(surface, GOLD, score_bar, 2)
        
        score_text = font.render(f"R{self.current_round} | P1: {self.player1_wins}  P2: {self.player2_wins}", 
                                True, GOLD)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, 19))
        surface.blit(score_text, score_rect)
        
        # Player 1 Health (top-left)
        self.draw_compact_health_bar(surface, self.tank1, 10, 40)
        
        # Player 2 Health (top-right)
        self.draw_compact_health_bar(surface, self.tank2, SCREEN_WIDTH - 180, 40)
        
        # Turn info (center-top)
        current_tank = self.tank1 if self.current_turn == 1 else self.tank2
        turn_box = pygame.Rect(SCREEN_WIDTH // 2 - 140, 40, 280, 55)
        pygame.draw.rect(surface, BLACK, turn_box)
        pygame.draw.rect(surface, current_tank.color, turn_box, 2)
        
        turn_text = font.render(f"P{self.current_turn} Turn", True, current_tank.color)
        surface.blit(turn_text, (SCREEN_WIDTH // 2 - 130, 48))
        
        bullet_info = BULLET_TYPES.get(current_tank.selected_bullet, BULLET_TYPES[1])
        bullet_text = tiny_font.render(f"Gun:{bullet_info['name']} Ang:{current_tank.angle}° Pwr:{int(current_tank.power)}", 
                                      True, WHITE)
        surface.blit(bullet_text, (SCREEN_WIDTH // 2 - 130, 70))
        
        # Wind display
        self.wind.draw(surface)
        
        # Bottom controls (single line)
        controls = "P1:[A/D]Move [W/S]Aim [↑/↓]Power [1-6]Gun [E]Ability [SPACE]Shoot  |  P2:[←/→]Move [↑/↓]Aim [W/S]Power [RETURN]Shoot"
        control_text = tiny_font.render(controls, True, GOLD)
        surface.blit(control_text, (10, SCREEN_HEIGHT - 22))
        
        # Messages (center)
        if self.hit_message_timer > 0:
            hit_text = large_font.render(self.hit_message, True, GOLD)
            surface.blit(hit_text, (SCREEN_WIDTH // 2 - 80, SCREEN_HEIGHT // 2 - 100))
        
        if self.fall_off_timer > 0:
            falloff_text = large_font.render(self.fall_off_message, True, ORANGE)
            surface.blit(falloff_text, (SCREEN_WIDTH // 2 - 120, SCREEN_HEIGHT // 2 - 50))
        
        # Game Over
        if self.game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(200)
            overlay.fill(BLACK)
            surface.blit(overlay, (0, 0))
            
            winner_text = large_font.render(f"PLAYER {self.winner} WINS!", True, GOLD)
            surface.blit(winner_text, (SCREEN_WIDTH // 2 - 180, SCREEN_HEIGHT // 2 - 80))
            
            if self.player1_wins >= 2 or self.player2_wins >= 2:
                series_winner = 1 if self.player1_wins >= 2 else 2
                series_text = font.render(f"SERIES WINNER: PLAYER {series_winner}!", True, GOLD)
                surface.blit(series_text, (SCREEN_WIDTH // 2 - 200, SCREEN_HEIGHT // 2 + 20))
                
                restart_text = small_font.render("Press [R] New | [Q] Quit", True, WHITE)
                surface.blit(restart_text, (SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 + 80))
            else:
                next_text = small_font.render("Press [SPACE] Next Round", True, GOLD)
                surface.blit(next_text, (SCREEN_WIDTH // 2 - 120, SCREEN_HEIGHT // 2 + 50))
        
        pygame.display.flip()


class TankSelection:
    """Tank selection screen"""
    def __init__(self):
        self.player1_selected = None
        self.player2_selected = None
        self.selection_complete = False
        self.selection_delay = [0, 0]
    
    def handle_input(self, keys):
        """Handle input"""
        self.selection_delay[0] += 1
        self.selection_delay[1] += 1
        
        if self.player1_selected is None and self.selection_delay[0] > 10:
            if keys[pygame.K_1]:
                self.player1_selected = 'attacker'
                self.selection_delay[0] = 0
            elif keys[pygame.K_2]:
                self.player1_selected = 'defender'
                self.selection_delay[0] = 0
        
        if self.player2_selected is None and self.player1_selected and self.selection_delay[1] > 10:
            if keys[pygame.K_1]:
                self.player2_selected = 'attacker'
                self.selection_delay[1] = 0
            elif keys[pygame.K_2]:
                self.player2_selected = 'defender'
                self.selection_delay[1] = 0
        
        if self.player1_selected and self.player2_selected:
            self.selection_complete = True
    
    def draw(self, surface):
        """Draw selection"""
        surface.fill(SKY_BLUE)
        
        for y in range(0, SCREEN_HEIGHT, 12):
            progress = y / SCREEN_HEIGHT
            color = (135 + int(70 * progress), 206 - int(70 * progress), 235)
            pygame.draw.line(surface, color, (0, y), (SCREEN_WIDTH, y), 12)
        
        title_text = huge_font.render("⚔️ TANK SELECTION ⚔️", True, GOLD)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 50))
        surface.blit(title_text, title_rect)
        
        # P1
        p1_title = title_font.render("PLAYER 1", True, BLUE)
        surface.blit(p1_title, (100, 150))
        
        att_box = pygame.Rect(100, 220, 380, 280)
        att_color = GOLD if self.player1_selected == 'attacker' else DARK_GRAY
        pygame.draw.rect(surface, BLACK, att_box)
        pygame.draw.rect(surface, att_color, att_box, 6)
        
        att_text = large_font.render("⚡ ATTACKER", True, RED)
        surface.blit(att_text, (130, 240))
        
        att_hp = font.render("150 HP", True, LIME)
        surface.blit(att_hp, (130, 310))
        
        att_dmg = font.render("+30% Damage", True, YELLOW)
        surface.blit(att_dmg, (130, 360))
        
        att_key = small_font.render("Press [1]", True, GOLD)
        surface.blit(att_key, (130, 420))
        
        def_box = pygame.Rect(550, 220, 380, 280)
        def_color = GOLD if self.player1_selected == 'defender' else DARK_GRAY
        pygame.draw.rect(surface, BLACK, def_box)
        pygame.draw.rect(surface, def_color, def_box, 6)
        
        def_text = large_font.render("🛡️ DEFENDER", True, BLUE)
        surface.blit(def_text, (580, 240))
        
        def_hp = font.render("200 HP", True, LIME)
        surface.blit(def_hp, (580, 310))
        
        def_dmg = font.render("-20% Damage", True, ORANGE)
        surface.blit(def_dmg, (580, 360))
        
        def_key = small_font.render("Press [2]", True, GOLD)
        surface.blit(def_key, (580, 420))
        
        # P2
        if self.player1_selected:
            p2_title = title_font.render("PLAYER 2", True, RED)
            surface.blit(p2_title, (1000, 150))
            
            p1_sel = font.render(f"P1: {TANK_TYPES[self.player1_selected]['name']}", True, BLUE)
            surface.blit(p1_sel, (1000, 190))
            
            att_box2 = pygame.Rect(1000, 240, 350, 240)
            att_color2 = GOLD if self.player2_selected == 'attacker' else DARK_GRAY
            pygame.draw.rect(surface, BLACK, att_box2)
            pygame.draw.rect(surface, att_color2, att_box2, 6)
            
            att_text2 = font.render("⚡ ATTACKER", True, RED)
            surface.blit(att_text2, (1030, 260))
            
            att_stats = small_font.render("150 HP | +30% DMG", True, WHITE)
            surface.blit(att_stats, (1030, 320))
            
            att_key2 = small_font.render("Press [1]", True, GOLD)
            surface.blit(att_key2, (1030, 360))
            
            def_box2 = pygame.Rect(1000, 500, 350, 240)
            def_color2 = GOLD if self.player2_selected == 'defender' else DARK_GRAY
            pygame.draw.rect(surface, BLACK, def_box2)
            pygame.draw.rect(surface, def_color2, def_box2, 6)
            
            def_text2 = font.render("🛡️ DEFENDER", True, BLUE)
            surface.blit(def_text2, (1030, 520))
            
            def_stats = small_font.render("200 HP | -20% DMG", True, WHITE)
            surface.blit(def_stats, (1030, 580))
            
            def_key2 = small_font.render("Press [2]", True, GOLD)
            surface.blit(def_key2, (1030, 620))
        
        # Status
        status_box = pygame.Rect(SCREEN_WIDTH // 2 - 300, SCREEN_HEIGHT - 120, 600, 100)
        pygame.draw.rect(surface, BLACK, status_box)
        pygame.draw.rect(surface, GOLD, status_box, 4)
        
        if not self.player1_selected:
            status = large_font.render("PLAYER 1: SELECT TANK", True, BLUE)
        elif not self.player2_selected:
            status = large_font.render("PLAYER 2: SELECT TANK", True, RED)
        else:
            status = large_font.render("🎮 READY TO BATTLE! 🎮", True, GOLD)
        
        status_rect = status.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 70))
        surface.blit(status, status_rect)
        
        pygame.display.flip()


def main():
    """Main game loop"""
    selection = TankSelection()
    game = None
    running = True
    game_started = False
    
    while running:
        keys = pygame.key.get_pressed()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if game_started and game.game_over:
                    if event.key == pygame.K_SPACE and game.player1_wins < 2 and game.player2_wins < 2:
                        game.current_round += 1
                        game.reset_round()
                    elif event.key == pygame.K_r:
                        selection = TankSelection()
                        game_started = False
                    elif event.key == pygame.K_q:
                        running = False
        
        if not game_started:
            selection.handle_input(keys)
            selection.draw(screen)
            
            if selection.selection_complete:
                game = Game(selection.player1_selected, selection.player2_selected)
                game_started = True
        else:
            game.update(keys)
            game.draw(screen)
        
        clock.tick(FPS)
    
    pygame.quit()


if __name__ == "__main__":
    main()