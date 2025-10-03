from if3_game.engine import Game, Layer, init
from pyglet.window import key
from pong import RESOLUTION, PongPlayer, PongSprite, PongBall, PongGame


init(RESOLUTION, "Pong")

game = PongGame()

game.run()