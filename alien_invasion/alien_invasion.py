import sys
import pygame
import random
from time import sleep
import math

class GameSettings:
        def __init__(self):
            self.screen_width = 1200
            self.screen_height = 800
            self.bg_color = (230, 230, 230)
            self.ship_speed = 20
            self.ship_num = 3
            self.bullet_speed = 15
            self.bullet_cooltime = 500  # milliseconds
            self.bullet_width = 3
            self.bullet_height = 15
            self.bullet_color = (60, 60, 60)
            self.alien_speed = 3
            self.alien_drop_speed = 40
            self.alien_direction = 1  # 1 represents right; -1 represents left
            self.alien_odd = 3
            self.alien_reload = 100
            self.alien_points = 100
            self.boss_speed = 2
            self.boss_points = 1000
            self.laser_color = (200, 0, 0)
            self.laser_width = 10
            self.laser_height = self.screen_height
            self.laser_duration = 2000  # 激光持续时间，单位为毫秒

class GameStats:
    def __init__(self, ai_game):
        self.settings = ai_game.settings
        self.reset_stats()

        self.game_active = False
        self.high_score = self._load_high_score()

    def reset_stats(self):
        self.ships_left = self.settings.ship_num
        self.score = 1000
        
    def _load_high_score(self):
        try:
            with open("high_score.text", "r") as f:
                return int(f.read())
        except FileNotFoundError:
            return 0    

class Button:
    def __init__(self, ai_game, msg):
        self.screen = ai_game.screen
        self.screen_rect = self.screen.get_rect()
        self.width, self.height = 200, 50
        self.button_color = (0, 255, 0)
        self.text_color = (255, 255, 255)
        self.font = pygame.font.SysFont(None, 48)
        self.rect = pygame.Rect(0, 0, self.width, self.height)
        self.rect.center = self.screen_rect.center
        self._prep_msg(msg)

    def _prep_msg(self, msg):
        self.msg_image = self.font.render(msg, True, self.text_color, self.button_color)
        self.msg_image_rect = self.msg_image.get_rect()
        self.msg_image_rect.center = self.rect.center

    def draw_button(self):
        self.screen.fill(self.button_color, self.rect) # Fill the button with color
        self.screen.blit(self.msg_image, self.msg_image_rect)

class Scoreboard:
    def __init__(self, ai_game):
        self.screen = ai_game.screen
        self.screen_rect = self.screen.get_rect()
        self.settings = ai_game.settings
        self.stats = ai_game.stats
        self.text_color = (30, 30, 30)
        self.font = pygame.font.SysFont(None, 48)
        self.prep_score()
        self.prep_high_score()
        self.prep_life()

    def prep_score(self):
        score_str = f"{self.stats.score:,}"
        self.score_image = self.font.render(score_str, True, self.text_color, self.settings.bg_color)
        self.score_rect = self.score_image.get_rect()
        self.score_rect.right = self.screen_rect.right - 20
        self.score_rect.top = 20

    def prep_high_score(self):
        high_score_str = f"{self.stats.high_score:,}"
        self.high_score_image = self.font.render(high_score_str, True, self.text_color, self.settings.bg_color)
        self.high_score_rect = self.high_score_image.get_rect()
        self.high_score_rect.right = self.screen_rect.right - 20
        self.high_score_rect.top = 50

    def prep_life(self):
        self.hearts = []
        self.heart_image = pygame.image.load(r"C:\Users\hh\Desktop\python\alien_invasion\heart.bmp")
        self.heart_image = pygame.transform.scale(self.heart_image, (40, 40))
        
        for life_num in range(self.stats.ships_left):
            self.heart_rect = self.heart_image.get_rect()
            self.heart_rect.x = 10 + life_num * (self.heart_rect.width + 10)
            self.heart_rect.y = self.screen_rect.bottom - self.heart_rect.height - 10
            self.hearts.append(self.heart_rect)
              
    def show_score(self):
        self.screen.blit(self.score_image, self.score_rect)
        self.screen.blit(self.high_score_image, self.high_score_rect)
        for heart_rect in self.hearts:
            self.screen.blit(self.heart_image, heart_rect)

    def check_high_score(self):
        if self.stats.score > self.stats.high_score:
            self.stats.high_score = self.stats.score
            with open("high_score.text", "w") as f:
                f.write(str(self.stats.high_score))

class Ship(pygame.sprite.Sprite):
    def __init__(self, ai_game):
        super().__init__()
        self.screen = ai_game.screen
        self.settings = ai_game.settings
        self.screen_rect = ai_game.screen.get_rect()
        self.image = pygame.image.load(r"C:\Users\hh\Desktop\python\alien_invasion\ship.gif")
        self.rect = self.image.get_rect()
        self.rect.midbottom = self.screen_rect.midbottom
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)
        self.moving_right = False
        self.moving_left = False
        self.moving_up = False
        self.moving_down = False

    def blitme(self):
        self.screen.blit(self.image, self.rect)

    def update(self):
        if self.moving_right and self.rect.right < self.screen_rect.right:
            self.x += self.settings.ship_speed
        if self.moving_left and self.rect.left > 0:
            self.x -= self.settings.ship_speed
        if self.moving_up and self.rect.top > 0:
            self.y -= self.settings.ship_speed
        if self.moving_down and self.rect.bottom < self.screen_rect.bottom:
            self.y += self.settings.ship_speed
        self.rect.x = self.x
        self.rect.y = self.y

    def center_ship(self):
        self.rect.midbottom = self.screen_rect.midbottom
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)

class Bullet(pygame.sprite.Sprite):
    def __init__ (self,ai_game):
        super().__init__()
        self.screen = ai_game.screen
        self.settings = ai_game.settings
        self.color = self.settings.bullet_color
        self.rect = pygame.Rect(0,0,self.settings.bullet_width,self.settings.bullet_height)
        self.rect.midtop = ai_game.ship.rect.midtop
        self.y = float(self.rect.y)

    def update(self):
        self.y -= self.settings.bullet_speed
        self.rect.y = self.y

    def draw_bullet(self):
        pygame.draw.rect(self.screen, self.color, self.rect)

class Alien(pygame.sprite.Sprite):
    def __init__(self, ai_game):
        super().__init__()
        self.ai_game = ai_game
        self.screen = ai_game.screen
        self.settings = ai_game.settings
        self.image = pygame.image.load(r"C:\Users\hh\Desktop\python\alien_invasion\alien.gif")
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, self.settings.screen_width-self.rect.width)
        self.rect.y = self.rect.height
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)
        self.alien_direction = 1
    

    def update(self):
        self.y += self.settings.alien_speed
        self.rect.y = float(self.y)


class Alien_Wave(Alien):
    def __init__(self, ai_game):
        super().__init__(ai_game)

    def update(self):
        self.x += self.settings.alien_speed * self.alien_direction
        self.rect.x = float(self.x)
        screen_rect = self.screen.get_rect()
        if self.rect.right >= screen_rect.right or self.rect.left <= 0:
            self.alien_direction *= -1
            self.rect.y += self.settings.alien_drop_speed

class Alien_Trace(Alien):
    def __init__(self, ai_game, ship):
        super().__init__(ai_game)
        self.ship = ship

    def update(self):
        ship_x, ship_y = self.ship.rect.center
        dx = ship_x - self.rect.centerx
        dy = ship_y - self.rect.centery
        distance = math.hypot(dx, dy)

        if distance != 0:
            dx /= distance
            dy /= distance
            self.rect.x += dx * self.settings.alien_speed
            self.rect.y += dy * self.settings.alien_speed

class Explosion(pygame.sprite.Sprite):
    def __init__(self, actor):
        super().__init__()
        self.explosion_images = r"C:\Users\hh\Desktop\python\alien_invasion\explosion"
        self.rect = self.explosion_images.get_rect(center = actor.rect.center)
        self.frame_index = 0

class Boss(Alien):
    def __init__(self, ai_game):
        super().__init__(ai_game)
        self.ai_game = ai_game
        self.screen = ai_game.screen
        self.settings = ai_game.settings
        self.image = pygame.image.load(r"C:\Users\hh\Desktop\python\alien_invasion\boss.png")
        self.health = 100
        self.phase = 1
        self.speed = self.settings.boss_speed
        self.boss = None
        self.attack_timer = pygame.time.get_ticks()

    def update(self):
        self.x += self.speed * self.alien_direction
        self.rect.x = float(self.x)
        screen_rect = self.screen.get_rect()
        if self.rect.right >= screen_rect.right or self.rect.left <= 0:
            self.alien_direction *= -1

        if self.health <= 50 and self.phase == 1: #变换形态
            self.phase = 2
            self.speed *= 1.5

        current_time = pygame.time.get_ticks()
        if current_time - self.attack_timer > 2000: #每2秒攻击一次
            self.attack()
            self.attack_timer = current_time

    def take_damage(self, damage):
        self.health -= damage      

    def attack(self):
        if self.phase == 1:
            bomb = Bomb(self.ai_game, self)
            self.ai_game.bombs.add(bomb)
        elif self.phase == 2:
            laser = Laser(self.ai_game, self)
            self.ai_game.lasers.add(laser)
        
    def blitme(self):
        self.screen.blit(self.image, self.rect)
            

class Bomb(pygame.sprite.Sprite):
    def __init__(self, ai_game, boss):
        super().__init__()
        self.settings = ai_game.settings
        self.screen = ai_game.screen
        self.ai_game = ai_game
        self.image = pygame.image.load(r"C:\Users\hh\Desktop\python\alien_invasion\bomb.gif")
        self.rect = self.image.get_rect()
        self.rect.center = boss.rect.center
        self.speed_y = 8

    def update(self):
        self.rect.y += self.speed_y
        if self.rect.top > self.ai_game.settings.screen_height:
            self.kill()

    def blitme(self):
        self.screen.blit(self.image, self.rect)

class Laser(pygame.sprite.Sprite):
    def __init__(self, ai_game, boss):
        super().__init__()
        self.settings = ai_game.settings
        self.screen = ai_game.screen
        self.ai_game = ai_game  
        self.rect = pygame.Rect(0, 0, self.settings.laser_width, self.settings.laser_height)
        self.rect.midtop = boss.rect.midbottom
        self.active_time = pygame.time.get_ticks()
        

    def update(self):
        current_time = pygame.time.get_ticks()
        if current_time - self.active_time > self.settings.laser_duration:
            self.kill()
    
    def draw_laser(self):
        pygame.draw.rect(self.screen, self.settings.laser_color, self.rect)

class AlienInvasion:

    def __init__(self):
        pygame.init()
        self.settings = GameSettings()
        self.screen = pygame.display.set_mode((self.settings.screen_width, self.settings.screen_height))
        self.stats = GameStats(self)
        self.ship = Ship(self)
        self.boss = Boss(self)
        self.bombs = pygame.sprite.Group()
        self.lasers = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.aliens = pygame.sprite.Group()   
        self.aliens_reload = 0
        pygame.display.set_caption("Alien Invasion")

        self.play_button = Button(self, "Start")
        self.sb = Scoreboard(self)

    def run_game(self):
        clock = pygame.time.Clock()
        while True:
            self._check_events()
            if self.stats.game_active:
                self.ship.update()
                # self._create_fleet()
                self._update_bullets()
                self._update_aliens()
                self._update_boss()
                self._update_bombs()
                self._update_lasers()

            self._update_screen()
            clock.tick(60)
    
    def _check_events(self):
        for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    sys.exit()
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_a:
                        self.ship.moving_left = True
                    elif event.key == pygame.K_d:
                        self.ship.moving_right = True
                    elif event.key == pygame.K_ESCAPE:
                        sys.exit()
                    elif event.key == pygame.K_SPACE:
                        new_bullet = Bullet(self)
                        self.bullets.add(new_bullet)
                    elif event.key == pygame.K_w:
                        self.ship.moving_up = True
                    elif event.key == pygame.K_s:
                        self.ship.moving_down = True
                elif event.type == pygame.KEYUP:
                    if event.key == pygame.K_a:
                        self.ship.moving_left = False
                    elif event.key == pygame.K_d:
                        self.ship.moving_right = False
                    elif event.key == pygame.K_w:
                        self.ship.moving_up = False
                    elif event.key == pygame.K_s:
                        self.ship.moving_down = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    mouse_pos = pygame.mouse.get_pos()
                    self._check_play_button(mouse_pos)

   
    def _update_screen(self):
        self.screen.fill(self.settings.bg_color)
        self.ship.blitme()
        if self.boss:
            self.boss.blitme()
        for bullet in self.bullets.sprites():
            bullet.draw_bullet()
        for bomb in self.bombs.sprites():
            bomb.blitme()
        for laser in self.lasers.sprites():
            laser.draw_laser()
        self.aliens.draw(self.screen)
        self.sb.show_score()
        if not self.stats.game_active:
            self.play_button.draw_button()
        pygame.display.flip()

    def _update_bullets(self):
        last_time = getattr(self, 'last_bullet_time', 0)
        self.bullets.update() # Update bullet positions
        cureent_time = pygame.time.get_ticks()
        if cureent_time - last_time > self.settings.bullet_cooltime:
            new_bullet = Bullet(self)
            self.bullets.add(new_bullet)
            self.last_bullet_time = cureent_time

        for bullet in self.bullets.copy():
            if bullet.rect.bottom <= 0:
                self.bullets.remove(bullet)
            collisions = pygame.sprite.groupcollide(self.bullets,self.aliens,True,True)  
            if collisions:
                for aliens in collisions.values():
                    self.stats.score += self.settings.alien_points * len(aliens)
                    self.sb.prep_score()
                    self.sb.check_high_score()      

    def _update_bombs(self):
        self.bombs.update()
        bomb_crashed = pygame.sprite.spritecollideany(self.ship, self.bombs)
        if bomb_crashed:
            self.bombs.remove(bomb_crashed)
            self._ship_hit()

    def _update_lasers(self):
        self.lasers.update()
        for laser in self.lasers.copy():
            if self.ship.rect.colliderect(laser.rect):
                self._ship_hit()
                

    def _create_fleet(self):
        if self.aliens_reload:
            self.aliens_reload -= 1
        elif len(self.aliens) < 20  and int(random.random() * self.settings.alien_odd) == 0:
            alien = Alien(self)
            alien_wave = Alien_Wave(self)
            alien_trace = Alien_Trace(self, self.ship)
            # self.aliens.add(alien)
            # self.aliens.add(alien_wave)
            self.aliens.add(alien_trace)
            self.aliens_reload = self.settings.alien_reload

    def _update_boss(self):
        if self.sb.stats.score % 1000 == 0 and self.boss is None:
            self.boss = Boss(self)
        if self.boss:
            self.boss.update()
            boss_hit = pygame.sprite.spritecollide(self.boss, self.bullets, True)
            for bullet in boss_hit:
                self.boss.take_damage(10)
                if self.boss.health <= 0:
                    self.boss.kill() 
                    self.boss = None
                    self.stats.score += self.settings.boss_points
                    self.sb.prep_score()
                    self.sb.check_high_score()

    def _update_aliens(self):
        self.aliens.update()
        alien_crashed = pygame.sprite.spritecollideany(self.ship, self.aliens)
        if alien_crashed:
            self.aliens.remove(alien_crashed)
            self._ship_hit()
        self._check_aliens_bottom()
            
    def _check_aliens_bottom(self):
        screen_rect = self.screen.get_rect()
        for alien in self.aliens.sprites():
            if alien.rect.bottom >= screen_rect.bottom:
                self.aliens.remove(alien)
                self._ship_hit()
                break

    def _ship_hit(self):
        self.stats.ships_left -= 1
        self.sb.prep_life()
        if self.stats.ships_left <= 0:
            self.sb.prep_life()
            self.stats.game_active = False
        else:  
            self.ship.center_ship()  
            sleep(0.2)

    def _check_play_button(self, mouse_pos):
        if self.play_button.rect.collidepoint(mouse_pos) and not self.stats.game_active:
            self.stats.reset_stats()
            self.bullets.empty()
            self.aliens.empty()
            self._create_fleet()
            self.sb.prep_score()
            self.sb.prep_high_score()
            self.sb.prep_life()
            self.ship.center_ship()
            self.stats.game_active = True
            


if __name__ == '__main__':
    ai = AlienInvasion()
    ai.run_game()
 