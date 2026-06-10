import pygame
import random
import math
from enum import Enum
from dataclasses import dataclass
from typing import List, Tuple

# Initialize Pygame
pygame.init()

# Screen dimensions
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 100, 255)
YELLOW = (255, 255, 0)
GOLD = (255, 215, 0)
PURPLE = (128, 0, 128)
CYAN = (0, 255, 255)

class WeaponType(Enum):
    SWORD = 1
    BOW = 2
    SPEAR = 3
    STAFF = 4
    BOMB = 5

@dataclass
class Vector2:
    x: float
    y: float
    
    def __add__(self, other):
        return Vector2(self.x + other.x, self.y + other.y)
    
    def __mul__(self, scalar):
        return Vector2(self.x * scalar, self.y * scalar)
    
    def length(self):
        return math.sqrt(self.x**2 + self.y**2)
    
    def normalize(self):
        l = self.length()
        if l == 0:
            return Vector2(0, 0)
        return Vector2(self.x / l, self.y / l)

class Suleiman:
    """The legendary warrior protagonist"""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 40
        self.height = 50
        self.health = 100
        self.max_health = 100
        self.speed = 5
        self.level = 1
        self.experience = 0
        self.exp_to_level = 100
        
        # Weapon system
        self.current_weapon = WeaponType.SWORD
        self.weapons = {
            WeaponType.SWORD: {"damage": 20, "cooldown": 30, "ammo": -1},
            WeaponType.BOW: {"damage": 15, "cooldown": 40, "ammo": 50},
            WeaponType.SPEAR: {"damage": 25, "cooldown": 50, "ammo": -1},
            WeaponType.STAFF: {"damage": 30, "cooldown": 60, "ammo": 30},
            WeaponType.BOMB: {"damage": 50, "cooldown": 80, "ammo": 10},
        }
        self.weapon_cooldown = 0
        self.rotation = 0
        
    def update(self, keys, mouse_pos):
        # Movement
        dx = 0
        dy = 0
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            dy = -self.speed
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            dy = self.speed
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            dx = -self.speed
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            dx = self.speed
        
        # Keep in bounds
        self.x = max(0, min(SCREEN_WIDTH - self.width, self.x + dx))
        self.y = max(0, min(SCREEN_HEIGHT - self.height, self.y + dy))
        
        # Rotation towards mouse
        dx_mouse = mouse_pos[0] - self.x
        dy_mouse = mouse_pos[1] - self.y
        self.rotation = math.atan2(dy_mouse, dx_mouse)
        
        # Weapon cooldown
        if self.weapon_cooldown > 0:
            self.weapon_cooldown -= 1
    
    def switch_weapon(self, weapon_type):
        if weapon_type in self.weapons:
            self.current_weapon = weapon_type
    
    def can_attack(self):
        return self.weapon_cooldown <= 0
    
    def attack(self):
        if self.can_attack():
            weapon = self.weapons[self.current_weapon]
            self.weapon_cooldown = weapon["cooldown"]
            return True
        return False
    
    def take_damage(self, damage):
        self.health -= damage
        return self.health <= 0
    
    def heal(self, amount):
        self.health = min(self.max_health, self.health + amount)
    
    def gain_experience(self, amount):
        self.experience += amount
        if self.experience >= self.exp_to_level:
            self.level_up()
    
    def level_up(self):
        self.level += 1
        self.experience = 0
        self.exp_to_level = int(self.exp_to_level * 1.5)
        self.max_health += 20
        self.health = self.max_health
    
    def draw(self, surface):
        # Body
        pygame.draw.circle(surface, GOLD, (int(self.x + self.width//2), int(self.y + self.height//2)), 20)
        # Head
        pygame.draw.circle(surface, (255, 200, 100), (int(self.x + self.width//2), int(self.y + 10)), 10)
        # Direction indicator
        end_x = self.x + self.width//2 + math.cos(self.rotation) * 25
        end_y = self.y + self.height//2 + math.sin(self.rotation) * 25
        pygame.draw.line(surface, RED, (int(self.x + self.width//2), int(self.y + self.height//2)), (int(end_x), int(end_y)), 3)
        
        # Health bar
        pygame.draw.rect(surface, RED, (self.x - 10, self.y - 20, self.width + 20, 5))
        health_percentage = self.health / self.max_health
        pygame.draw.rect(surface, GREEN, (self.x - 10, self.y - 20, (self.width + 20) * health_percentage, 5))

class Projectile:
    """Base projectile class"""
    def __init__(self, x, y, vx, vy, damage, size=5, color=WHITE):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.damage = damage
        self.size = size
        self.color = color
        self.lifetime = 300
    
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.lifetime -= 1
        return self.lifetime > 0
    
    def draw(self, surface):
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.size)
    
    def get_rect(self):
        return pygame.Rect(self.x - self.size, self.y - self.size, self.size * 2, self.size * 2)

class Enemy:
    """Enemy class with different types"""
    def __init__(self, x, y, enemy_type=0):
        self.x = x
        self.y = y
        self.enemy_type = enemy_type  # 0: basic, 1: fast, 2: tanky
        
        if enemy_type == 0:  # Basic
            self.health = 20
            self.speed = 2
            self.damage = 5
            self.size = 15
            self.color = RED
        elif enemy_type == 1:  # Fast
            self.health = 10
            self.speed = 4
            self.damage = 3
            self.size = 10
            self.color = CYAN
        else:  # Tanky
            self.health = 50
            self.speed = 1
            self.damage = 8
            self.size = 25
            self.color = PURPLE
        
        self.max_health = self.health
        self.attack_cooldown = 0
    
    def update(self, player_x, player_y):
        # Move towards player
        dx = player_x - self.x
        dy = player_y - self.y
        distance = math.sqrt(dx**2 + dy**2)
        
        if distance > 0:
            self.x += (dx / distance) * self.speed
            self.y += (dy / distance) * self.speed
        
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
    
    def take_damage(self, damage):
        self.health -= damage
        return self.health <= 0
    
    def draw(self, surface):
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.size)
        # Health bar
        pygame.draw.rect(surface, RED, (self.x - self.size, self.y - self.size - 10, self.size * 2, 3))
        health_percentage = self.health / self.max_health
        pygame.draw.rect(surface, GREEN, (self.x - self.size, self.y - self.size - 10, self.size * 2 * health_percentage, 3))
    
    def get_rect(self):
        return pygame.Rect(self.x - self.size, self.y - self.size, self.size * 2, self.size * 2)

class Powerup:
    """Powerup items"""
    def __init__(self, x, y, powerup_type=0):
        self.x = x
        self.y = y
        self.powerup_type = powerup_type  # 0: health, 1: ammo, 2: speed
        self.size = 10
        self.lifetime = 300
        
        if powerup_type == 0:
            self.color = GREEN
        elif powerup_type == 1:
            self.color = YELLOW
        else:
            self.color = CYAN
    
    def update(self):
        self.lifetime -= 1
        return self.lifetime > 0
    
    def draw(self, surface):
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.size)
    
    def get_rect(self):
        return pygame.Rect(self.x - self.size, self.y - self.size, self.size * 2, self.size * 2)

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("HAYGLON - Suleiman's Battle")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        
        self.reset_game()
    
    def reset_game(self):
        self.player = Suleiman(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.projectiles: List[Projectile] = []
        self.enemies: List[Enemy] = []
        self.powerups: List[Powerup] = []
        self.score = 0
        self.wave = 1
        self.wave_timer = 0
        self.enemy_spawn_timer = 0
        self.running = True
    
    def spawn_enemies(self):
        """Spawn enemies based on wave"""
        enemy_count = min(3 + self.wave, 15)
        for _ in range(enemy_count):
            x = random.randint(0, SCREEN_WIDTH)
            y = random.choice([random.randint(0, 50), random.randint(SCREEN_HEIGHT - 50, SCREEN_HEIGHT)])
            enemy_type = random.choices([0, 1, 2], weights=[60, 25, 15])[0]
            self.enemies.append(Enemy(x, y, enemy_type))
    
    def handle_input(self):
        keys = pygame.key.get_pressed()
        mouse_pos = pygame.mouse.get_pos()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    self.player.switch_weapon(WeaponType.SWORD)
                elif event.key == pygame.K_2:
                    self.player.switch_weapon(WeaponType.BOW)
                elif event.key == pygame.K_3:
                    self.player.switch_weapon(WeaponType.SPEAR)
                elif event.key == pygame.K_4:
                    self.player.switch_weapon(WeaponType.STAFF)
                elif event.key == pygame.K_5:
                    self.player.switch_weapon(WeaponType.BOMB)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left click
                    self.shoot()
        
        self.player.update(keys, mouse_pos)
    
    def shoot(self):
        if not self.player.attack():
            return
        
        weapon = self.player.weapons[self.player.current_weapon]
        damage = weapon["damage"]
        
        # Weapon-specific projectile behavior
        if self.player.current_weapon == WeaponType.SWORD:
            # Melee: hit nearby enemies
            self.melee_attack(damage)
        elif self.player.current_weapon == WeaponType.BOW:
            # Single arrow
            self.create_projectile(damage, 1, 8, YELLOW)
        elif self.player.current_weapon == WeaponType.SPEAR:
            # Fast spear
            self.create_projectile(damage, 1, 12, GOLD)
        elif self.player.current_weapon == WeaponType.STAFF:
            # Magic projectiles (3-way)
            for offset in [-0.5, 0, 0.5]:
                angle = self.player.rotation + offset
                vx = math.cos(angle) * 8
                vy = math.sin(angle) * 8
                proj = Projectile(
                    self.player.x + self.player.width//2,
                    self.player.y + self.player.height//2,
                    vx, vy, damage, 7, PURPLE
                )
                self.projectiles.append(proj)
        elif self.player.current_weapon == WeaponType.BOMB:
            # Bomb with slower speed
            self.create_projectile(damage, 1, 5, RED)
    
    def create_projectile(self, damage, ammo_cost, speed, color):
        vx = math.cos(self.player.rotation) * speed
        vy = math.sin(self.player.rotation) * speed
        proj = Projectile(
            self.player.x + self.player.width//2,
            self.player.y + self.player.height//2,
            vx, vy, damage, 5, color
        )
        self.projectiles.append(proj)
    
    def melee_attack(self, damage):
        """Sword melee attack hits nearby enemies"""
        attack_range = 60
        for enemy in self.enemies[:]:
            dx = enemy.x - self.player.x
            dy = enemy.y - self.player.y
            distance = math.sqrt(dx**2 + dy**2)
            if distance < attack_range:
                if enemy.take_damage(damage):
                    self.enemies.remove(enemy)
                    self.score += 10 * self.player.level
                    self.player.gain_experience(10)
                    if random.random() < 0.3:
                        self.powerups.append(Powerup(enemy.x, enemy.y, random.randint(0, 2)))
    
    def update(self):
        # Update player
        self.handle_input()
        
        # Update and draw projectiles
        for proj in self.projectiles[:]:
            if not proj.update():
                self.projectiles.remove(proj)
        
        # Update enemies
        for enemy in self.enemies[:]:
            enemy.update(self.player.x, self.player.y)
            
            # Check collision with projectiles
            for proj in self.projectiles[:]:
                if enemy.get_rect().colliderect(proj.get_rect()):
                    if enemy.take_damage(proj.damage):
                        self.enemies.remove(enemy)
                        self.score += 10 * self.player.level
                        self.player.gain_experience(10)
                        if random.random() < 0.3:
                            self.powerups.append(Powerup(enemy.x, enemy.y, random.randint(0, 2)))
                    if proj in self.projectiles:
                        self.projectiles.remove(proj)
                    break
            
            # Check collision with player
            if enemy.get_rect().colliderect(pygame.Rect(self.player.x, self.player.y, self.player.width, self.player.height)):
                if self.player.take_damage(enemy.damage):
                    self.running = False
        
        # Update powerups
        for powerup in self.powerups[:]:
            if not powerup.update():
                self.powerups.remove(powerup)
            elif powerup.get_rect().colliderect(pygame.Rect(self.player.x, self.player.y, self.player.width, self.player.height)):
                if powerup.powerup_type == 0:
                    self.player.heal(30)
                elif powerup.powerup_type == 1:
                    self.weapons[self.player.current_weapon]["ammo"] = min(999, self.weapons[self.player.current_weapon]["ammo"] + 20)
                elif powerup.powerup_type == 2:
                    self.player.speed = min(10, self.player.speed + 1)
                self.powerups.remove(powerup)
        
        # Spawn enemies
        self.wave_timer += 1
        if len(self.enemies) < 3 + self.wave and self.wave_timer > 120:
            self.spawn_enemies()
            self.wave_timer = 0
    
    def draw(self):
        self.screen.fill(BLACK)
        
        # Draw game objects
        self.player.draw(self.screen)
        
        for projectile in self.projectiles:
            projectile.draw(self.screen)
        
        for enemy in self.enemies:
            enemy.draw(self.screen)
        
        for powerup in self.powerups:
            powerup.draw(self.screen)
        
        # Draw HUD
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        level_text = self.small_font.render(f"Level: {self.player.level}", True, YELLOW)
        wave_text = self.small_font.render(f"Wave: {self.wave}", True, CYAN)
        weapon_text = self.small_font.render(f"Weapon: {self.player.current_weapon.name}", True, GOLD)
        health_text = self.small_font.render(f"Health: {self.player.health}/{self.player.max_health}", True, GREEN)
        enemies_text = self.small_font.render(f"Enemies: {len(self.enemies)}", True, RED)
        
        self.screen.blit(score_text, (10, 10))
        self.screen.blit(level_text, (10, 50))
        self.screen.blit(wave_text, (10, 80))
        self.screen.blit(weapon_text, (SCREEN_WIDTH - 250, 10))
        self.screen.blit(health_text, (SCREEN_WIDTH - 250, 50))
        self.screen.blit(enemies_text, (SCREEN_WIDTH - 250, 80))
        
        # Controls
        controls = [
            "WASD/Arrows: Move | Mouse: Aim | Click: Attack",
            "1-5: Switch Weapon (Sword/Bow/Spear/Staff/Bomb)"
        ]
        for i, control in enumerate(controls):
            control_text = self.small_font.render(control, True, WHITE)
            self.screen.blit(control_text, (10, SCREEN_HEIGHT - 60 + i * 25))
        
        pygame.display.flip()
    
    def run(self):
        self.spawn_enemies()
        
        while self.running and self.player.health > 0:
            self.update()
            self.draw()
            self.clock.tick(60)
        
        # Game Over screen
        self.show_game_over()
    
    def show_game_over(self):
        game_over = True
        while game_over:
            self.screen.fill(BLACK)
            
            game_over_text = pygame.font.Font(None, 72).render("GAME OVER", True, RED)
            final_score = self.font.render(f"Final Score: {self.score}", True, YELLOW)
            final_level = self.font.render(f"Level Reached: {self.player.level}", True, YELLOW)
            restart_text = self.font.render("Press R to Restart or Q to Quit", True, WHITE)
            
            self.screen.blit(game_over_text, (SCREEN_WIDTH//2 - 250, SCREEN_HEIGHT//2 - 150))
            self.screen.blit(final_score, (SCREEN_WIDTH//2 - 150, SCREEN_HEIGHT//2 - 50))
            self.screen.blit(final_level, (SCREEN_WIDTH//2 - 150, SCREEN_HEIGHT//2))
            self.screen.blit(restart_text, (SCREEN_WIDTH//2 - 200, SCREEN_HEIGHT//2 + 100))
            
            pygame.display.flip()
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    game_over = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        self.reset_game()
                        self.run()
                    elif event.key == pygame.K_q:
                        game_over = False
            
            self.clock.tick(60)

if __name__ == "__main__":
    game = Game()
    game.run()
    pygame.quit()
