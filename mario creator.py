import pygame
import pickle
from os import path


pygame.init()

clock = pygame.time.Clock()
fps = 60

#dane
tile_size = 50
cols = 20
margin = 100
screen_width = 1000
screen_height = 700

screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption('Level Creator')


#obrazki
bg_img = pygame.image.load('bg.png')
bg_img = pygame.transform.scale(bg_img,(1000, 700))
dirt_img = pygame.image.load('dirt.png')
grass_img = pygame.image.load('grass.png')
wolf_img = pygame.image.load('wolf.png').convert()
wolf_img.set_colorkey((255, 255, 255), pygame.RLEACCEL)
platform_x_img = pygame.image.load('platform_x.png')
lava_img = pygame.image.load('lava.png')
coin_img = pygame.image.load('coin.png')
exit_img = pygame.image.load('exit.png')
save_img = pygame.image.load('save.png')
load_img = pygame.image.load('load.png')
restart_img = pygame.image.load('restart.png')
start_img = pygame.image.load('start.png')
exitt_img = pygame.image.load('exitt.png')


#dane v2
clicked = False
level = 1
white = (255, 255, 255)
green = (144, 201, 120)
font_name = pygame.font.match_font('arial')
font = pygame.font.Font(font_name, 24)

#świat
world_data = []
for row in range(12):
	r = [0] * 20
	world_data.append(r)

#tekst
def draw_text(text, font, text_col, x, y):
	img = font.render(text, True, text_col)
	screen.blit(img, (x, y))


#kratki
def draw_grid():
	for c in range(21):
		pygame.draw.line(screen, white, (c * tile_size, 0), (c * tile_size, screen_height - margin))
	for c in range(13):
		pygame.draw.line(screen, white, (0, c * tile_size), (screen_width, c * tile_size))


#świat
def draw_world():
	for row in range(12):
		for col in range(20):
			if world_data[row][col] > 0:
				if world_data[row][col] == 1:
					#klocek baza
					img = pygame.transform.scale(dirt_img, (tile_size, tile_size))
					screen.blit(img, (col * tile_size, row * tile_size))
				if world_data[row][col] == 2:
					#klocek góra
					img = pygame.transform.scale(grass_img, (tile_size, tile_size))
					screen.blit(img, (col * tile_size, row * tile_size))
				if world_data[row][col] == 3:
					#nietoperz
					img = pygame.transform.scale(wolf_img, (tile_size, int(tile_size * 0.75)))
					screen.blit(img, (col * tile_size, row * tile_size + (tile_size * 0.25)))
				if world_data[row][col] == 4:
					#platforma na boki
					img = pygame.transform.scale(platform_x_img, (tile_size, tile_size // 2))
					screen.blit(img, (col * tile_size, row * tile_size))
				if world_data[row][col] == 5:
					#platforma góra-dół
					img = pygame.transform.scale(platform_x_img, (tile_size, tile_size // 2))
					screen.blit(img, (col * tile_size, row * tile_size))
				if world_data[row][col] == 6:
					#lawa
					img = pygame.transform.scale(lava_img, (tile_size, tile_size // 2))
					screen.blit(img, (col * tile_size, row * tile_size + (tile_size // 2)))
				if world_data[row][col] == 7:
					#monetka
					img = pygame.transform.scale(coin_img, (tile_size // 2, tile_size // 2))
					screen.blit(img, (col * tile_size + (tile_size // 4), row * tile_size + (tile_size // 4)))
				if world_data[row][col] == 8:
					#brama
					img = pygame.transform.scale(exit_img, (tile_size, int(tile_size * 1.5)))
					screen.blit(img, (col * tile_size, row * tile_size - (tile_size // 2)))


#tworzymy guziczki
class Button():
	def __init__(self, x, y, image):
		self.image = image
		self.rect = self.image.get_rect()
		self.rect.topleft = (x, y)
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

		screen.blit(self.image, (self.rect.x, self.rect.y))

		return action

#guziczki
save_button = Button(screen_width // 2 - 150, screen_height - 85, save_img)
load_button = Button(screen_width // 2 + 50, screen_height - 80, load_img)


#główna pętla
run = True
while run:

	clock.tick(fps)
	screen.fill(green)
	screen.blit(bg_img, (0, 0))

	if save_button.draw():
		#zapisywanie poziomu
		pickle_out = open(f'level{level}_data', 'wb')
		pickle.dump(world_data, pickle_out)
		pickle_out.close()
	if load_button.draw():
		#ładowanie poziomu
		if path.exists(f'level{level}_data'):
			pickle_in = open(f'level{level}_data', 'rb')
			world_data = pickle.load(pickle_in)


	#kratki i świat
	draw_grid()
	draw_world()


	#nasz poziom
	draw_text(f'Level: {level}', font, white, tile_size, screen_height - 60)
	draw_text('Press UP or DOWN to change level', font, white, tile_size, screen_height - 40)


	for event in pygame.event.get():
		if event.type == pygame.QUIT:
			run = False
		#kreator
		if event.type == pygame.MOUSEBUTTONDOWN and clicked == False:
			clicked = True
			pos = pygame.mouse.get_pos()
			x = pos[0] // tile_size
			y = pos[1] // tile_size

			if x < 20 and y < 12:
				if pygame.mouse.get_pressed()[0] == 1:
					world_data[y][x] += 1
					if world_data[y][x] > 8:
						world_data[y][x] = 0
				elif pygame.mouse.get_pressed()[2] == 1:
					world_data[y][x] -= 1
					if world_data[y][x] < 0:
						world_data[y][x] = 8
		if event.type == pygame.MOUSEBUTTONUP:
			clicked = False
		#zmiana poziomu
		if event.type == pygame.KEYDOWN:
			if event.key == pygame.K_UP:
				level += 1
			elif event.key == pygame.K_DOWN and level > 1:
				level -= 1


	pygame.display.update()

pygame.quit()