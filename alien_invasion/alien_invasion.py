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
            self.ship_invincible = False
            self.invincible_bufftime = 0
            self.bullet_speed = 15
            self.bullet_cooltime = 500  # milliseconds
            self.bullet_width = 3
            self.bullet_height = 15
            self.bullet_color = (60, 60, 60)
            self.bullet_line = 1
            self.bullet_buff_time = 0
            self.speed_buff_time = 0
            self.alien_speed = 3
            self.alien_drop_speed = 40
            self.alien_direction = 1  # 1 represents right; -1 represents left
            self.alien_odd = 3
            self.alien_reload = 100
            self.alien_points = 100
            self.boss_speed = 2
            self.boss_points = 1000
            self.boss_attack_cooltime = 5000  
            self.laser_color = (200, 0, 0)
            self.laser_width = 10
            self.laser_height = self.screen_height
            self.laser_duration = 2000  # 激光持续时间，单位为毫秒
            self.prop_size = 30
            self.prop_speed = 5
            self.shield_active = False
            self.shield_durability = 0
            

class GameStats:
    def __init__(self, ai_game):
        self.settings = ai_game.settings
        self.reset_stats()
        self.game_active = False
        self.high_score = self._load_high_score()

    def reset_stats(self):
        self.ships_left = self.settings.ship_num
        self.score = 0
        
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
        self.heart_image = pygame.image.load(r"C:\Users\hh\Desktop\python\alien_invasion\heart.png")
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
        if self.settings.ship_invincible:
            if (pygame.time.get_ticks() // 200) % 2 == 0:  
                self.screen.blit(self.image, self.rect)
        else:
            self.screen.blit(self.image, self.rect)
                 

    def update(self):
        current_time = pygame.time.get_ticks()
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

        if current_time > self.settings.speed_buff_time:
            self.settings.ship_speed = 20
            self.settings.speed_buff_time = 0
        if current_time > self.settings.invincible_bufftime:
            self.settings.ship_invincible = False
            self.settings.invincible_bufftime = 0

    def center_ship(self):
        self.rect.midbottom = self.screen_rect.midbottom
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)

class Shield():
    def __init__(self, ai_game, ship):
        self.screen = ai_game.screen
        self.settings = ai_game.settings
        self.ship = ship

    def draw_shield(self):
        self.Alpha = 100 + int(50 * math.sin(pygame.time.get_ticks() / 200)) #50-150循环变化
        self.shield_surface = pygame.Surface((self.ship.rect.width * 2, self.ship.rect.height * 2), pygame.SRCALPHA)
        time = pygame.time.get_ticks() * 0.005
        radius = self.ship.rect.height
        if self.settings.shield_active:     
            pygame.draw.circle(self.shield_surface, (0, 150, 255, self.Alpha),
                                (self.shield_surface.get_width() // 2, self.shield_surface.get_height() // 2), radius)
            self.screen.blit(self.shield_surface, self.shield_surface.get_rect(center=self.ship.rect.center))    
            for angle in range(0, 360, 30):
                x = self.ship.rect.centerx + int(radius * math.cos(math.radians(angle) + time))
                y = self.ship.rect.centery + int(radius * math.sin(math.radians(angle) + time))
                pygame.draw.circle(self.screen, (0, 150, 255), (x, y), 3)

class Bullet(pygame.sprite.Sprite):
    def __init__ (self,ai_game, offset_x=0):
        super().__init__()
        self.screen = ai_game.screen
        self.settings = ai_game.settings
        self.color = self.settings.bullet_color
        self.rect = pygame.Rect(0,0,self.settings.bullet_width,self.settings.bullet_height)
        self.rect.midtop = ai_game.ship.rect.midtop
        self.rect.x += offset_x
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
    def __init__(self, center):
        super().__init__()
        self.images = []
        for i in range(2):
            img = pygame.image.load(r"C:\Users\hh\Desktop\python\alien_invasion\explosion{}.png".format(i))
            self.images.append(img)
        self.frame_index = 0
        self.image = self.images[self.frame_index]
        self.rect = self.image.get_rect(center = center)
        self.frame_rate = 10
        self.animation_cycle = 5

    def update(self):
        self.frame_rate -= 1
        self.image = self.images[self.frame_rate // self.animation_cycle % 2]
        if self.frame_rate <= 0:
            self.kill()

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
        self.attacking = False

    def update(self):
        if not self.attacking:
            self.x += self.speed * self.alien_direction
            self.rect.x = float(self.x)
            screen_rect = self.screen.get_rect()
            if self.rect.right >= screen_rect.right or self.rect.left <= 0:
                self.alien_direction *= -1

        if self.health <= 50 and self.phase == 1: #变换形态
            self.phase = 2
            self.speed *= 2

        current_time = pygame.time.get_ticks()
        if current_time - self.attack_timer > self.settings.boss_attack_cooltime: 
            self.attack()
            self.attack_timer = current_time

    def take_damage(self, damage):
        self.health -= damage      

    def attack(self):   
        if self.phase == 1:
            bomb = Bomb(self.ai_game, self)
            self.ai_game.bombs.add(bomb)
        elif self.phase == 2:
            self.attacking = True
            laser = Laser(self.ai_game, self)
            self.ai_game.lasers.add(laser)

        pygame.time.set_timer(pygame.USEREVENT + 1, self.settings.laser_duration)

        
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

class Prop(pygame.sprite.Sprite):
    def __init__(self, ai_game):
        super().__init__()
        self.ai_game = ai_game
        self.screen = ai_game.screen
        self.seetings = ai_game.settings

    def update(self):
        self.rect.y += self.ai_game.settings.prop_speed
        if self.rect.top > self.ai_game.settings.screen_height:
            self.kill()


class Add_life_prop(Prop):
    def __init__(self, ai_game):
        super().__init__(ai_game)
        self.image = pygame.image.load(r"C:\Users\hh\Desktop\python\alien_invasion\add_life.png")
        self.image = pygame.transform.scale(self.image, (ai_game.settings.prop_size, ai_game.settings.prop_size))
        self.type = "life"
        self.rect = self.image.get_rect()
        self.rect.center = (random.randint(0, ai_game.settings.screen_width - self.rect.width), 0)

class Add_bullet_prop(Prop):
    def __init__(self, ai_game):
        super().__init__(ai_game)
        self.image = pygame.image.load(r"C:\Users\hh\Desktop\python\alien_invasion\add_bullet.png")
        self.image = pygame.transform.scale(self.image, (ai_game.settings.prop_size, ai_game.settings.prop_size))
        self.type = "bullet"
        self.rect = self.image.get_rect()
        self.rect.center = (random.randint(0, ai_game.settings.screen_width - self.rect.width), 0)

class Add_defend_prop(Prop):
    def __init__(self, ai_game):
        super().__init__(ai_game)
        self.image = pygame.image.load(r"C:\Users\hh\Desktop\python\alien_invasion\add_defend.png")
        self.image = pygame.transform.scale(self.image, (ai_game.settings.prop_size, ai_game.settings.prop_size))
        self.type = "defend"
        self.rect = self.image.get_rect()
        self.rect.center = (random.randint(0, ai_game.settings.screen_width - self.rect.width), 0)

class Add_speed_prop(Prop):
    def __init__(self, ai_game):
        super().__init__(ai_game)
        self.image = pygame.image.load(r"C:\Users\hh\Desktop\python\alien_invasion\add_speed.png")
        self.image = pygame.transform.scale(self.image, (ai_game.settings.prop_size, ai_game.settings.prop_size))
        self.type = "speed"
        self.rect = self.image.get_rect()
        self.rect.center = (random.randint(0, ai_game.settings.screen_width - self.rect.width), 0)

class AlienInvasion:

    def __init__(self):
        pygame.init()
        self.settings = GameSettings()
        self.screen = pygame.display.set_mode((self.settings.screen_width, self.settings.screen_height))
        self.stats = GameStats(self)
        self.ship = Ship(self)
        self.shield = Shield(self, self.ship)
        self.boss = None
        self.bombs = pygame.sprite.Group()
        self.lasers = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.aliens = pygame.sprite.Group()
        self.props = pygame.sprite.Group()   
        self.explosions = pygame.sprite.Group()
        self.aliens_reload = 0
        pygame.display.set_caption("Alien Invasion")

        self.play_button = Button(self, "Start")
        self.sb = Scoreboard(self)
        self.bgm = pygame.mixer.music.load(r"C:\Users\hh\Desktop\python\alien_invasion\bgm.mp3")
        pygame.mixer.music.play(-1)

    def run_game(self):
        clock = pygame.time.Clock()
        while True:
            self._check_events()
            if self.stats.game_active:
                self._music_update()
                self.ship.update()
                self._create_fleet()
                self._create_prop()
                self._fire_bullet()
                self._update_bullets()
                self._update_aliens()
                self._update_boss()
                self._update_bombs()
                self._update_lasers()
                self._update_props()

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
                
                elif event.type == pygame.USEREVENT + 1:
                    if self.boss:
                        self.boss.attacking = False
                        pygame.time.set_timer(pygame.USEREVENT + 1, 0)  # 关闭定时器

   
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
        self.props.draw(self.screen)
        self.aliens.draw(self.screen)
        self.shield.draw_shield()
        self.explosions.draw(self.screen)
        self.explosions.update()
        self.sb.show_score()
        if not self.stats.game_active:
            self.play_button.draw_button()
        pygame.display.flip()

    def _music_update(self):
        self.boom_sound = pygame.mixer.Sound(r"C:\Users\hh\Desktop\python\alien_invasion\boom.wav")
        self.shoot_sound = pygame.mixer.Sound(r"C:\Users\hh\Desktop\python\alien_invasion\shoot.wav")

    def _fire_bullet(self):
        cureent_time = pygame.time.get_ticks()
        last_time = getattr(self, 'last_bullet_time', 0)
        if cureent_time - last_time > self.settings.bullet_cooltime:
            lines = self.settings.bullet_line

            if lines == 1:
                self.bullets.add(Bullet(self))
            elif lines == 2:
                self.bullets.add(Bullet(self, offset_x=-10))
                self.bullets.add(Bullet(self, offset_x=10))
            else:
                self.bullets.add(Bullet(self, offset_x=-20))
                self.bullets.add(Bullet(self))
                self.bullets.add(Bullet(self, offset_x=20))

            self.shoot_sound.play()
            self.last_bullet_time = cureent_time

    def _update_bullets(self):
        self.bullets.update() # Update bullet positions
        current_time = pygame.time.get_ticks()

        if current_time > self.settings.bullet_buff_time:
            self.settings.bullet_line = 1
            self.settings.bullet_buff_time = 0

        for bullet in self.bullets.copy():
            if bullet.rect.bottom <= 0:
                self.bullets.remove(bullet)
            collisions = pygame.sprite.groupcollide(self.bullets,self.aliens,True,True)  
            if collisions:
                for aliens in collisions.values():
                    self.stats.score += self.settings.alien_points * len(aliens)
                    self.sb.prep_score()
                    self.sb.check_high_score()  
                    for alien in aliens:
                        explosion = Explosion(alien.rect.center)
                        self.explosions.add(explosion)
                        self.boom_sound.play()    

    def _update_bombs(self):
        self.bombs.update()
        bomb_crashed = pygame.sprite.spritecollideany(self.ship, self.bombs)
        if bomb_crashed and not self.settings.ship_invincible:
            self.bombs.remove(bomb_crashed)
            self._ship_hit()

    def _update_lasers(self):
        self.lasers.update()
        for laser in self.lasers.copy():
            if self.ship.rect.colliderect(laser.rect) and not self.settings.ship_invincible:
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

    def _create_prop(self):
        if random.random() < 0.005:
            prop_list = [Add_life_prop, Add_bullet_prop, Add_defend_prop, Add_speed_prop]
            choice = random.choice(prop_list)
            self.props.add(choice(self))  
            

    def _update_boss(self):
        if self.sb.stats.score % 1000 == 0 and self.sb.stats.score !=0 and self.boss is None:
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
                    break

    def _update_aliens(self):
        self.aliens.update()
        alien_crashed = pygame.sprite.spritecollideany(self.ship, self.aliens)
        if alien_crashed and not self.settings.ship_invincible:
            self.aliens.remove(alien_crashed)
            self._ship_hit()
        self._check_aliens_bottom()

    def _update_props(self):
        self.props.update()
        for prop in pygame.sprite.spritecollide(self.ship, self.props, True):
            if prop.type == "life":
                self.stats.ships_left += 1
                self.sb.prep_life()
            elif prop.type == "bullet":
                self.settings.bullet_line += 1
                self.settings.bullet_buff_time = pygame.time.get_ticks() + 10000
            elif prop.type == "defend":
                self.settings.shield_active = True
                self.settings.shield_durability = 1
            elif prop.type == "speed":
                self.settings.ship_speed += 5
                self.settings.speed_buff_time = pygame.time.get_ticks() + 5000


            
    def _check_aliens_bottom(self):
        screen_rect = self.screen.get_rect()
        for alien in self.aliens.sprites():
            if alien.rect.bottom >= screen_rect.bottom:
                self.aliens.remove(alien)
                self._ship_hit()
                break

    def _ship_hit(self):
        if self.settings.shield_durability:
            self.settings.shield_durability -= 1
            if self.settings.shield_durability <= 0:
                self.settings.shield_active = False
        else:
            explosion = Explosion(self.ship.rect.center)
            self.explosions.add(explosion)
            self.boom_sound.play()
            self.stats.ships_left -= 1
            self.sb.prep_life()
            if self.stats.ships_left <= 0:
                self.sb.prep_life()
                self.stats.game_active = False
            else:
                self.settings.ship_invincible = True
                self.settings.invincible_bufftime = pygame.time.get_ticks() + 2000  
                self.ship.center_ship()  
                sleep(0.2)

    def _check_play_button(self, mouse_pos):
        if self.play_button.rect.collidepoint(mouse_pos) and not self.stats.game_active:
            self.stats.reset_stats()
            self.bullets.empty()
            self.aliens.empty()
            self.props.empty()
            self._create_fleet()
            self.sb.prep_score()
            self.sb.prep_high_score()
            self.sb.prep_life()
            self.ship.center_ship()
            if self.boss:
                self.boss.kill()
                self.boss = None     
            self.stats.game_active = True
            

if __name__ == '__main__':
    ai = AlienInvasion()
    ai.run_game()
 