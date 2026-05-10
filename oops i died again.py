import pygame
from pygame.locals import *
from pygame import mixer
import pickle
from os import path


pygame.mixer.init()
pygame.init()

clock = pygame.time.Clock()
fps = 60

screen_width = 1000
screen_height = 700

screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption('oops I died again')

pygame.mixer.music.load("Run-Amok(chosic.com).mp3")
pygame.mixer.music.play(loops=-1)

death_sound = pygame.mixer.Sound("cartoon-scream-1-6835.mp3")

#dane
tile_size = 50
game_over = 0
main_menu = True
level = 1
max_levels = 7
score = 0
part_score = 0
selected_level = None
death_sound_played = False
white = (255, 255, 255)

#obrazki
bg_img = pygame.image.load('bg.png')
bg_img = pygame.transform.scale(bg_img,(1000, 700))
dirt_img = pygame.image.load('dirt.png')
grass_img = pygame.image.load('grass.png')
coin_img = pygame.image.load('coin.png')
restart_img = pygame.image.load('restart.png')
start_img = pygame.image.load('start.png')
exitt_img = pygame.image.load('exitt.png')
l1_img = pygame.image.load('1.png')
l2_img = pygame.image.load('2.png')
l3_img = pygame.image.load('3.png')
l4_img = pygame.image.load('4.png')
l5_img = pygame.image.load('5.png')
l6_img = pygame.image.load('6.png')
l7_img = pygame.image.load('7.png')
levels_img = pygame.image.load('levels.png')
levels_img = pygame.transform.scale(levels_img,(150,77))
platform_img = pygame.image.load('platform_x.png')
platform_img = pygame.transform.scale(platform_img, (tile_size, tile_size // 2))

#dane v2
clicked = False
font_name = pygame.font.match_font('arial')
font = pygame.font.Font(font_name, 40)
font_score = pygame.font.Font(font_name, 30)
font_title = pygame.font.Font(font_name, 80)


#reset poziomu
def reset_level(level):
	player.reset(100, screen_height - 130)
	wolf_group.empty()
	lava_group.empty()
	exit_group.empty()
	platform_group.empty()
	coin_group.empty()

	#ładujemy poziom
	if path.exists(f'level{level}_data'):
		pickle_in = open(f'level{level}_data', 'rb')
		world_data = pickle.load(pickle_in)
	world = World(world_data)
	
	return world


#tworzymy guziczki
class Button():
	def __init__(self, x, y, image):
		self.image = image
		self.rect = self.image.get_rect()
		self.rect.x = x
		self.rect.y = y
		self.clicked = False

	def draw(self):
		action = False
		pos = pygame.mouse.get_pos()

		if self.rect.collidepoint(pos):
			if pygame.mouse.get_pressed()[0] == 1 and self.clicked == False:
				action = True
				self.clicked = True
		if pygame.mouse.get_pressed()[0] == 0:
			self.clicked = False

		screen.blit(self.image, self.rect)

		return action


#gracz
class Player():
	def __init__(self, x, y):
		self.img_right = pygame.image.load('hero.png').convert()
		self.img_right = pygame.transform.scale(self.img_right, (40, 40))
		self.img_right.set_colorkey(white, RLEACCEL)
		self.img_left = pygame.transform.flip(self.img_right, True, False)
		self.reset(x,y)

	def update(self, game_over):
		img_right = self.img_right
		img_left = self.img_left
		dx = 0
		dy = 0
		col_thresh = 20

		if game_over == 0:
			#rusza się
			key = pygame.key.get_pressed()
			if key[pygame.K_SPACE] and self.in_air == False:
				self.vel_y = -15
				self.jumped = True
			if key[pygame.K_SPACE] == False:
				self.jumped = False
			if key[pygame.K_LEFT] and self.rect.x >= 0:
				dx -= 5
				self.direction = -1
				self.image = img_left
			if key[pygame.K_RIGHT] and self.rect.x <= 960:
				dx += 5
				self.direction = 1
				self.image = img_right
			if key[pygame.K_LEFT] == False and key[pygame.K_RIGHT] == False:
				self.index = 0
				if self.direction == 1:
					self.image = img_right
				if self.direction == -1:
					self.image = img_left

			#skacze
			self.vel_y += 1
			if self.vel_y > 10:
				self.vel_y = 10
			dy += self.vel_y

			#jest ciotą
			self.in_air = True
			for tile in world.tile_list:
				#wbiega w coś
				if tile[1].colliderect(self.rect.x + dx, self.rect.y, self.width, self.height):
					dx = 0
				#na te latające
				if tile[1].colliderect(self.rect.x, self.rect.y + dy, self.width, self.height):
					if self.vel_y < 0:
						dy = tile[1].bottom - self.rect.top
						self.vel_y = 0
					elif self.vel_y >= 0:
						dy = tile[1].top - self.rect.bottom
						self.vel_y = 0
						self.in_air = False

			#nietoperz go je
			if pygame.sprite.spritecollide(self, wolf_group, False):
				game_over = -1

			#płonie żywcem
			if pygame.sprite.spritecollide(self, lava_group, False):
				game_over = -1

			#brama go połyka
			if pygame.sprite.spritecollide(self, exit_group, False):
				game_over = 1

			#skacze na platformy
			for platform in platform_group:
				if platform.rect.colliderect(self.rect.x + dx, self.rect.y, self.width, self.height):
					dx = 0
				if platform.rect.colliderect(self.rect.x, self.rect.y + dy, self.width, self.height):
					if abs((self.rect.top + dy) - platform.rect.bottom) < col_thresh:
						self.vel_y = 0
						dy = platform.rect.bottom - self.rect.top
					elif abs((self.rect.bottom + dy) - platform.rect.top) < col_thresh:
						self.rect.bottom = platform.rect.top - 1
						self.in_air = False
						dy = 0
					#rusza się na platformie
					if platform.move_x != 0:
						self.rect.x += platform.move_direction

			#położenie
			self.rect.x += dx
			self.rect.y += dy

		#leci do nieba
		elif game_over == -1:
			if self.rect.y > 200:
				self.rect.y -= 5

		#pokazuje się
		screen.blit(self.image, self.rect)

		return game_over
	

	def reset(self, x, y):
		self.image = self.img_right
		self.rect = self.image.get_rect()
		self.rect.x = x
		self.rect.y = y
		self.width = self.image.get_width()
		self.height = self.image.get_height()
		self.vel_y = 0
		self.jumped = False
		self.direction = 0
		self.in_air = True


#świat
class World():
	def __init__(self, data):
		self.tile_list = []

		row_count = 0
		for row in data:
			col_count = 0
			for tile in row:
				if tile == 1:
					img = pygame.transform.scale(dirt_img, (tile_size, tile_size))
					img_rect = img.get_rect()
					img_rect.x = col_count * tile_size
					img_rect.y = row_count * tile_size
					tile = (img, img_rect)
					self.tile_list.append(tile)
				if tile == 2:
					img = pygame.transform.scale(grass_img, (tile_size, tile_size))
					img_rect = img.get_rect()
					img_rect.x = col_count * tile_size
					img_rect.y = row_count * tile_size
					tile = (img, img_rect)
					self.tile_list.append(tile)
				if tile == 3:
					blob = Enemy(col_count * tile_size, row_count * tile_size + 15)
					wolf_group.add(blob)
				if tile == 4:
					platform = Platform(col_count * tile_size, row_count * tile_size, 1, 0)
					platform_group.add(platform)
				if tile == 5:
					platform = Platform(col_count * tile_size, row_count * tile_size, 0, 1)
					platform_group.add(platform)
				if tile == 6:
					lava = Lava(col_count * tile_size, row_count * tile_size + (tile_size // 2))
					lava_group.add(lava)
				if tile == 7:
					coin = Coin(col_count * tile_size + (tile_size // 2), row_count * tile_size + (tile_size // 2))
					coin_group.add(coin)
				if tile == 8:
					exit = Exit(col_count * tile_size, row_count * tile_size - (tile_size // 2))
					exit_group.add(exit)
				col_count += 1
			row_count += 1


	def draw(self):
		for tile in self.tile_list:
			screen.blit(tile[0], tile[1])


#wróg
class Enemy(pygame.sprite.Sprite):
	def __init__(self, x, y):
		pygame.sprite.Sprite.__init__(self)
		img = pygame.image.load('wolf.png').convert()
		img = pygame.transform.scale(img, (55, 40))
		img.set_colorkey(white, RLEACCEL)
		img = pygame.transform.flip(img, True, False)
		self.image = img
		self.rect = self.image.get_rect()
		self.rect.x = x
		self.rect.y = y - 15
		self.move_direction = 1
		self.move_counter = 0


	def update(self):
		img_right = pygame.image.load('wolf.png').convert()
		img_right = pygame.transform.scale(img_right, (55, 40))
		img_right.set_colorkey(white, RLEACCEL)
		img_left = pygame.transform.flip(img_right, True, False)
		self.rect.x += self.move_direction
		self.move_counter += 1
		if abs(self.move_counter) > 50:
			self.move_direction *= -1
			self.move_counter *= -1
			if self.move_direction == -1:
				self.image = img_right
			else:
				self.image = img_left


#platformy
class Platform(pygame.sprite.Sprite):
	def __init__(self, x, y, move_x, move_y):
		pygame.sprite.Sprite.__init__(self)
		self.image = platform_img
		self.rect = self.image.get_rect()
		self.rect.x = x
		self.rect.y = y
		self.move_counter = 0
		self.move_direction = 1
		self.move_x = move_x
		self.move_y = move_y


	def update(self):
		self.rect.x += self.move_direction * self.move_x
		self.rect.y += self.move_direction * self.move_y
		self.move_counter += 1
		if abs(self.move_counter) > 50:
			self.move_direction *= -1
			self.move_counter *= -1


#lawa
class Lava(pygame.sprite.Sprite):
	def __init__(self, x, y):
		pygame.sprite.Sprite.__init__(self)
		img = pygame.image.load('lava.png')
		self.image = pygame.transform.scale(img, (tile_size, tile_size // 2))
		self.rect = self.image.get_rect()
		self.rect.x = x
		self.rect.y = y
		

#monetki
class Coin(pygame.sprite.Sprite):
	def __init__(self, x, y):
		pygame.sprite.Sprite.__init__(self)
		img = pygame.image.load('coin.png')
		self.image = pygame.transform.scale(img, (tile_size // 2, tile_size // 2))
		self.rect = self.image.get_rect()
		self.rect.center = (x, y)
		

#brama
class Exit(pygame.sprite.Sprite):
	def __init__(self, x, y):
		pygame.sprite.Sprite.__init__(self)
		img = pygame.image.load('exit.png')
		self.image = pygame.transform.scale(img, (tile_size, int(tile_size * 1.5)))
		self.rect = self.image.get_rect()
		self.rect.x = x
		self.rect.y = y


#dane świata
world_data = []
for row in range(14):
    r = [0] * 20
    world_data.append(r)

#gracz i obiekty
player = Player(100, screen_height - 130)
wolf_group = pygame.sprite.Group()
platform_group = pygame.sprite.Group()
lava_group = pygame.sprite.Group()
coin_group = pygame.sprite.Group()
exit_group = pygame.sprite.Group()
temp_group = pygame.sprite.Group()


#tworzymy świat
if path.exists(f'level{level}_data'):
	pickle_in = open(f'level{level}_data', 'rb')
	world_data = pickle.load(pickle_in)
world = World(world_data)


#tekst
def draw_text(text, font, text_col, x, y):
	img = font.render(text, True, text_col)
	screen.blit(img, (x, y))


#guziczki
restart_button = Button(screen_width // 2 - 100, screen_height // 2 + 100, restart_img)
start_button = Button(screen_width // 2 - 400, screen_height // 2, start_img)
exit_button = Button(screen_width // 2 + 250, screen_height // 2, exitt_img)
exit2_button = Button(screen_width // 2 - 100, screen_height // 2 + 100, exitt_img)
restart2_button = Button(screen_width // 2 - 350, screen_height // 2, restart_img)
levels_button = Button(screen_width //2 - 75, screen_height // 2, levels_img)
l1_button = Button(screen_width // 2 - 350, 50, l1_img)
l2_button = Button(screen_width // 2 - 350, 200, l2_img)
l3_button = Button(screen_width // 2 - 350, 350, l3_img)
l4_button = Button(screen_width // 2 - 350, 500, l4_img)
l5_button = Button(screen_width // 2 + 100, 50, l5_img)
l6_button = Button(screen_width // 2 + 100, 200, l6_img)
l7_button = Button(screen_width // 2 + 100, 350, l7_img)
exit3_button = Button(screen_width // 2 + 100, 500, exitt_img)


#osobny poziom
def play_level(nb):
    global level, world
    level = nb
    running = True
    world = reset_level(level)
    game_over = 0
    score = 0
    death_sound_played = False
    temp_group.empty()
    score_coin = Coin(tile_size // 2, tile_size // 2)
    temp_group.add(score_coin)
    while running:
            clock.tick(60)
            screen.blit(bg_img, (0,0))
            world.draw()
			
            if game_over == 0:
                wolf_group.update()
                platform_group.update()
                if pygame.sprite.spritecollide(player, coin_group, True):
                    score += 1
                draw_text('X ' + str(score), font_score, white, tile_size - 10, 10)

            wolf_group.draw(screen)
            platform_group.draw(screen)
            lava_group.draw(screen)
            temp_group.draw(screen)
            coin_group.draw(screen)
            exit_group.draw(screen)

            game_over = player.update(game_over)
                
            if game_over == -1:
                if not death_sound_played:
                    death_sound.play()
                    death_sound_played = True
                
                if restart_button.draw():
                    world = reset_level(level)
                    game_over = 0
                    score = 0
                    death_sound_played = False

            if game_over == 1:
                draw_text('YOU WON!', font, 'pink', (screen_width // 2) - 110, screen_height // 2)

                if exit2_button.draw():
                    return "exit"

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "exit"

            pygame.display.update() 

    return None


#cała gra
def play_game():
    global level, world
    running = True
    game_over = 0
    score = 0
    part_score = 0
    death_sound_played = False
    world = reset_level(level)
    temp_group.empty()
    score_coin = Coin(tile_size // 2, tile_size // 2)
    temp_group.add(score_coin)

    while running:
        clock.tick(60)
        screen.blit(bg_img, (0, 0))
        world.draw()

        if game_over == 0:
            wolf_group.update()
            platform_group.update()

            if pygame.sprite.spritecollide(player, coin_group, True):
                part_score += 1

            draw_text('X ' + str(score + part_score), font_score, white, tile_size - 10, 10)

        wolf_group.draw(screen)
        platform_group.draw(screen)
        lava_group.draw(screen)
        temp_group.draw(screen)
        coin_group.draw(screen)
        exit_group.draw(screen)

        game_over = player.update(game_over)

        if game_over == -1:
            if not death_sound_played:
                death_sound.play()
                death_sound_played = True

            if restart_button.draw():
                world = reset_level(level)
                game_over = 0
                part_score = 0
                death_sound_played = False

        draw_text(f'Level: {level}', font, white, tile_size, screen_height - 60)

        if game_over == 1:
            score += part_score
            part_score = 0
            level += 1

            if level <= max_levels:
                world = reset_level(level)
                game_over = 0
            else:
                level = 7
                draw_text('YOU WON!', font, 'pink', screen_width // 2 - 100, screen_height // 2)
                draw_text(f'YOUR SCORE: {score}', font, 'pink', screen_width // 2 - 130, screen_height // 2 + 100)

                if restart2_button.draw():
                    level = 1
                    world = reset_level(level)
                    score = 0
                    game_over = 0

                if exit_button.draw():
                    return "exit"

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "exit"

        pygame.display.update()

    return None


#główna pętla
run = True
game_state = "main_menu"
while run:
	
    clock.tick(60)
    screen.blit(bg_img, (0,0))

    if game_state == "main_menu":
        draw_text('oops I died again', font_title, 'purple', (screen_width // 2) - 250, 200)
        if exit_button.draw():
            run = False
        elif levels_button.draw():
            game_state = "level_select"
        elif start_button.draw():
            game_state = "playing"
            result = play_game()
            if result == "exit":
                run = False

    elif game_state == "level_select":
            if l1_button.draw():
                selected_level = 1
            elif l2_button.draw():
                selected_level = 2
            elif l3_button.draw():
                selected_level = 3
            elif l4_button.draw():
                selected_level = 4
            elif l5_button.draw():
                selected_level = 5
            elif l6_button.draw():
                selected_level = 6
            elif l7_button.draw():
                selected_level = 7
            elif exit3_button.draw():
                game_state = "main_menu"

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False

    pygame.display.update() 

    if selected_level is not None:
        result = play_level(selected_level)
        if result == "exit":
            selected_level = None
            game_state = "level_select" 

pygame.mixer.music.stop()
pygame.mixer.quit()
pygame.quit()
