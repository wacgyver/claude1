import turtle

# Window setup
WIDTH, HEIGHT = 900, 600
PADDLE_SPEED = 28
BALL_SPEED_X = 4.2
BALL_SPEED_Y = 4.2

screen = turtle.Screen()
screen.title("Classic Pong")
screen.bgcolor("black")
screen.setup(width=WIDTH, height=HEIGHT)
screen.tracer(0)

# Center dashed line (blue)
center_line = turtle.Turtle()
center_line.hideturtle()
center_line.penup()
center_line.color("deepskyblue")
center_line.pensize(3)
center_line.goto(0, HEIGHT // 2 - 30)
center_line.setheading(270)
for _ in range(20):
    center_line.pendown()
    center_line.forward(12)
    center_line.penup()
    center_line.forward(12)

# Score display
score_a = 0
score_b = 0

score_writer = turtle.Turtle()
score_writer.hideturtle()
score_writer.penup()
score_writer.color("white")
score_writer.goto(0, HEIGHT // 2 - 60)
score_writer.write(
    f"Player A: {score_a}   Player B: {score_b}",
    align="center",
    font=("Courier", 20, "bold"),
)


def update_score():
    score_writer.clear()
    score_writer.write(
        f"Player A: {score_a}   Player B: {score_b}",
        align="center",
        font=("Courier", 20, "bold"),
    )


# Left paddle (blue line-like rectangle)
paddle_a = turtle.Turtle()
paddle_a.speed(0)
paddle_a.shape("square")
paddle_a.color("deepskyblue")
paddle_a.shapesize(stretch_wid=5, stretch_len=1)
paddle_a.penup()
paddle_a.goto(-WIDTH // 2 + 50, 0)

# Right paddle (blue line-like rectangle)
paddle_b = turtle.Turtle()
paddle_b.speed(0)
paddle_b.shape("square")
paddle_b.color("deepskyblue")
paddle_b.shapesize(stretch_wid=5, stretch_len=1)
paddle_b.penup()
paddle_b.goto(WIDTH // 2 - 50, 0)

# Ball
ball = turtle.Turtle()
ball.speed(0)
ball.shape("circle")
ball.color("white")
ball.penup()
ball.goto(0, 0)
ball.dx = BALL_SPEED_X
ball.dy = BALL_SPEED_Y


def paddle_a_up():
    y = paddle_a.ycor() + PADDLE_SPEED
    if y > HEIGHT // 2 - 60:
        y = HEIGHT // 2 - 60
    paddle_a.sety(y)


def paddle_a_down():
    y = paddle_a.ycor() - PADDLE_SPEED
    if y < -HEIGHT // 2 + 60:
        y = -HEIGHT // 2 + 60
    paddle_a.sety(y)


def paddle_b_up():
    y = paddle_b.ycor() + PADDLE_SPEED
    if y > HEIGHT // 2 - 60:
        y = HEIGHT // 2 - 60
    paddle_b.sety(y)


def paddle_b_down():
    y = paddle_b.ycor() - PADDLE_SPEED
    if y < -HEIGHT // 2 + 60:
        y = -HEIGHT // 2 + 60
    paddle_b.sety(y)


# Keyboard bindings
screen.listen()
screen.onkeypress(paddle_a_up, "w")
screen.onkeypress(paddle_a_down, "s")
screen.onkeypress(paddle_b_up, "Up")
screen.onkeypress(paddle_b_down, "Down")


def reset_ball(direction=1):
    ball.goto(0, 0)
    ball.dx = BALL_SPEED_X * direction
    ball.dy = BALL_SPEED_Y if ball.dy > 0 else -BALL_SPEED_Y


# Main game loop
while True:
    screen.update()

    # Move the ball
    ball.setx(ball.xcor() + ball.dx)
    ball.sety(ball.ycor() + ball.dy)

    # Top/bottom wall bounce
    if ball.ycor() > HEIGHT // 2 - 10:
        ball.sety(HEIGHT // 2 - 10)
        ball.dy *= -1
    elif ball.ycor() < -HEIGHT // 2 + 10:
        ball.sety(-HEIGHT // 2 + 10)
        ball.dy *= -1

    # Right side score
    if ball.xcor() > WIDTH // 2 - 10:
        score_a += 1
        update_score()
        reset_ball(direction=-1)

    # Left side score
    if ball.xcor() < -WIDTH // 2 + 10:
        score_b += 1
        update_score()
        reset_ball(direction=1)

    # Paddle collisions
    if (
        WIDTH // 2 - 70 < ball.xcor() < WIDTH // 2 - 45
        and paddle_b.ycor() - 55 < ball.ycor() < paddle_b.ycor() + 55
    ):
        ball.setx(WIDTH // 2 - 70)
        ball.dx *= -1

    if (
        -WIDTH // 2 + 45 < ball.xcor() < -WIDTH // 2 + 70
        and paddle_a.ycor() - 55 < ball.ycor() < paddle_a.ycor() + 55
    ):
        ball.setx(-WIDTH // 2 + 70)
        ball.dx *= -1
