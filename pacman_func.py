import pygame
from pygame.locals import*
from pygame import Vector2 as vec
from itertools import count
from collections import defaultdict
import numpy as np
from math import sqrt
import heapq

def convert_array(map_design):
    arr = []
    x,y = 50,750
    for row in map_design:
        Row = []
        for col in row:
            if col == '#':
                Row.append(1)
            else:
                Row.append(0)
                
            x += 60
        arr.append(Row)
        x = 50
        y -= 60
        
    return np.array(arr)

class Astar():
    class path_node():
        def __init__(self,pos,direction,target_rect,curr_g,x,y):
            self.rect = pygame.Rect(x,y,50,50)
            self.pos = pos # location on the tilemap
            self.direction = vec(direction) 
            self.parent = self.neg_tuple(direction)
            self.gcost = curr_g + 50 # ground cost from moving to each node
            self.hcost = sqrt((target_rect.x - x)**2 + (target_rect.y - y)**2) # calculates the heuristic (distance between two points)
            self.fcost = self.gcost + self.hcost # sums them together

        def neg_tuple(self,tpl):
            return tuple(-x for x in tpl)
      
    
    def __init__(self,tilemap,pos:tuple,rect):
        self.rect = rect
        self.tilemap = tilemap
        self.pos = pos #stores (row,col) of the chaser
        self.loop = False       
        self.directions = {(0,-1), #UP
                          (0,1), #DOWN
                          (1,0), #RIGHT
                          (-1,0)} #LEFT
        
        # keys represent vector directions 
        # I store them as tuples because vectors are unhashable 
        
   
    def add_tuples(self,a, b):
        return tuple(int(x + y) for x, y in zip(a, b))
    
   
    def pathfind(self,target:tuple,target_rect): #recursion boolean allows the method to repeat itself within itself
        if self.loop == False:
            
            self.curr_g = 0
            self.open = [] #these will store tuples (row,col) where the algorithm considers the next path to take
            self.closed = set() 
            self.sol = []
            self.count = count() # this acts as a tie break for the heapq so that if two nodes have the same fcost then it will choose the one that was added first
            self.start = self.pos
 
            while not self.pos == target: 
                self.found = False
                self.neighbors = []
                
                
                #calculates each path around the chaser 
                for direction in self.directions: 
                    self.is_barrier = self.add_tuples(self.pos,direction[::-1]) 
                    # since direction represent vector directions which will be stored in self.sol
                    # it must be reversed so that when i add it to self.pos it works according to the tilemap
                    
                    if self.tilemap[self.is_barrier[0],self.is_barrier[1]] !=  1 and not self.is_barrier in self.closed:
                        offset = (self.rect.x + direction[0]*60,self.rect.y + direction[1]*60)
                        self.neighbors.append(self.path_node(self.is_barrier,direction, target_rect, self.curr_g,offset[0],offset[1]))

                       
                                
                for neighbor in self.neighbors:                    
                    self.found = False
                    for element in self.open:
                        if neighbor.pos == element[-1].pos: #there is a neighbor in the open list
                            self.found = True
                            if element[-1].gcost > neighbor.gcost:  #compares gcost and if there is a better path then updates it           
                                element[-1].fcost = neighbor.gcost + element[-1].hcost
                                element[-1].parent = neighbor.direction    
                    if self.found == False:  #neighbor was not in the open list   
                        
                        heapq.heappush(self.open, (neighbor.fcost,next(self.count), neighbor))


                             
                self.lowest = heapq.heappop(self.open) #returns the tuple with the lowest fcost and removes it from the heapq

                
                self.curr_g = self.lowest[2].gcost #obtains the object gcost from the tuple in the heapq
                self.sol.append(self.lowest[2]) #adds the object to the solution list
                self.closed.add(self.pos)
                self.pos = self.lowest[2].pos # moves pos to the node with the lowest heuristic

                self.rect = self.lowest[2].rect.copy()
                
                               
                
            self.loop = True
            
            return self.recontruct_path(self.sol[:]) #passes in a shallow copy of self.sol as an argument
        else:
            return self.sol
            
    def recontruct_path(self,sol):
        self.sol = [sol[-1].direction] #adds the last object.direction
        self.pos = self.add_tuples(self.pos,sol[-1].parent[::-1]) 

        while not self.pos == self.start:
            self.index = next((obj for obj in sol if obj.pos == self.pos), None)# gives object in sol where it intersects with self.pos
            if self.index == None:
                break
            self.sol.insert(0,self.index.direction)
            self.pos = self.add_tuples(self.pos,self.index.parent[::-1])
            
            
        return self.sol

class pacman(pygame.sprite.Sprite):
    def __init__(self,surface,pos,imgs:list,speed,tile_rects):
        super().__init__()
        self.curr_direction = None
        self.next_direction = None
        self.tile_rects = tile_rects
        self.pos_vec = pos
        self.row = 12
        self.col = 10
        self.pos = np.array([self.row,self.col])
        self.speed = speed
        self.move = False
        
        self.pacman_walk = animation(imgs,0.5)
        pygame.draw.circle(surface,((0,0,0)),(23,23),23)
        self.mask = pygame.mask.from_surface(surface)
        
        self.move_keys = {pygame.K_w:[vec(0,-1),pygame.K_UP], 
                        pygame.K_s:[vec(0,1),pygame.K_DOWN],
                        pygame.K_d:[vec(1,0),pygame.K_RIGHT],
                        pygame.K_a:[vec(-1,0),pygame.K_LEFT]}
        
        self.keys = [pygame.K_d,pygame.K_w,pygame.K_a,pygame.K_s]
        self.pac_man_direction = defaultdict(list)
        self.rotations = [0,90,180,270]
        for i in range(len(self.rotations)):
            for img in imgs:
                self.pac_man_direction[self.keys[i]].append(pygame.transform.rotate(img,self.rotations[i]))
        

    

    
    def update(self,pellets_num,Key,maze_mask):
        self.rect = pygame.Rect(self.pos_vec.x,self.pos_vec.y,46,46)
        self.move = False
        self.pos = np.array([self.row,self.col])
        for curr_key,(_,alt_key) in self.move_keys.items():
            if Key[curr_key] == True or Key[alt_key] == True:
                self.next_direction = curr_key
                break

        if self.can_move(self.curr_direction,mul = 3,maze_mask=maze_mask): #continue going direction
            self.move = True
            self.go(self.curr_direction,self.pos_vec,self.speed)
        
        if self.can_move(self.next_direction,mul = 37,maze_mask=maze_mask): #change direction when a new key is pressed
            self.curr_direction = self.next_direction
    
        # pacman exits the main map
        if self.pos_vec.x <= 20:
            self.pos_vec.x = 740
        if self.pos_vec.x >= 745:
            self.pos_vec.x = 20

        # pellet collision detection
        if self.curr_direction is not None:
            self.offset_vec = self.move_keys[self.curr_direction][0] * -5 # getting the move vector
            self.offset_player = pygame.sprite.Sprite()
            self.offset_player.rect = self.rect.move(self.offset_vec.x,self.offset_vec.y)
            pygame.sprite.spritecollide(self.offset_player,pellets_num,True) 
            #if it collides with a pellet, remove the pellet from the group

        

    
    def draw(self,screen):
            
            if self.curr_direction is not None:
                self.pacman_walk.images = self.pac_man_direction[self.curr_direction] #points pacman image in the right direction
            self.pacman_walk.draw(screen,(self.pos_vec.x,self.pos_vec.y),self.move)
    
    def can_move(self,key,mul,maze_mask):
        if key is None:
            return False
    
        if not maze_mask.overlap(self.mask,offset = vec(self.pos_vec.x,self.pos_vec.y)+self.move_keys[key][0] * mul) :
            return True
        
    def go(self,key,pos,speed):
        pos += self.move_keys[key][0] * speed
        return pos
        

class animation:
    def __init__(self,images:list,speed:float):
        self.images = images
        self.curr_img = 0
        self.reverse = 1
        self.speed = speed
        self.cycle = False
    def draw(self,screen,pos:tuple,moving):
            
        if self.curr_img >= len(self.images):
            self.cycle = True
        if self.cycle == True:
            self.curr_img -= self.speed 
            if self.curr_img <= 0:
                self.cycle = False
        
    
        screen.blit(self.images[int(self.curr_img)],pos)
        if not self.cycle and moving == True:
            self.curr_img += self.speed
class Filter:
    def __init__(self,x,y,row):
        self.pos = vec(x,y)
        self.mask = pygame.mask.from_surface(pygame.Surface((1,20)))
        self.output = []
        self.row = row
        self.col = 1
        self.finish = False
    def scan(self,target_mask,target_img):
        self.pos.x += 1
        if self.pos.x >= 730: # filter has finished scanning
            self.pos.x = 730
            self.finish = True
        if target_mask.overlap(self.mask,(self.pos.x,self.pos.y)):
            self.output.append(Pellet(self.pos.x,self.pos.y,target_img,self.row,self.col)) 
            self.col += 1
            self.pos.x +=20
            # detects there is a pellet on the map and stores the coords

class Pellet(pygame.sprite.Sprite):
    def __init__(self,x,y,target_img,row,col):
        super().__init__()
        self.image = target_img
        self.pos_array = np.array([row,col])
        self.rect = pygame.Rect(x,y,12,12)
        

class Ghost(pygame.sprite.Sprite):
    def __init__(self,surface,pos,speed,map_array):
        super().__init__()
        pygame.draw.circle(surface,((0,0,0)),(23,23),23)
        self.mask = pygame.mask.from_surface(surface)
        self.mask_display = self.mask.to_surface(setcolor=(255,255,255),unsetcolor=(0,0,0,0))
        self.pos_vec = pos
        self.pos = np.array([2,1])
        self.speed = speed
    def draw(self,screen):
        screen.blit(self.mask_display,(self.pos.x,self.pos.y))
        


        