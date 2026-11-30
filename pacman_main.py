import pygame
from pygame.locals import*
from pygame import Vector2 as vec
from pacman_func import*

screen = pygame.display.set_mode((850,900))

clock = pygame.time.Clock()
map = pygame.image.load("pacman map transparent.png").convert_alpha()
run = True
maze_mask = pygame.mask.from_surface(map,threshold = 50)


pacman_walk_imgs = [pygame.image.load("pacman-1.png").convert_alpha(),
                    pygame.image.load("pacman-2.png").convert_alpha(),
                    pygame.image.load("pacman-3.png").convert_alpha(),
                    pygame.image.load("pacman-4.png").convert_alpha(),
                    pygame.image.load("pacman-5.png").convert_alpha(),
                    pygame.image.load("pacman-6.png").convert_alpha(),]

map_design = ['###################',
              '#--------#--------#',
              '#-##-###-#-###-##-#',
              '#-##-###-#-###-##-#',
              '#-----------------#',
              '#-##-#-#####-#-##-#',
              '#----#---#---#----#',
              '####-###-#-###-####',
              '####-#-------#-####',
              '####-#-#####-#-####',
              '-------#####-------',
              '####-#-------#-####',
              '####-#-#####-#-####',
              '#--------#---------',
              '#-##-###-#-###-##-#',
              '#--#-----------#--#',
              '##-#-#-#####-#-#-##',
              '#----#---#---#----#',
              '#-######-#-######-#',
              '#-----------------#',
              '###################'
              ]


ghost1 = Ghost(pygame.Surface((46,46),pygame.SRCALPHA),vec(380,506),2.5,convert_array(map_design))

pellets_design = pygame.image.load("pacman-pellets.png").convert_alpha()
pellets_mask = pygame.mask.from_surface(pellets_design)



pellet_img = pygame.image.load("pellet.png").convert_alpha()

filters = []
tile_rects = {}
pellets_num = pygame.sprite.Group()
y_val = [128,178,225,265,302,340,372,410,448,485,523,560,595,630,670,705,745,780,820]

for i in range(len(y_val)): # creates a filter for each row
    filters.append(Filter(75,y_val[i],i+1))

while not all(filter.finish == True for filter in filters): # the loop only stops when all filters have finished scanning
    for filter in filters:
        filter.scan(pellets_mask,pellet_img)
row = 1

for filter in filters:
    pellets_num.add(*filter.output) #combines all the outputs of the filters into one list
    tile_rects[row] = filter.output #list containing pellet objects
    row += 1
    # the * operator is used to unpack the list of rects into individual arguments 


player = pacman(pygame.Surface((46,46),pygame.SRCALPHA),vec(380,506),pacman_walk_imgs,2.5,tile_rects)

while run:
    clock.tick(60)
    Key = pygame.key.get_pressed()
    screen.fill((0,0,0))
    screen.blit(map,(0,0))
    player.draw(screen) #draws pacman
    
    player.update(pellets_num,Key,maze_mask) #movement logic and pellet collision
    
    pellets_num.draw(screen) #draws the pellets to the screen

    
    
        



    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            print(event.pos)


    pygame.display.flip()

pygame.quit()
