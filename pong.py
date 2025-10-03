from if3_game.engine import Game, Layer, Sprite, Text
from pyglet.window import key
from random import choice, randint


RESOLUTION = [640, 480]

PLAYER_SPEED_y = 200

P1_POS = 30, RESOLUTION[1] / 2
P1_COLOR = 0, 200, 200 # cyan
P1_KEYS = key.Z, key.S

P2_POS = RESOLUTION[0] - 30, RESOLUTION[1] / 2
P2_COLOR = 200, 0, 200 # magenta
P2_KEYS = key.UP, key.DOWN

PLAYGROUND_COLOR = 200, 200, 0 # yellow

BALL_POSITION = RESOLUTION[0] / 2, RESOLUTION[1] / 2
BALL_COLOR = 200, 200, 200
BALL_SPEED = 100, 100
ball_speed_x = randint(1, 200)
ball_speed_y = 200 - ball_speed_x

class PongGame(Game):

    def __init__(self):

        super().__init__()

        self.playground = Layer()
        self.playground.add(PongSprite("playground", (0, 0), color=PLAYGROUND_COLOR))

        self.game_layer = Layer()
        self.p1 = PongPlayer(P1_POS, P1_COLOR, PLAYER_SPEED_y, P1_KEYS)
        self.p2 = PongPlayer(P2_POS, P2_COLOR, PLAYER_SPEED_y, P2_KEYS)

        self.ball = PongBall(BALL_POSITION, BALL_COLOR, (ball_speed_x, ball_speed_y))

        self.game_layer.add(self.p1, self.p2, self.ball)

        self.ui_layer = UILayer(self.ball)

        self.add(self.playground, self.game_layer, self.ui_layer)
    
class UILayer(Layer):

    def __init__(self, ball):
        super().__init__()

        self.ball = ball

        self.p1_score_display = Text(f"Player 1: {ball.p1_score}", (20, RESOLUTION[1] - 20), color = (255, 255, 255), anchor = ("left", "top"))
        self.p2_score_display = Text(f"Player 2: {ball.p2_score}", (RESOLUTION[0] - 20, RESOLUTION [1] - 20), color = (255, 255, 255), anchor = ("right", "top"))
        self.add(self.p1_score_display, self.p2_score_display)
        

    def update(self, dt):
        super().update(dt)
        self.p1_score_display.text = f"Player 1: {self.ball.p1_score}"
        self.p2_score_display.text = f"Player 2: {self.ball.p2_score}"



class PongSprite(Sprite):

    def __init__(self, image, position, anchor=(0,0), color=(255,255,255), collision_shape="rectangle"):
        
        image = f"sprites/{image}.png" 
        super().__init__(image, position, anchor=anchor, collision_shape=collision_shape)
        self.color = color


class PongPlayer(PongSprite):
    
    def __init__(self, position, color, speed, keys_move):

        super().__init__("player", position, anchor=(8,32), color=color, collision_shape="rectangle")
        self.speed = speed
        self.key_up, self.key_down = keys_move 
        self.movement = 0
    

    def move(self, move_y):
        x, y = self.position
        y += move_y
        self.position = x, y

        rect = self.get_rect()
        if rect.top >= RESOLUTION[1]:
            y = RESOLUTION[1] - rect.height / 2
        elif rect.bottom <= 0: 
            y = rect.height / 2

        self.position = x, y

    def update(self, dt):
        super().update(dt)

        move_y = self.speed * self.movement * dt
        self.move(move_y)

    def on_key_press(self, key, modifiers):
        if key == self.key_down:
            self.movement = -1
        elif key == self.key_up:
            self.movement = 1

    def on_key_release(self, key, modifiers):
        if key == self.key_down and self.movement == -1:
            self.movement = 0
        elif key == self.key_up and self.movement == 1:
            self.movement = 0


class PongBall(PongSprite):

    def __init__(self, position, color, speed, cooldown=3.0):

        super().__init__("ball", position, anchor=(8,8), color=color, collision_shape="circle")
        self.speed = list(speed) # si speed était un tuple, il devient une list
        self.acceleration = 0
        self.start_position = position
        self.start_color = color
        self.cooldown = cooldown
        self.reset()
        self.p1_score = 0
        self.p2_score = 0

    def reset(self):
        self.position = self.start_position
        self.speed = [choice([-1.0 , 1]) * self.speed[0], choice([-1 , 1]) * self.speed[0]]
        self.acceleration = 0
        self.color = self.start_color
        self.__time = self.cooldown

    def on_collision(self, other):
        super().on_collision(other)
        if isinstance(other, PongPlayer):
            self.speed[0] *= -1
            self.acceleration += 1
            self.speed[1] += other.movement * other.speed /5 *self.acceleration
            self.color = other.color

    def update(self, dt):
        super().update(dt)

        if self.__time > 0.0:
            self.__time -= dt
            return 
        
        x, y = self.position
        sx, sy = self.speed

        x += sx * dt
        y += sy * dt

        self.position = x, y

        rect = self.get_rect()

        if rect.right >= RESOLUTION[0]:
            self.p1_score += 1
            self.reset()
            return
        
        if rect.left <= 0:
            self.p2_score += 1
            self.reset()
            return

        rect = self.get_rect()
        if rect.top >= RESOLUTION[1]:
            y = RESOLUTION[1] - rect.height / 2
            self.speed[1] *= -1
        elif rect.bottom <= 0: 
            y = rect.height / 2
            self.speed[1] *= -1

        self.position = x, y
