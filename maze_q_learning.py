'''
This program attempts to make a bot learn how to pathfind to a goal in a 8x8 maze. It uses q-learning using a python dict q={} for its memory, where it gives
each move it makes a score based on what reward or punishment it nets it. pygame or pygame-ce and random are required to run this, as well as ctypes if you
want squared corners (only on windows) in which case, uncomment the code snippet at line 179.

across 3 2000 episode long runs when the robot isn't allowed to learn (alpha set to 0), we get an average success rate of 25.47%
when learning is enabled (alpha = 0.2), and the robot is allowed to learn for 18000 episodes, the average success rate from episode 18000 to 20000 (across 3 runs) was 83.9%.
this clearly shows that the bot is learning effectively.
'''
#------------------------------
import pygame
import random


pygame.init()


CELL = 60 #size of the cells that make up the grid
SIZE = 8 #no. of cells in the grid along one side


c1 = (30, 31, 36)      # bg: dark basalt
c2 = (100, 104, 117)   # wall: gunmetal
c3 = (255, 211, 127)   # bot: amber
c4 = (220, 100, 70)     # goal: rust red
c5 = (136, 164, 120)   # ray: muted sensor green

world = [ #starting map
    ".....#..",
    "###.....",
    "...###..",
    "#.......",
    "..#.#...",
    "..#...#.",
    "#....#..",
    "..#....."
    ]

botx = 0 #establishing the coord variables that will be used for our bot's position
boty = 0


goalx = 5 #initial coordinates of the goal
goaly = 7

#------------------------------

#movement function
# 0 = right, 1 = left, 2 = down, 3 = up
def move(x, y, action): #takes current coords and desired direction of movement as input
    new_x = x
    new_y = y

    if action == 0:
        new_x = x + 1
    elif action == 1:
        new_x = x - 1
    elif action == 2:
        new_y = y + 1
    elif action == 3:
        new_y = y - 1

    # off the map: stay put
    if new_x < 0 or new_x >= SIZE or new_y < 0 or new_y >= SIZE:
        return x, y

    # into a wall: stay put
    if world[new_y][new_x] == "#":
        return x, y

    return new_x, new_y #returns new coordinates of bot

#------------------------------

#sensing(counting free squares in one dir)
#takes the bot pos (x,y) and the desired direction it wants to look in
def look(x, y, step_x, step_y):
    distance = 0
    while True:
        x+= step_x
        y+= step_y
        if x < 0 or x >= SIZE or y < 0 or y >= SIZE: #checks if bot is out of bounds
            return distance
        if world[y][x] == "#": #checks if the bot is beside a wall 
            return distance
        distance+=1 #if not either, increase the distance by one and try again

#------------------------------

#tells the bot the general direction the goal is in
def compass(x, y):
    goal_side = 0 #1 -> right; -1 -> left; 0 = same column
    goal_height = 0 #1 -> down, -1 -> up, 0 = same row

    if goalx > x:
        goal_side = 1
    if goalx < x:
        goal_side = -1
    if goaly > y:
        goal_height = 1
    if goaly < y:
        goal_height = -1

    return goal_side, goal_height

#------------------------------    

#learning time baby
alpha = 0.2 #learning rate
gamma = 0.95 #how much the future matters
epsilon = 1.0 #how often the bot takes random exploratory decisions, starts fully random

q = {} #the q table(dict)
steps = 0
episode = 1
reached = 0
last_action = 4 #4 here denotes the action of nothing

#------------------------------

dist_generalisation = 4
def get_state(x,y, last):
    #limits larger open distance readings to the dist_generalisation value and lets smaller outputs be as is
    #this is so that the bot doesn't have to learn how to move separately in wide open spaces that are only slightly different
    #hence, the bot can apply its experience more generally across new maps
    right = min(look(x, y, 1, 0), dist_generalisation)
    left = min(look(x, y, -1, 0), dist_generalisation)
    down = min(look(x, y, 0, 1), dist_generalisation)
    up = min(look(x, y, 0, -1), dist_generalisation)
    goal_side, goal_height = compass(x, y)

    state = (right, left, down, up, goal_side, goal_height, last)

    if state not in q: #new situation, never seen before
        q[state] = [0, 0, 0, 0] #state has 7 terms but list has 4 terms because the list rates the 4 possible move scores according to the state

    return state



#random map verification
def path_exists(grid):
    to_check = [(0,0)] #sqaures to be explored
    visited = [(0,0)] #squares explored
    while len(to_check) > 0:
        x, y = to_check.pop()
        neighbours = [(x+1, y), (x-1, y), (x, y+1), (x, y-1)]
        for nx, ny in neighbours:
            if nx >= 0 and nx < SIZE and ny >= 0 and ny < SIZE:
                if grid[ny][nx] == "." and (nx, ny) not in visited:
                    visited.append((nx, ny)) #note that we visited that square
                    to_check.append((nx, ny)) #note that we now need to explore the squares around that square
    return (goalx, goaly) in visited



#random map generation
def random_map():
    while True:
        grid = []
        for y in range(SIZE):
            row = ""
            for x in range (SIZE):
                if random.random() < 0.2: #increase this value for more wall-y maps
                    row = row + "#"
                else:
                    row = row + "."
            grid.append(row)

        if grid[0][0] == "." and grid[goaly][goalx] == ".":
            if path_exists(grid):
                return grid


screen = pygame.display.set_mode((CELL*SIZE,CELL*SIZE)) #no. of cells*cell size = map size
clock = pygame.time.Clock()
pygame.display.set_caption("nuclear launch code extractor trust me bro")

#------------------------------[FORCE SQUARE CORNERS, ONLY FOR WINDOWS]------------------------------
##import ctypes
##hwnd = pygame.display.get_wm_info()["window"]  # Get the Windows handle
##DWMWA_WINDOW_CORNER_PREFERENCE = 33
##DWMWCP_DONOTROUND = 1
##ctypes.windll.dwmapi.DwmSetWindowAttribute(
##    hwnd,
##    DWMWA_WINDOW_CORNER_PREFERENCE,
##    ctypes.byref(ctypes.c_int(DWMWCP_DONOTROUND)),
##    ctypes.sizeof(ctypes.c_int),
##)

#alt+4 on IDLE to uncomment
#----------------------------------------------------------------------------------------------------

running = True
while running: #gameloop begins
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False  # Close game on Esc
    old = get_state(botx, boty, last_action)

    #chooses a move
    best = max(q[old])
    ties = [] #in case multiple moves have same score
    for i in range(4):
        if q[old][i] == best:
            ties.append(i)

    if random.random() < epsilon: #chance to randomly explore
        action = random.choice([0, 1, 2, 3])
    else:
        action = random.choice(ties) #chooses random option from the ties

    old_x, old_y = botx, boty #saves the old coordinates of the bot before it moved, used later
    
    #this part handles movement
    botx, boty = move(botx, boty, action) #move() return newbotx, newboty
    steps = steps + 1
    new = get_state(botx, boty, action) #return new state (sensor outputs in all 4 dir, goal lateral and longitudnal info, last move)
    last_action = action

    #reward time yipee
    if botx == goalx and boty == goaly:
        reward = 20
        target = reward
    else:
        if (botx, boty) == (old_x, old_y):    # didn't move: hit a wall, bad boy
            reward = -2
        else:
            reward = -1 #youve been a bad boy
        target = reward + gamma * max(q[new]) #just the formula of q learning

    q[old][action] = q[old][action] + alpha * (target - q[old][action])
    #new score = old score + alpha * (target-old score) -> updates its info for that state with info on how wrong it was

    #end of episode (found goal or gave up on this run)
    if (botx == goalx and boty == goaly) or steps >= 150:
        last_action = 4
        if botx == goalx and boty == goaly: #if we reached the goal,
            reached = reached + 1 #log it

        if episode % 100 == 0:    # every 100 episodes
            print("episode", episode, "reached", reached, "of last 100") #show success rate
            reached = 0

        if episode % 5 == 0:      # new map every 5 episodes
            world = random_map()

        botx = 0
        boty = 0
        steps = 0
        episode = episode + 1
        epsilon = max(epsilon * 0.98, 0.1) #makes fewer and fewer random moves each episode until it settles down to a tiny chance

            
    screen.fill(c1) #fill the background with the bg color

    #draw walls
    for y in range(SIZE):
        for x in range(SIZE):
            if world[y][x] == "#":
                pygame.draw.rect(screen, c2, (x*CELL, y*CELL, CELL, CELL)) 

    #drawin da goal square
    pygame.draw.rect(screen, c4, (goalx*CELL, goaly*CELL, CELL, CELL))

    right = look(botx, boty, 1, 0) #stores sensor information
    left = look(botx, boty, -1, 0)
    up = look(botx, boty, 0, -1)
    down = look(botx, boty, 0, 1)

    x = botx * CELL + CELL//2 
    y = boty * CELL + CELL//2

    pygame.draw.line(screen, c5, (x, y), (x + right*CELL, y), 2) #draws sensor lines
    pygame.draw.line(screen, c5, (x, y), (x - left*CELL, y), 2)
    pygame.draw.line(screen, c5, (x, y), (x, y + down*CELL), 2)
    pygame.draw.line(screen, c5, (x, y), (x, y - up*CELL), 2)
    
    #drawing the bot
    center = (botx * CELL + CELL//2, boty * CELL + CELL//2)
    pygame.draw.circle(screen, c3, center, 16)

    pygame.display.flip() #updates the new frame to the screen
    clock.tick(0) #this handles the fps limit, 0 = no limit = fastest possible training speed
pygame.quit()


