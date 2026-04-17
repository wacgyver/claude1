import math
import random
from dataclasses import dataclass

import pygame


WIDTH, HEIGHT = 1200, 720
BACKGROUND = (8, 10, 20)
FPS = 60
PARTICLES_PER_FRAME = 5
MAX_PARTICLES = 1800


@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    radius: float
    life: float
    max_life: float
    hue_shift: float

    def update(self) -> None:
        self.vx *= 0.985
        self.vy *= 0.985
        self.x += self.vx
        self.y += self.vy
        self.life -= 1.0

    @property
    def alive(self) -> bool:
        return self.life > 0

    def alpha(self) -> int:
        t = self.life / self.max_life
        # Smooth pulse fade-in and fade-out.
        pulse = math.sin(t * math.pi)
        return max(0, min(255, int(220 * pulse)))

    def color(self, t: float) -> tuple[int, int, int]:
        phase = (t * 0.07 + self.hue_shift) % 360
        return hsv_to_rgb(phase, 0.45, 1.0)


def hsv_to_rgb(h: float, s: float, v: float) -> tuple[int, int, int]:
    h = h % 360
    c = v * s
    x = c * (1 - abs((h / 60) % 2 - 1))
    m = v - c

    if h < 60:
        r, g, b = c, x, 0
    elif h < 120:
        r, g, b = x, c, 0
    elif h < 180:
        r, g, b = 0, c, x
    elif h < 240:
        r, g, b = 0, x, c
    elif h < 300:
        r, g, b = x, 0, c
    else:
        r, g, b = c, 0, x

    return (
        int((r + m) * 255),
        int((g + m) * 255),
        int((b + m) * 255),
    )


def spawn_particles(mouse_pos: tuple[int, int], particles: list[Particle]) -> None:
    mx, my = mouse_pos
    for _ in range(PARTICLES_PER_FRAME):
        angle = random.uniform(0, math.tau)
        speed = random.uniform(0.4, 2.4)
        spread = random.uniform(6, 28)

        px = mx + math.cos(angle) * spread
        py = my + math.sin(angle) * spread

        particles.append(
            Particle(
                x=px,
                y=py,
                vx=math.cos(angle) * speed + random.uniform(-0.3, 0.3),
                vy=math.sin(angle) * speed + random.uniform(-0.3, 0.3),
                radius=random.uniform(3.0, 9.5),
                life=random.uniform(80, 180),
                max_life=random.uniform(80, 180),
                hue_shift=random.uniform(0, 360),
            )
        )

    if len(particles) > MAX_PARTICLES:
        overflow = len(particles) - MAX_PARTICLES
        del particles[:overflow]


def draw_particle(surface: pygame.Surface, particle: Particle, t: float) -> None:
    alpha = particle.alpha()
    if alpha <= 0:
        return

    color = particle.color(t)
    size = int(particle.radius * 4)
    glow = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)

    center = size
    # Draw concentric circles for a soft aura.
    for i in range(4, 0, -1):
        r = int(particle.radius * i * 0.9)
        a = int(alpha / (i * 1.4))
        pygame.draw.circle(glow, (*color, a), (center, center), r)

    surface.blit(glow, (particle.x - center, particle.y - center), special_flags=pygame.BLEND_ALPHA_SDL2)


def main() -> None:
    pygame.init()
    pygame.display.set_caption("Zen Partikkel-system")
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()

    particles: list[Particle] = []
    running = True
    time_tick = 0.0

    while running:
        dt = clock.tick(FPS) / 16.666
        time_tick += dt

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False

        mouse = pygame.mouse.get_pos()
        spawn_particles(mouse, particles)

        for p in particles:
            p.update()
        particles = [p for p in particles if p.alive]

        # Gentle translucent overlay leaves smooth trails.
        fade_layer = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        fade_layer.fill((*BACKGROUND, 32))
        screen.blit(fade_layer, (0, 0))

        for p in particles:
            draw_particle(screen, p, time_tick)

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
