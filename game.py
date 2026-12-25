import pygame, sys, random


class Game:

    def __init__(self):
        self.COLS = 7
        self.ROWS = 6

        self.TILE_SIZE = 100



        self.blue = [0 for _ in range(self.ROWS)]
        self.red  = [0 for _ in range(self.ROWS)]
        self.col_height = [0 for _ in range(self.COLS)]
        self.turn = 0


        self.width = 700
        self.height = 600


        self.screen = pygame.display.set_mode((self.width , self.height))
        self.clock = pygame.time.Clock()
        self.SCORES = [0, 1, 5, 50, 1000000]

    def resetGame(self):
        self.blue = [0 for _ in range(self.ROWS)]
        self.red  = [0 for _ in range(self.ROWS)]
        self.col_height = [0 for _ in range(self.COLS)]
        self.turn = 0

    def drawGrid(self):
        off = 2
        for x in range(self.COLS):
            start = (x*self.TILE_SIZE -off, 0)
            end = (x*self.TILE_SIZE -off, self.height)
            pygame.draw.line(self.screen,"White",start,end,1)

        for y in range(self.ROWS):
                start = (0 , y*self.TILE_SIZE -off)
                end = (self.width , y*self.TILE_SIZE -off)
                pygame.draw.line(self.screen,"White",start,end,1)

    def drawDisc(self, discs , color):
        offx = self.TILE_SIZE / 2
        offy = self.TILE_SIZE / 2
        for id , discbit in enumerate(discs):
            x = 0
            y = id
            discbit &= 0xFF
            bits = self.COLS
            for shift in reversed(range(bits)):
                bit = (discbit >> shift) & 1
                if (bit == 1):
                    pygame.draw.circle(self.screen,color,(x*self.TILE_SIZE + offx , y * self.TILE_SIZE + offy) , self.TILE_SIZE / 2 ,)
                x += 1

    def drawDiscs(self):
        self.drawDisc(self.blue,"blue")
        self.drawDisc(self.red,"red")

    def processInput(self):
        if pygame.mouse.get_just_pressed()[0] == True:
            x , y = pygame.mouse.get_pos()
            x = int( x / self.TILE_SIZE)
            y = (self.ROWS - self.col_height[x] - 1 )
            bit = self.COLS - ( x + 1)
            if y < 0:
                return 
            if turn == 0:
                self.blue[y] |= (1 << bit)
            else:
                self.red[y] |= (1 << bit)
            self.col_height[x] += 1
            turn ^= 1

    def isGameOver(self):
        win_size = 4
        #vertical
        for i in range( self.ROWS - win_size + 1):
            blues = self.blue[i : i+win_size]
            reds = self.red[i : i+win_size]

            blue_and = 0xFF
            red_and = 0XFF

            for r in blues:
                blue_and &= r
            for r in reds:
                red_and &= r

            if blue_and > 0 or red_and > 0:
                return True
        #horizontal
        for row in self.blue:
            if row & (row) >> 1 & (row >> 2) & (row >> 3):
                return True
        for row in self.red:
            if row & (row) >> 1 & (row >> 2) & (row >> 3):
                return True
        #diagonal
        for i in range( self.ROWS - win_size + 1):
            a , b, c ,d = self.blue[i : i+win_size]

            if (a >> 3) & (b >> 2) & (c >> 1) & d:
                return True
            if  a & (b >> 1) & (c >> 2) & (d >> 3):
                return True

            a , b, c ,d = self.red[i : i+win_size]
            if (a >> 3) & (b >> 2) & (c >> 1) & d:
                return True

            if  a & (b >> 1) & (c >> 2) & (d >> 3):
                return True

        return False

    def getScore(self,b_count, r_count):
        if b_count and r_count:
            return 0

        return self.SCORES[b_count] - self.SCORES[r_count]

    def heuristicScore(self):

        win_size = 4
        score = 0

        #horizontal
        for i in range(self.ROWS):
            b = self.blue[i]
            r = self.red[i]

            for _ in range(self.COLS - win_size + 1):
                win_b = b & 0xF
                win_r = r & 0xF

                cb = win_b.bit_count()
                cr = win_r.bit_count()

                score += self.getScore(cb, cr)

                b >>= 1
                r >>= 1

        # vertical
        for i in range( self.ROWS - win_size + 1):
            blues = self.blue[i : i+win_size]
            reds = self.red[i : i+win_size]

            for j in range(self.COLS):
                mask = 1 << j
                cb = 0
                cr = 0

                for b in blues:
                    cb += (b & mask).bit_count()
                for r in reds:
                    cr += (r & mask).bit_count()

                score += self.getScore(cb , cr)
        #diagonal
        for i in range( self.ROWS - win_size + 1):
            a , b, c ,d = self.blue[i : i+win_size]
            blues = [(a >> 3) ,  (b >> 2) , (c >> 1) , d]
            a , b, c ,d = self.red[i : i+win_size]
            reds = [(a >> 3) ,  (b >> 2) , (c >> 1) , d]

            for j in range(self.COLS - 3):
                mask = 1 << j
                cb = 0
                cr = 0

                for b in blues:
                    cb += (b & mask).bit_count()
                for r in reds:
                    cr += (r & mask).bit_count()
                score += self.getScore(cb, cr)

            a , b, c ,d = self.blue[i : i+win_size]
            blues = [a ,  (b << 1) , (c << 2) , (d << 3)]
            a , b, c ,d = self.red[i : i+win_size]
            reds = [a ,  (b << 1) , (c << 2) , (d << 3)]

            for j in range(3, self.COLS):
                mask = 1 << j
                cb = 0
                cr = 0

                for b in blues:
                    cb += (b & mask).bit_count()
                for r in reds:
                    cr += (r & mask).bit_count()
                score += self.getScore(cb, cr)

        return score

    def makeMove(self,x):
        if x is None:
            return
        y = (self.ROWS - self.col_height[x] - 1 )
        bit = self.COLS - ( x + 1)
        if y < 0:
            return -1
        if self.turn == 0:
            self.blue[y] |= (1 << bit)
        else:
            self.red[y] |= (1 << bit)
        self.col_height[x] += 1
        self.turn ^= 1

    def resetMove(self,x):
        if self.col_height[x] == 0:
            return

        self.col_height[x] -= 1
        self.turn ^= 1

        y = self.ROWS - self.col_height[x] - 1
        bit = self.COLS - x - 1

        if self.turn == 0:
            self.blue[y] ^= (1 << bit)
        else:
            self.red[y] ^= (1 << bit)

    def blueWon(self):
        # Vertical
        for i in range(self.ROWS - 3):
            if self.blue[i] & self.blue[i+1] & self.blue[i+2] & self.blue[i+3]:
                return True

        # Horizontal
        for row in self.blue:
            if row & (row >> 1) & (row >> 2) & (row >> 3):
                return True

        # Diagonal: /
        for i in range(self.ROWS - 3):
            a, b, c, d = self.blue[i:i+4]
            if (a >> 3) & (b >> 2) & (c >> 1) & d:
                return True

        # Diagonal: \
        for i in range(self.ROWS - 3):
            a, b, c, d = self.blue[i:i+4]
            if a & (b >> 1) & (c >> 2) & (d >> 3):
                return True

        return False

    def redWon(self):
        # Vertical
        for i in range(self.ROWS - 3):
            if self.red[i] & self.red[i+1] & self.red[i+2] & self.red[i+3]:
                return True

        # Horizontal
        for row in self.red:
            if row & (row >> 1) & (row >> 2) & (row >> 3):
                return True

        # Diagonal: /
        for i in range(self.ROWS - 3):
            a, b, c, d = self.red[i:i+4]
            if (a >> 3) & (b >> 2) & (c >> 1) & d:
                return True

        # Diagonal: \
        for i in range(self.ROWS - 3):
            a, b, c, d = self.red[i:i+4]
            if a & (b >> 1) & (c >> 2) & (d >> 3):
                return True

        return False

    def terminalScore(self,depth):
        if self.blueWon():
            return 1000000 + depth
        if self.redWon():
            return -1000000 - depth
        return 0

    def minmax(self,depth, maximizing, alpha=float("-inf"), beta=float("inf")):
        if self.isGameOver():
            return self.terminalScore(depth)
        if all(h == self.ROWS for h in self.col_height):
            return 0
        if depth == 0:
            return self.heuristicScore()

        best = float("-inf") if maximizing else float("inf")

        for i in [3, 2, 4, 1, 5, 0, 6]:
            if self.col_height[i] == self.ROWS:
                continue

            self.makeMove(i)
            score = self.minmax(depth - 1, not maximizing, alpha, beta)
            self.resetMove(i)

            if maximizing:
                best = max(best, score)
                alpha = max(alpha, best)
            else:
                best = min(best, score)
                beta = min(beta, best)

            if alpha >= beta:
                break

        return best
    
    def bestMove(self,depth, maximizing):
        if depth == 0:
            actions = []
            for i , h in enumerate(self.col_height):
                if h == self.ROWS:
                    continue
                actions.append(i)

            return random.choice(actions)
        best_score = float("-inf") if maximizing else float("inf")
        best_moves = []
        for i in range(self.COLS):
            if self.col_height[i] == self.ROWS:
                continue

            self.makeMove(i)
            score = self.minmax(depth - 1, not maximizing)
            self.resetMove(i)

            better = score > best_score if maximizing else score < best_score
            if better:
                best_score = score
                best_moves = [i]
            elif score == best_score:
                best_moves.append(i)

        return random.choice(best_moves)    

    def drawGame(self):
        self.screen.fill("black")
        self.drawGrid()
        self.drawDiscs()

    def step(self,x,depth):
        self.makeMove(x)
        h1 = self.heuristicScore()
        if ( self.blueWon()):
            return 100 , True
        move = self.bestMove(depth,False)
        self.makeMove(move)
        if ( self.redWon()):
            return -100 , True
        h2 = self.heuristicScore()

        return h2 - h1 , False

