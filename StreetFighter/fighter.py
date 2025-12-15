import pygame

class Fighter():
    def __init__(self, player, x, y, flip, data, sprite_sheet, animation_steps, sound):
        self.player = player
        self.size = data[0]
        self.image_scale = data[1]
        self.offset = data[2]
        self.flip = flip
        self.animation_list = self.load_images(sprite_sheet, animation_steps)
        self.action = 0# 0: idle, 1: walk, 2: jump, 3: attack1, 4: attack2, 5: hit, 6: death
        self.frame_index = 0
        self.image = self.animation_list[self.action][self.frame_index]
        self.update_time = pygame.time.get_ticks()
        self.rect = pygame.Rect(x, y, 80, 180)
        self.vel_y = 0
        self.running = False
        self.jump = False
        self.attacking = False
        self.attack_type = 0  # 0: no attack, 1: attack type 1, 2: attack type 2
        self.attack_cooldown = 0
        self.attack_sound = sound
        self.hit = False
        self.health = 100  # Example health attribute
        self.alive = True  # Example alive attribute

    def load_images(self, sprite_sheet, animation_steps):
        #extract images forom sprite sheet
        animation_list = []
        for y, animation in enumerate(animation_steps):
          temp_img_list = []
          for x in range(animation):
            temp_image = sprite_sheet.subsurface(x * self.size, y * self.size, self.size, self.size) # Example dimensions
            temp_img_list.append(pygame.transform.scale(temp_image, (self.size * self.image_scale, self.size * self.image_scale)))
          animation_list.append(temp_img_list)       
        return animation_list


    def move(self, screen_width, screen_height, surface, target, round_over):

        SPEED = 10
        GRAVITY = 2
        dx = 0
        dy = 0
        self.running = False
        self.attack_type = 0

        #get keys pressed
        key = pygame.key.get_pressed()

        #can only move if not attacking
        if self.attacking == False and self.alive == True and round_over == False:
        #check player 1 controls
            if self.player == 1:
            #movement
                if key[pygame.K_a]:
                 dx = -SPEED
                 self.running = True

                if key[pygame.K_d]:
                 dx = SPEED
                 self.running = True
            #jump
                if key[pygame.K_w] and self.jump == False:
                 self.vel_y = -30
                 self.jump = True
            #attack
                if key[pygame.K_r] or key[pygame.K_t]:
                 self.attack(target)

                #determine which attack type to use
                if key[pygame.K_r]:
                    self.attack_type = 1
                if key[pygame.K_t]:
                    self.attack_type = 2

            #check player 2 controls
            if self.player == 2:
            #movement
                if key[pygame.K_LEFT]:
                 dx = -SPEED
                 self.running = True

                if key[pygame.K_RIGHT]:
                 dx = SPEED
                 self.running = True
            #jump
                if key[pygame.K_UP] and self.jump == False:
                 self.vel_y = -30
                 self.jump = True
            #attack
                if key[pygame.K_KP1] or key[pygame.K_KP2]:
                 self.attack(target)

                #determine which attack type to use
                if key[pygame.K_KP1]:
                    self.attack_type = 1
                if key[pygame.K_KP2]:
                    self.attack_type = 2

        #apply gravity
        self.vel_y += GRAVITY
        dy += self.vel_y

        #ensure fighter stays within screen bounds
        if self.rect.left + dx < 0:
            dx = -self.rect.left

        if self.rect.right + dx > screen_width:
            dx = screen_width - self.rect.right

        if self.rect.bottom + dy > screen_height - 110:
            self.vel_y = 0
            self.jump = False
            dy = screen_height - 110 - self.rect.bottom

        #ensure playrs face each other
        if target.rect.centerx > self.rect.centerx:
            self.flip = False
        else:
            self.flip = True

        #apply attack cooldown
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1

        #update fighter position
        self.rect.x += dx
        self.rect.y += dy

    # handle animation update
    def update(self):
        #check what action the player is performing
        if self.health <= 0:
            self.health = 0
            self.alive = False
            self.update_action(6) # Death action
        elif self.hit == True:
            self.update_action(5) # Hit action
        elif self.attacking == True:
            if self.attack_type == 1:
                self.update_action(3)  # Attack type 1
            elif self.attack_type == 2:
                self.update_action(4) # Attack type 2
        elif self.jump == True:
            self.update_action(2)  # Jumping
        elif self.running == True:
            self.update_action(1)  # Running
        else:
            self.update_action(0)  # Idle

        animation_cooldown = 50
        #update image
        self.image = self.animation_list[self.action][self.frame_index]
        #check if enough time has passed to update the frame
        if pygame.time.get_ticks() - self.update_time > animation_cooldown:
            self.frame_index += 1
            self.update_time = pygame.time.get_ticks()
        #check if the animation has ended
        if self.frame_index >= len(self.animation_list[self.action]):
            #if player is dead then end the animation
            if self.alive == False:
                self.frame_index = len(self.animation_list[self.action]) - 1
            else:
              self.frame_index = 0
             #reset attacking state
              if self.action == 3 or self.action == 4:
                self.attacking = False
                self.attack_cooldown = 20
             #check if attack was taken
              if self.action == 5:
                self.hit = False
                #if the player was in the middle of an attack, attack is stopped
                self.attacking = False
                self.attack_cooldown = 20

    def attack(self, target):
        if self.attack_cooldown == 0:
           #execute attack
           self.attacking = True
           self.attack_sound.play()
           attacking_rect = pygame.Rect(self.rect.centerx - (2 * self.rect.width * self.flip), self.rect.y, 2 * self.rect.width, self.rect.height)
           if attacking_rect.colliderect(target.rect):
              # Handle attack logic here, e.g., check for collisions with other fighters
              target.health -= 10
              target.hit = True

    def update_action(self, new_action):
        #check if the action is different from the current one
        if new_action != self.action:
            self.action = new_action
            #reset frame index and update time
            self.frame_index = 0
            self.update_time = pygame.time.get_ticks()

    def draw(self, surface):
        img = pygame.transform.flip(self.image, self.flip, False)
        surface.blit(img, (self.rect.x - (self.offset[0] * self.image_scale), self.rect.y - (self.offset[1] * self.image_scale)))