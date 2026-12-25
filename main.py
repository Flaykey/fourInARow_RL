import pygame
from game import Game

pygame.init()

game = Game()


game.step(2)
game.drawGame()
pygame.display.flip()
pygame.time.wait(2000)


