import pygame , random
from game import Game

game = Game()


q_table = dict()
return_seq = []
reward_seq = []
episode_end = False
gamma = 0.9
alpha = 0.1
epsilon = 1.0

def getAvailableActions(game : Game):
    actions = []
    for i , h in enumerate(game.col_height):
        if h == game.ROWS:
            continue
        actions.append(i)

    return actions

def getState(game : Game):
    state = []

    for i in game.blue:
        state.append(i)
    for i in game.red:
        state.append(i)

    return state

def explore(game : Game):
    avail_act = getAvailableActions(game)
    if(len(avail_act) == 0):
        return None
    return random.choice(avail_act)

def exploit(game : Game , state):
    avail_act = getAvailableActions(game)
    pre = float("-inf")
    act = None
    for i in avail_act:
        key = tuple([*state , i])
        if key in q_table:
            v = q_table[key]
        else:
            q_table[key] = 0
            return random.choice(avail_act)
        if pre < v:
            pre = v
            act = i

    return act

def action(game : Game , depth):
    state = getState(game)
    r = random.random()
    if r > epsilon:
        a = exploit(game , state)
    if r < epsilon:
        a = explore(game)

    r , ended = game.step(a , depth)

    reward_seq.append([*state , a , r])
    key = tuple([*state , a])
    if key not in q_table:
        q_table[key] = 0

    return ended

def calcReturn():
    pre = 0
    return_seq.clear()
    for seq in reversed(reward_seq):
        pre = seq[-1] + gamma * pre
        return_seq.append([*seq[:-1] , pre])

def updateQTable():

    for seq in return_seq:
        state = tuple(seq[:-1])
        q_table[state] = q_table[state] + alpha * (seq[-1] - q_table[state])

epsilon_min = 0.05
epsilon_decay = 0.9999
depth = 1
for episode in range(1 , 2_000_00):

    game.resetGame()
    episode_end = False

    reward_seq.clear()
    return_seq.clear()

    while not episode_end:
        episode_end = action(game , depth)

    calcReturn()
    updateQTable()

    epsilon = max(
        epsilon_min,
        epsilon * epsilon_decay
    )
    if episode % 1_00_00 == 0:
        depth = min(5 , depth +1)

        game.drawGame()
        pygame.display.flip()

        pygame.time.wait(1000)
for i in range(len(return_seq)):

    print(f"time {i} : reward : {reward_seq[i][-1]}  return : {return_seq[len(return_seq) - 1- i][-1]} ")

print(len(q_table))


     


