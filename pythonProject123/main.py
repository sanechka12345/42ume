import pygame
from pygame.examples.eventlist import img_on_off

pygame.init()
import json
width = 800
height = 600
game_over = 0
score = 0
lives = 3
title_size = 40

clock = pygame.time.Clock()
fps = 120

display = pygame.display.set_mode((width,height))
pygame.display.set_caption("Platformer")

sprite_image = pygame.image.load('images/player1.png')
sprite_rect = sprite_image.get_rect()

bg_image = pygame.image.load("images/bg8.png")
bg_rect = bg_image.get_rect()
with open('levels/level1.json','r') as file:
    world_data = json.load(file)

level = 1
max_level = 3

def reset_level():
    player.rect.x = 100
    player.rect.y = height - 130
    lava_group.empty()
    exit_group.empty()
    with open(f'levels/level{level}.json', 'r') as file:
        world_data = json.load(file)
    world = World(world_data)
    return world




class Player:
    def __init__(self):
        self.images_right = []
        self.images_left = []
        self.index = 0
        self.counter = 0
        self.direction = 0
        for num in range(1,3):
            img_right = pygame.image.load(f'images/player{num}.png')
            img_right = pygame.transform.scale(img_right,(35,70))
            img_left = pygame.transform.flip(img_right,True,False)
            self.images_right.append(img_right)
            self.images_left.append(img_left)
        self.image = self.images_right[self.index]
        self.rect = self.image.get_rect()

        self.image = pygame.image.load("images/player1.png")
        self.image = pygame.transform.scale(self.image, (35, 70))
        self.rect = self.image.get_rect()
        self.gravity = 0
        self.width = self.image.get_width()
        self.height = self.image.get_height()
        self.rect.x = 100
        self.rect.y = height - 130
        self.jumped = False
    def update(self):
        global game_over
        x = 0
        y = 0
        walk_speed = 10

        if game_over == 0 :
            key = pygame.key.get_pressed()

            if key[pygame.K_SPACE] and self.jumped == False:
                self.gravity = -15
                self.jumped = True
            if key[pygame.K_LEFT]:
                x -= 5
                self.direction = -1
                self.counter += 1
            if key[pygame.K_RIGHT]:
                x += 5
                self.direction = 1
                self.counter += 1

            if self.counter  > walk_speed:
                self.counter = 0
                self.index +=1
            if self.index >= len(self.images_right):
                self.index = 0
            if self.direction == 1:
                self.image = self.images_right[self.index]
            else:
                self.image = self.images_left[self.index]

            self.gravity += 1
            if self.gravity  > 10:
                self.gravity = 10
            y += self.gravity
            for tile in world.title_list:
                if tile[1].colliderect(self.rect.x + x,self.rect.y,self.width,self.height):
                    x = 0
                if tile[1].colliderect(self.rect.x,self.rect.y + y,self.width,self.height):

                    if self.gravity < 0:
                        y = tile[1].bottom - self.rect.top
                        self.gravity = 0
                        self.jumped = False
                    elif self.gravity >= 0:
                        y = tile[1].top - self.rect.bottom
                        self.gravity = 0
                        self.jumped = False


            self.rect.x += x
            self.rect.y += y
            if self.rect.bottom > height:
                self.rect.bottom = height
            if pygame.sprite.spritecollide(self,lava_group,False):
                game_over = -1
            if pygame.sprite.spritecollide(self,exit_group,False):
                game_over = 1
        elif game_over == -1:

            self.image = pygame.image.load('images/ghost.png')
            if self.rect.y > 0:
                self.rect.y -= 5






        display.blit(self.image,self.rect)










class World :
    def __init__(self,data):
        dirt_img = pygame.image.load('images/tile4.png')
        grass_img = pygame.image.load('images/tile3.png')
        self.title_list = []
        row_count = 0
        for row in data:
            col_count = 0
            for title in row:
                if title == 1 or title == 2:
                    images = { 1 : dirt_img, 2: grass_img }
                    img = pygame.transform.scale(images[title],
                                                 (title_size,title_size))
                    img_rect = img.get_rect()
                    img_rect.x = col_count * title_size
                    img_rect.y = row_count * title_size
                    tile = (img,img_rect)
                    self.title_list.append(tile)
                elif title == 3:
                    lava = Lava(col_count * title_size,
                                row_count * title_size + (title_size//2))
                    lava_group.add(lava)
                elif title == 5:
                    exit = Exit(col_count * title_size,
                                row_count * title_size +(title_size//2))
                    exit_group.add(exit)
                elif title == 6:
                    coin = Coin(col_count * title_size,
                                row_count * title_size +(title_size//2))
                    coin_group.add(coin)


                col_count += 1
            row_count += 1

    def draw(self):
        for tile in self.title_list:
            display.blit(tile[0],tile[1])

class Lava(pygame.sprite.Sprite):
    def __init__(self,x,y):
        super().__init__()
        img = pygame.image.load('images/lava.png')
        self.image = pygame.transform.scale(img,(title_size,title_size//2))
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

lava_group = pygame.sprite.Group()


class Button:
    def __init__(self,x,y,image):
        self.image = pygame.image.load(image)
        self.rect = self.image.get_rect(center=(x,y))

    def draw(self):
        action = False
        if self.rect.collidepoint(pygame.mouse.get_pos()):
            if pygame.mouse.get_pressed()[0] ==1:
                action = True
        display.blit(self.image,self.rect)
        return action


restart_button = Button(width // 2,height // 2,'images/restart_btn 7.png')
start_button = Button(width // 2- 150, height//2,'images/start_btn 7.png')
exit_button = Button(width // 2 + 150,height//2,'images/exit_btn 7.png')


class Exit(pygame.sprite.Sprite):
    def __init__(self,x,y):
        pygame.sprite.Sprite.__init__(self)
        img = pygame.image.load('images/door3.png')
        self.image = pygame.transform.scale(img, (title_size, int(title_size * 1.5)))
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
exit_group = pygame.sprite.Group()









class Coin(pygame.sprite.Sprite):
    def __init__(self,x,y):
        pygame.sprite.Sprite.__init__(self)
        image = pygame.image.load('images/coin.png')
        self.image = pygame.transform.scale(image, (title_size//2,title_size//2))
        self.rect = self.image.get_rect()
        self.rect.center = (x,y)

coin_group = pygame.sprite.Group()



world = World(world_data)
player = Player()



run = True
main_menu = True
while run:
    clock.tick(fps)
    display.blit(bg_image,bg_rect)
    if main_menu:
        if start_button.draw():
            main_menu = False
        if exit_button.draw():
            run = False
            level = 1
            lives = 3
            score = 0
            world = reset_level()
    else:
        player.update()
        exit_group.draw(display)
        coin_group.draw(display)
        world.draw()
        lava_group.draw(display)
        player.update()
        lava_group.update()
        
        if pygame.sprite.spritecollide(player,coin_group,True):
            score += 1
            print(score)


    if game_over == -1:
        if restart_button.draw():
            lives -= 1
            if lives == 0 :
                main_menu = True

            player = Player()
            world = World(world_data)
            world = reset_level()
            game_over = 0

    if game_over == 1:
        game_over = 0
        if level < max_level:
            level += 1
            world = reset_level()
        else:
            print("win")
            main_menu = True


    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
    pygame.display.update()



    pygame.display.update()
pygame.quit()