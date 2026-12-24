import pygame,sys

COLS = 7
ROWS = 6

TILE_SIZE = 100

blue = [0 for _ in range(ROWS)]
red  = [0 for _ in range(ROWS)]
col_height = [0 for _ in range(COLS)]
turn = 0


width = 700
height = 600


screen = pygame.display.set_mode((width , height))
clock = pygame.time.Clock()


def resetGame():
    global blue , red , col_height , turn
    blue = [0 for _ in range(ROWS)]
    red  = [0 for _ in range(ROWS)]
    col_height = [0 for _ in range(COLS)]
    turn = 0

def drawGrid(screen):
    off = 2
    for x in range(COLS):
        start = (x*TILE_SIZE -off, 0)
        end = (x*TILE_SIZE -off, height)
        pygame.draw.line(screen,"White",start,end,1)

    for y in range(ROWS):
            start = (0 , y*TILE_SIZE -off)
            end = (width , y*TILE_SIZE -off)
            pygame.draw.line(screen,"White",start,end,1)

def drawDiscs(screen , discs , color):
    offx = TILE_SIZE / 2
    offy = TILE_SIZE / 2
    for id , discbit in enumerate(discs):
        x = 0
        y = id
        discbit &= 0xFF
        bits = COLS
        for shift in reversed(range(bits)):
            bit = (discbit >> shift) & 1
            if (bit == 1):
                pygame.draw.circle(screen,color,(x*TILE_SIZE + offx , y * TILE_SIZE + offy) , TILE_SIZE / 2 ,)
            x += 1

def processInput():
    global turn
    if pygame.mouse.get_just_pressed()[0] == True:
        x , y = pygame.mouse.get_pos()
        x = int( x / TILE_SIZE)
        y = (ROWS - col_height[x] - 1 )
        bit = COLS - ( x + 1)
        if y < 0:
            return 
        if turn == 0:
            blue[y] |= (1 << bit)
        else:
            red[y] |= (1 << bit)
        col_height[x] += 1
        turn ^= 1

def isGameOver():
    win_size = 4
    #vertical
    for i in range( ROWS - win_size + 1):
        blues = blue[i : i+win_size]
        reds = red[i : i+win_size]
        
        blue_and = 0xFF
        red_and = 0XFF

        for r in blues:
            blue_and &= r
        for r in reds:
            red_and &= r

        if blue_and > 0 or red_and > 0:
            return True
    #horizontal
    for row in blue:
        if row & (row) >> 1 & (row >> 2) & (row >> 3):
            return True
    for row in red:
        if row & (row) >> 1 & (row >> 2) & (row >> 3):
            return True
    #diagonal
    for i in range( ROWS - win_size + 1):
        a , b, c ,d = blue[i : i+win_size]

        if (a >> 3) & (b >> 2) & (c >> 1) & d:
            return True
        if  a & (b >> 1) & (c >> 2) & (d >> 3):
            return True

        a , b, c ,d = red[i : i+win_size]
        if (a >> 3) & (b >> 2) & (c >> 1) & d:
            return True

        if  a & (b >> 1) & (c >> 2) & (d >> 3):
            return True

    return False

SCORES = [0, 1, 5, 50, 1000000]

def getScore(b_count, r_count):
    if b_count and r_count:
        return 0

    return SCORES[b_count] - SCORES[r_count]

def heuristicScore():

    win_size = 4
    score = 0

    #horizontal
    for i in range(ROWS):
        b = blue[i]
        r = red[i]

        for _ in range(COLS - win_size + 1):
            win_b = b & 0xF
            win_r = r & 0xF

            cb = win_b.bit_count()
            cr = win_r.bit_count()

            score += getScore(cb, cr)

            b >>= 1
            r >>= 1

    # vertical
    for i in range( ROWS - win_size + 1):
        blues = blue[i : i+win_size]
        reds = red[i : i+win_size]

        for j in range(COLS):
            mask = 1 << j
            cb = 0
            cr = 0

            for b in blues:
                cb += (b & mask).bit_count()
            for r in reds:
                cr += (r & mask).bit_count()

            score += getScore(cb , cr)
    #diagonal
    for i in range( ROWS - win_size + 1):
        a , b, c ,d = blue[i : i+win_size]
        blues = [(a >> 3) ,  (b >> 2) , (c >> 1) , d]
        a , b, c ,d = red[i : i+win_size]
        reds = [(a >> 3) ,  (b >> 2) , (c >> 1) , d]

        for j in range(COLS):
            mask = 1 << j
            cb = 0
            cr = 0

            for b in blues:
                cb += (b & mask).bit_count()
            for r in reds:
                cr += (r & mask).bit_count()
            score += getScore(cb, cr)

        a , b, c ,d = blue[i : i+win_size]
        blues = [a ,  (b << 1) , (c << 2) , (d << 3)]
        a , b, c ,d = red[i : i+win_size]
        reds = [a ,  (b << 1) , (c << 2) , (d << 3)]

        for j in range(COLS):
            mask = 1 << j
            cb = 0
            cr = 0

            for b in blues:
                cb += (b & mask).bit_count()
            for r in reds:
                cr += (r & mask).bit_count()
            score += getScore(cb, cr)

    return score

def makeMove(x):
    global turn
    y = (ROWS - col_height[x] - 1 )
    bit = COLS - ( x + 1)
    if y < 0:
        return 
    if turn == 0:
        blue[y] |= (1 << bit)
    else:
        red[y] |= (1 << bit)
    col_height[x] += 1
    turn ^= 1

def resetMove(x):
    global turn

    if col_height[x] == 0:
        return

    col_height[x] -= 1
    turn ^= 1

    y = ROWS - col_height[x] - 1
    bit = COLS - x - 1

    if turn == 0:
        blue[y] ^= (1 << bit)
    else:
        red[y] ^= (1 << bit)

def blueWon():
    # Vertical
    for i in range(ROWS - 3):
        if blue[i] & blue[i+1] & blue[i+2] & blue[i+3]:
            return True

    # Horizontal
    for row in blue:
        if row & (row >> 1) & (row >> 2) & (row >> 3):
            return True

    # Diagonal: /
    for i in range(ROWS - 3):
        a, b, c, d = blue[i:i+4]
        if (a >> 3) & (b >> 2) & (c >> 1) & d:
            return True

    # Diagonal: \
    for i in range(ROWS - 3):
        a, b, c, d = blue[i:i+4]
        if a & (b >> 1) & (c >> 2) & (d >> 3):
            return True

    return False

def redWon():
    # Vertical
    for i in range(ROWS - 3):
        if red[i] & red[i+1] & red[i+2] & red[i+3]:
            return True

    # Horizontal
    for row in red:
        if row & (row >> 1) & (row >> 2) & (row >> 3):
            return True

    # Diagonal: /
    for i in range(ROWS - 3):
        a, b, c, d = red[i:i+4]
        if (a >> 3) & (b >> 2) & (c >> 1) & d:
            return True

    # Diagonal: \
    for i in range(ROWS - 3):
        a, b, c, d = red[i:i+4]
        if a & (b >> 1) & (c >> 2) & (d >> 3):
            return True

    return False

def terminalScore(depth):
    if blueWon():
        return 1000000 + depth
    if redWon():
        return -1000000 - depth
    return 0

def minmax(depth, maximizing):
    if isGameOver():
        return terminalScore(depth)
    if depth == 0:
        return heuristicScore()
    if maximizing:
        max_eval = float("-inf")
        for i in range(COLS):
            if col_height[i] == ROWS:
                continue
            makeMove(i)
            eval = minmax(depth -1 , maximizing=False)
            resetMove(i)
            max_eval = max(max_eval , eval)
        return max_eval
    else:
        min_eval = float("inf")
        for i in range(COLS):
            if col_height[i] == ROWS:
                continue
            makeMove(i)
            eval = minmax(depth -1 , maximizing=True)
            resetMove(i)
            min_eval = min(min_eval , eval)
        return min_eval

def bestMove(depth = 5):
    best_score = float("inf")
    best_move = None
    for i in range(COLS):
        if col_height[i] == ROWS:
            continue

        makeMove(i)

        score = minmax(depth - 1, maximizing=True)

        resetMove(i)

        if score < best_score:
            best_score = score
            best_move = i

    return best_move



while True:
    clock.tick(30)
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    if isGameOver():
        pygame.time.wait(2000)
        resetGame()
    if turn == 0:
        processInput()
    else:
        move = bestMove(4)
        makeMove(move)

    print(heuristicScore())
    screen.fill("black")
    drawDiscs(screen , blue , "blue")
    drawDiscs(screen , red , "red")

    drawGrid(screen)
    pygame.display.flip()

