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
class Mood:
    name: str
    background: tuple[int, int, int]
    hue_base: float
    hue_range: float
    saturation: float
    value: float
    drag: float
    speed_min: float
    speed_max: float
    spread_min: float
    spread_max: float
    fade_alpha: int


MOODS: list[Mood] = [
    Mood(
        name="Ocean",
        background=(8, 14, 30),
        hue_base=185.0,
        hue_range=55.0,
        saturation=0.40,
        value=0.95,
        drag=0.987,
        speed_min=0.25,
        speed_max=1.7,
        spread_min=5.0,
        spread_max=25.0,
        fade_alpha=26,
    ),
    Mood(
        name="Sunset",
        background=(24, 10, 18),
        hue_base=18.0,
        hue_range=65.0,
        saturation=0.55,
        value=1.00,
        drag=0.983,
        speed_min=0.35,
        speed_max=2.0,
        spread_min=8.0,
        spread_max=30.0,
        fade_alpha=30,
    ),
    Mood(
        name="Forest",
        background=(9, 20, 14),
        hue_base=118.0,
        hue_range=42.0,
        saturation=0.44,
        value=0.92,
        drag=0.989,
        speed_min=0.2,
        speed_max=1.45,
        spread_min=6.0,
        spread_max=22.0,
        fade_alpha=22,
    ),
    Mood(
        name="Neon",
        background=(6, 5, 14),
        hue_base=275.0,
        hue_range=130.0,
        saturation=0.62,
        value=1.00,
        drag=0.979,
        speed_min=0.55,
        speed_max=2.8,
        spread_min=7.0,
        spread_max=32.0,
        fade_alpha=36,
    ),
]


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

    def update(self, drag: float) -> None:
        self.vx *= drag
        self.vy *= drag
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

    def color(self, t: float, mood: Mood) -> tuple[int, int, int]:
        phase = (mood.hue_base + t * 0.07 + self.hue_shift) % 360
        return hsv_to_rgb(phase, mood.saturation, mood.value)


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


def spawn_particles(mouse_pos: tuple[int, int], particles: list[Particle], mood: Mood) -> None:
    mx, my = mouse_pos
    for _ in range(PARTICLES_PER_FRAME):
        angle = random.uniform(0, math.tau)
        speed = random.uniform(mood.speed_min, mood.speed_max)
        spread = random.uniform(mood.spread_min, mood.spread_max)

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
                hue_shift=random.uniform(0, mood.hue_range),
            )
        )

    if len(particles) > MAX_PARTICLES:
        overflow = len(particles) - MAX_PARTICLES
        del particles[:overflow]


def draw_particle(surface: pygame.Surface, particle: Particle, t: float, mood: Mood) -> None:
    alpha = particle.alpha()
    if alpha <= 0:
        return

    color = particle.color(t, mood)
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
    mood_index = 0
    mood = MOODS[mood_index]
    running = True
    time_tick = 0.0
    show_hud = True
    font = pygame.font.SysFont("Segoe UI", 18)

    while running:
        dt = clock.tick(FPS) / 16.666
        time_tick += dt

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_h:
                show_hud = not show_hud
            if event.type == pygame.KEYDOWN and event.key in (
                pygame.K_1,
                pygame.K_2,
                pygame.K_3,
                pygame.K_4,
            ):
                mood_index = event.key - pygame.K_1
                mood = MOODS[mood_index]

        mouse = pygame.mouse.get_pos()
        spawn_particles(mouse, particles, mood)

        for p in particles:
            p.update(mood.drag)
        particles = [p for p in particles if p.alive]

        # Gentle translucent overlay leaves smooth trails.
        fade_layer = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        fade_layer.fill((*mood.background, mood.fade_alpha))
        screen.blit(fade_layer, (0, 0))

        for p in particles:
            draw_particle(screen, p, time_tick, mood)

        if show_hud:
            hint_text = f"Mood: {mood.name}  |  1:Ocean 2:Sunset 3:Forest 4:Neon  |  H:Hide HUD  |  ESC:Quit"
            hint_surface = font.render(hint_text, True, (210, 220, 235))
            hint_back = pygame.Surface((hint_surface.get_width() + 14, hint_surface.get_height() + 10), pygame.SRCALPHA)
            hint_back.fill((5, 8, 16, 120))
            screen.blit(hint_back, (14, 14))
            screen.blit(hint_surface, (21, 19))

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
