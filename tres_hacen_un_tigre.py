import pygame
import math
import random
import array
import sys
import os

# ==============================================================================
# CONFIGURACIÓN GLOBAL (VENTANA VS. MUNDO EXPANDIDO)
# ==============================================================================
WIDTH, HEIGHT = 1360, 820          # Resolución de ventana
WORLD_W, WORLD_H = 2200, 1360      # Terreno expandido (~2.4x más área)
HUD_TOP = 84
HUD_BOTTOM = 44
VIEW_H = HEIGHT - HUD_TOP - HUD_BOTTOM

FPS = 60
TOTAL_GAME_TIME = 340.0  # 5 minutos y 40 segundos para los Actos I al X (Acto XI ignora el tiempo)

COL_PARCHMENT_BASE = (242, 232, 207)
COL_PARCHMENT_DARK = (224, 210, 178)
COL_TILE_LINE = (212, 196, 162)
COL_INK_BLACK = (24, 22, 20)
COL_INK_GRAY = (85, 80, 75)
COL_INK_LIGHT = (160, 150, 135)
COL_VERMILION = (205, 42, 35)
COL_VERMILION_GLOW = (255, 85, 65)
COL_GOLD = (212, 160, 45)
COL_GUARD_BLUE = (45, 85, 115)
COL_GUARD_DARK = (26, 48, 68)
COL_ALERT_ORANGE = (230, 115, 25)
COL_HUNTER_PURPLE = (95, 35, 115)
COL_INCENSE_TEAL = (42, 135, 125)
COL_BAMBOO_GREEN = (68, 125, 72)
COL_WATER_JADE = (118, 168, 162)
COL_WATER_DEEP = (86, 138, 134)
COL_WALL = (58, 52, 46)
COL_WALL_TOP = (84, 76, 68)

# ==============================================================================
# MOTOR DE AUDIO HÍBRIDO (MÚSICA + MP3 EXTERNO + SINTETIZADOR PROCEDURAL)
# ==============================================================================
class SoundEngine:
    def __init__(self):
        self.enabled = False
        self.music_loaded = False
        self.music_muted = False
        try:
            pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
            self.enabled = True
            self.sample_rate = 44100
            self.snd_whisper = self._make_whisper()
            self.snd_bell = self._make_chime(520, 0.35)
            self.snd_link = self._make_chime(740, 0.45)
            self.snd_gong = self._make_gong()
            self.snd_dispel = self._make_dispel()
            self.snd_smash = self._make_smash()
            self.snd_win = self._make_win()
            self.snd_alert = self._make_alert()
            self.snd_lose = self._make_lose()
            self.snd_claw = self._make_claw()
            self.snd_meow = self._make_meow()

            base_dir = os.path.dirname(os.path.abspath(__file__))
            roar_path = os.path.join(base_dir, "rugidoLeon.mp3")
            if os.path.exists(roar_path):
                self.snd_roar = pygame.mixer.Sound(roar_path)
                self.snd_roar.set_volume(0.85)
            else:
                self.snd_roar = self._make_tiger_roar()

            for candidate in ("cancion.mp3", "cancion.mp3.mpeg", "cancion.ogg"):
                music_path = os.path.join(base_dir, candidate)
                if os.path.exists(music_path):
                    pygame.mixer.music.load(music_path)
                    pygame.mixer.music.set_volume(0.32)
                    self.music_loaded = True
                    break
        except Exception:
            self.enabled = False

    def play_music(self):
        if self.enabled and self.music_loaded and not pygame.mixer.music.get_busy():
            pygame.mixer.music.play(-1)

    def toggle_music(self):
        if not (self.enabled and self.music_loaded):
            return
        self.music_muted = not self.music_muted
        pygame.mixer.music.set_volume(0.0 if self.music_muted else 0.32)

    def _build_sound(self, samples):
        stereo_samples = []
        for s in samples:
            val = max(-32767, min(32767, int(s * 32767)))
            stereo_samples.append(val)
            stereo_samples.append(val)
        buf = array.array('h', stereo_samples)
        return pygame.mixer.Sound(buffer=buf)

    def _make_whisper(self):
        n = int(self.sample_rate * 0.25)
        samples = [
            (random.uniform(-0.3, 0.3) + math.sin(2 * math.pi * (300 + (i / n) * 200) * (i / self.sample_rate)) * 0.15)
            * math.sin((i / n) * math.pi)
            for i in range(n)
        ]
        return self._build_sound(samples)

    def _make_claw(self):
        n = int(self.sample_rate * 0.16)
        samples = []
        for i in range(n):
            t = i / self.sample_rate
            env = math.exp(-t * 22.0)
            freq = 950 - 650 * (t / 0.16)
            s = (random.uniform(-0.55, 0.55) + math.sin(2 * math.pi * freq * t) * 0.45) * env
            samples.append(s)
        return self._build_sound(samples)

    def _make_meow(self):
        n = int(self.sample_rate * 0.45)
        samples = []
        for i in range(n):
            t = i / self.sample_rate
            p = t / 0.45
            env = math.sin(p * math.pi) ** 0.7
            freq = 560 + 260 * math.sin(p * math.pi) - 110 * (p ** 2)
            s = (math.sin(2 * math.pi * freq * t) * 0.42 +
                 math.sin(2 * math.pi * freq * 2.0 * t) * 0.18 +
                 math.sin(2 * math.pi * freq * 3.0 * t) * 0.08) * env
            samples.append(s)
        return self._build_sound(samples)

    def _make_chime(self, freq, dur):
        n = int(self.sample_rate * dur)
        samples = []
        for i in range(n):
            t = i / self.sample_rate
            env = math.exp(-t * 6.5)
            samples.append((math.sin(2 * math.pi * freq * t) * 0.4 + math.sin(2 * math.pi * freq * 1.5 * t) * 0.2) * env)
        return self._build_sound(samples)

    def _make_gong(self):
        n = int(self.sample_rate * 1.0)
        samples = []
        for i in range(n):
            t = i / self.sample_rate
            env = math.exp(-t * 2.8)
            s = (math.sin(2 * math.pi * 165 * t) * 0.45 +
                 math.sin(2 * math.pi * 247.5 * t) * 0.3 +
                 math.sin(2 * math.pi * 412 * t) * 0.15) * env
            samples.append(s)
        return self._build_sound(samples)

    def _make_alert(self):
        n = int(self.sample_rate * 0.22)
        samples = []
        for i in range(n):
            t = i / self.sample_rate
            freq = 580 if t < 0.1 else 860
            samples.append(math.sin(2 * math.pi * freq * t) * 0.35 * math.exp(-t * 4.0))
        return self._build_sound(samples)

    def _make_tiger_roar(self):
        n = int(self.sample_rate * 1.05)
        samples = []
        for i in range(n):
            t = i / self.sample_rate
            env = math.sin(min(1.0, t / 0.15) * math.pi / 2) * math.exp(-max(0, t - 0.2) * 2.3)
            base_freq = 115 - 35 * (t / 1.05) + 12 * math.sin(2 * math.pi * 28 * t)
            growl = math.sin(2 * math.pi * base_freq * t) + 0.5 * math.sin(2 * math.pi * base_freq * 2.02 * t)
            grit = random.uniform(-0.45, 0.45)
            samples.append((growl * 0.45 + grit * 0.35) * env)
        return self._build_sound(samples)

    def _make_dispel(self):
        n = int(self.sample_rate * 0.35)
        samples = []
        for i in range(n):
            t = i / self.sample_rate
            env = math.exp(-t * 7.0)
            freq = 320 - 160 * (t / 0.35)
            samples.append(math.sin(2 * math.pi * freq * t) * 0.35 * env)
        return self._build_sound(samples)

    def _make_smash(self):
        n = int(self.sample_rate * 0.4)
        samples = []
        for i in range(n):
            t = i / self.sample_rate
            env = math.exp(-t * 8.0)
            samples.append((random.uniform(-0.7, 0.7) * 0.5 + math.sin(2 * math.pi * 65 * t) * 0.6) * env)
        return self._build_sound(samples)

    def _make_win(self):
        n = int(self.sample_rate * 0.8)
        notes = [440, 554.37, 659.25, 880]
        samples = []
        for i in range(n):
            t = i / self.sample_rate
            idx = min(3, int(t / 0.2))
            local_t = t - idx * 0.2
            samples.append(math.sin(2 * math.pi * notes[idx] * t) * 0.35 * math.exp(-local_t * 4.5))
        return self._build_sound(samples)

    def _make_lose(self):
        n = int(self.sample_rate * 0.75)
        notes = [311.13, 277.18, 220.0]
        samples = []
        for i in range(n):
            t = i / self.sample_rate
            idx = min(2, int(t / 0.25))
            local_t = t - idx * 0.25
            samples.append(math.sin(2 * math.pi * notes[idx] * t) * 0.4 * math.exp(-local_t * 3.5))
        return self._build_sound(samples)

    def play(self, name):
        if not self.enabled:
            return
        snd = getattr(self, f"snd_{name}", None)
        if snd:
            if name in ("roar", "meow"):
                snd.stop()
            snd.play()

# ==============================================================================
# UTILIDADES GRÁFICAS, RAYCASTING Y PARTÍCULAS
# ==============================================================================
def generate_parchment_surface(w, h, with_frame=True):
    surf = pygame.Surface((w, h))
    surf.fill(COL_PARCHMENT_BASE)

    tile_size = 72
    for gx in range(0, w, tile_size):
        pygame.draw.line(surf, COL_TILE_LINE, (gx, 0), (gx, h), 1)
    for gy in range(0, h, tile_size):
        pygame.draw.line(surf, COL_TILE_LINE, (0, gy), (w, gy), 1)

    dots = int((w * h) / 220)
    for _ in range(dots):
        x = random.randint(0, w - 1)
        y = random.randint(0, h - 1)
        r = random.randint(1, 3)
        col = COL_PARCHMENT_DARK if random.random() > 0.3 else (250, 244, 228)
        pygame.draw.circle(surf, col, (x, y), r)

    if with_frame:
        pygame.draw.rect(surf, COL_INK_BLACK, (14, 14, w - 28, h - 28), 3)
        pygame.draw.rect(surf, COL_INK_GRAY, (20, 20, w - 40, h - 40), 1)
    return surf

def line_intersects_walls(p1, p2, walls):
    for w in walls:
        if w.clipline(p1.x, p1.y, p2.x, p2.y):
            return True
    return False

def cast_ray(origin, angle, max_dist, walls):
    end_x = origin.x + math.cos(angle) * max_dist
    end_y = origin.y + math.sin(angle) * max_dist
    closest_pt = (end_x, end_y)
    min_d2 = max_dist * max_dist

    for w in walls:
        clipped = w.clipline(origin.x, origin.y, end_x, end_y)
        if clipped:
            cx, cy = clipped[0]
            d2 = (cx - origin.x) ** 2 + (cy - origin.y) ** 2
            if d2 < min_d2:
                min_d2 = d2
                closest_pt = (cx, cy)
    return closest_pt

def rot_pt(cx, cy, dx, dy, angle):
    ca = math.cos(angle)
    sa = math.sin(angle)
    return (cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)

class AmbientLeaf:
    def __init__(self, max_w=WORLD_W, max_h=WORLD_H):
        self.max_w = max_w
        self.max_h = max_h
        self.reset(random_x=True)

    def reset(self, random_x=False):
        self.x = random.uniform(40, self.max_w - 40) if random_x else random.uniform(-60, 40)
        self.y = random.uniform(40, self.max_h - 40)
        self.vx = random.uniform(22, 48)
        self.vy = random.uniform(-10, 16)
        self.phase = random.uniform(0, math.pi * 2)
        self.size = random.uniform(3, 6)
        self.is_red = random.random() < 0.25

    def update(self, dt):
        self.phase += dt * 2.5
        self.x += (self.vx + math.sin(self.phase) * 8) * dt
        self.y += (self.vy + math.cos(self.phase) * 10) * dt
        if self.x > self.max_w - 20 or self.y < 20 or self.y > self.max_h - 20:
            self.reset(random_x=False)

    def draw(self, surf):
        col = (*COL_VERMILION, 75) if self.is_red else (*COL_BAMBOO_GREEN, 65)
        s = pygame.Surface((16, 16), pygame.SRCALPHA)
        ang = math.sin(self.phase) * 0.8
        dx = math.cos(ang) * self.size
        dy = math.sin(ang) * self.size
        pygame.draw.line(s, col, (8 - dx, 8 - dy), (8 + dx, 8 + dy), 2)
        surf.blit(s, (self.x - 8, self.y - 8))

class InkParticle:
    def __init__(self, x, y, color, speed_range=(20, 110), size_range=(2, 7), life=0.7):
        self.x = x
        self.y = y
        angle = random.uniform(0, math.pi * 2)
        spd = random.uniform(*speed_range)
        self.vx = math.cos(angle) * spd
        self.vy = math.sin(angle) * spd
        self.color = color
        self.size = random.uniform(*size_range)
        self.max_life = life
        self.life = life

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vx *= 0.94
        self.vy *= 0.94
        self.life -= dt

    def draw(self, surf):
        if self.life <= 0:
            return
        alpha = int(255 * (self.life / self.max_life))
        r = max(1, int(self.size * (self.life / self.max_life)))
        s = pygame.Surface((r * 2 + 2, r * 2 + 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color[:3], alpha), (r + 1, r + 1), r)
        surf.blit(s, (self.x - r - 1, self.y - r - 1))

class SoundWave:
    def __init__(self, x, y, color=COL_VERMILION, max_r=155):
        self.x = x
        self.y = y
        self.color = color
        self.r = 12.0
        self.max_r = max_r
        self.alive = True

    def update(self, dt):
        self.r += 175.0 * dt
        if self.r >= self.max_r:
            self.alive = False

    def draw(self, surf):
        if not self.alive:
            return
        ratio = 1.0 - (self.r / self.max_r)
        alpha = int(195 * ratio)
        s = pygame.Surface((int(self.r * 2 + 4), int(self.r * 2 + 4)), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color[:3], alpha), (int(self.r + 2), int(self.r + 2)), int(self.r), 2)
        surf.blit(s, (self.x - self.r - 2, self.y - self.r - 2))

class ClawSlashEffect:
    def __init__(self, x, y, angle):
        self.x = x
        self.y = y
        self.angle = angle
        self.life = 0.22
        self.max_life = 0.22

    def update(self, dt):
        self.life -= dt

    def draw(self, surf):
        if self.life <= 0:
            return
        ratio = self.life / self.max_life
        alpha = int(240 * ratio)
        s = pygame.Surface((130, 130), pygame.SRCALPHA)
        cx, cy = 65, 65
        for offset in (-11, 0, 11):
            p1 = rot_pt(cx, cy, 8, offset - 18, self.angle)
            p2 = rot_pt(cx, cy, 38, offset, self.angle)
            p3 = rot_pt(cx, cy, 10, offset + 18, self.angle)
            pygame.draw.lines(s, (*COL_INK_BLACK, alpha), False, [p1, p2, p3], 4)
            pygame.draw.lines(s, (*COL_VERMILION_GLOW, alpha), False, [p1, p2, p3], 2)
        surf.blit(s, (self.x - 65, self.y - 65))

# ==============================================================================
# ELEMENTOS ARQUITECTÓNICOS Y DE ESCENARIO
# ==============================================================================
class KoiPond:
    def __init__(self, x, y, w, h):
        self.rect = pygame.Rect(x, y, w, h)
        self.phase = random.uniform(0, math.pi * 2)
        self.pads = [
            (random.randint(x + 16, max(x + 18, x + w - 16)), random.randint(y + 16, max(y + 18, y + h - 16)), random.randint(6, 10))
            for _ in range(max(2, (w * h) // 4500))
        ]

    def update(self, dt):
        self.phase += dt * 1.8

    def draw(self, surf):
        border = self.rect.inflate(8, 8)
        pygame.draw.rect(surf, (135, 126, 112), border, border_radius=12)
        pygame.draw.rect(surf, COL_INK_BLACK, border, 2, border_radius=12)

        pygame.draw.rect(surf, COL_WATER_JADE, self.rect, border_radius=9)
        inner = self.rect.inflate(-10, -10)
        if inner.width > 6 and inner.height > 6:
            pygame.draw.rect(surf, COL_WATER_DEEP, inner, border_radius=7)

        cx = self.rect.centerx + math.cos(self.phase) * max(4, (self.rect.width - 36) * 0.35)
        cy = self.rect.centery + math.sin(self.phase * 1.3) * max(4, (self.rect.height - 36) * 0.35)

        # Ondas suaves en el agua generadas por el pez Koi
        ripple_r = 10 + int((self.phase * 9) % 18)
        ripple_alpha = max(20, 125 - ripple_r * 4)
        rsurf = pygame.Surface((60, 60), pygame.SRCALPHA)
        pygame.draw.circle(rsurf, (220, 245, 240, ripple_alpha), (30, 30), ripple_r, 1)
        surf.blit(rsurf, (cx - 30, cy - 30))

        pygame.draw.ellipse(surf, COL_VERMILION_GLOW, (cx - 7, cy - 3, 14, 6))
        pygame.draw.circle(surf, (255, 245, 235), (int(cx + 3), int(cy)), 2)

        for px, py, pr in self.pads:
            pygame.draw.circle(surf, (62, 118, 68), (px, py), pr)
            pygame.draw.circle(surf, COL_INK_BLACK, (px, py), pr, 1)


class PalaceLantern:
    def __init__(self, x, y):
        self.pos = pygame.Vector2(x, y)
        self.phase = random.uniform(0, math.pi * 2)

    def update(self, dt, particles=None):
        self.phase += dt * 3.5
        if particles is not None and random.random() < 0.045:
            p = InkParticle(
                self.pos.x + random.uniform(-10, 10),
                self.pos.y + random.uniform(-10, 10),
                COL_GOLD, (4, 16), (1, 3), 0.75
            )
            p.vy = -abs(p.vy) - 10.0
            particles.append(p)

    def draw(self, surf):
        x, y = int(self.pos.x), int(self.pos.y)
        r = 46 + int(math.sin(self.phase) * 4)
        glow = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        pygame.draw.circle(glow, (*COL_GOLD, 32), (r, r), r)
        pygame.draw.circle(glow, (*COL_VERMILION, 24), (r, r), int(r * 0.6))
        surf.blit(glow, (x - r, y - r))

        pygame.draw.circle(surf, COL_VERMILION, (x, y), 6)
        pygame.draw.circle(surf, COL_GOLD, (x, y), 6, 1)


class BambooCover:
    def __init__(self, x, y, w, h):
        self.rect = pygame.Rect(x, y, w, h)
        self.sway_phase = random.uniform(0, math.pi * 2)
        self.rustle_timer = 0.0
        self.was_occupied = False

        # Base orgánica de suelo musgoso
        self.tufts = [
            (
                random.randint(x + 14, max(x + 16, x + w - 14)),
                random.randint(y + 14, max(y + 16, y + h - 14)),
                random.randint(18, 28)
            )
            for _ in range(max(6, (w * h) // 1600))
        ]

        # Tallos de bambú articulados con altura, inclinación y tono propio
        self.stalks = []
        count = max(10, (w * h) // 750)
        greens = [(48, 102, 54), (62, 122, 66), (78, 138, 76), (40, 86, 48)]
        for _ in range(count):
            sx = random.randint(x + 12, max(x + 14, x + w - 12))
            sy = random.randint(y + 16, max(y + 18, y + h - 10))
            height = random.randint(24, 42)
            lean = random.uniform(-0.22, 0.22)
            col = random.choice(greens)
            phase_off = random.uniform(0, math.pi * 2)
            self.stalks.append((sx, sy, height, lean, col, phase_off))

    def update(self, dt, entity, particles):
        self.sway_phase += dt * 2.4
        if self.rustle_timer > 0:
            self.rustle_timer = max(0.0, self.rustle_timer - dt)

        occupied = (not entity.is_tiger) and self.rect.collidepoint(entity.pos.x, entity.pos.y)
        if occupied != self.was_occupied:
            self.rustle_timer = 0.55
            for _ in range(7):
                particles.append(InkParticle(
                    entity.pos.x + random.uniform(-14, 14),
                    entity.pos.y + random.uniform(-14, 14),
                    COL_BAMBOO_GREEN, (18, 65), (2, 5), 0.65
                ))
        elif occupied and random.random() < 0.08:
            particles.append(InkParticle(
                entity.pos.x + random.uniform(-12, 12),
                entity.pos.y + random.uniform(-12, 12),
                (110, 175, 105), (8, 30), (2, 4), 0.55
            ))
        self.was_occupied = occupied

    def draw(self, surf):
        pad = 16
        s = pygame.Surface((self.rect.width + pad * 2, self.rect.height + pad * 2), pygame.SRCALPHA)
        ox, oy = self.rect.x - pad, self.rect.y - pad

        for tx, ty, tr in self.tufts:
            pygame.draw.circle(s, (38, 78, 42, 55), (tx - ox + 3, ty - oy + 4), tr)
            pygame.draw.circle(s, (*COL_BAMBOO_GREEN, 68), (tx - ox, ty - oy), tr)

        if self.was_occupied:
            pygame.draw.rect(
                s, (120, 210, 125, 130),
                (pad, pad, self.rect.width, self.rect.height), 2, border_radius=18
            )
        surf.blit(s, (ox, oy))

        rustle_amp = math.sin(self.rustle_timer * 38) * 5.0 if self.rustle_timer > 0 else 0.0
        for sx, sy, h, lean, col, p_off in self.stalks:
            wind = math.sin(self.sway_phase + p_off) * 3.2 + rustle_amp
            top_x = sx + math.sin(lean) * h + wind
            top_y = sy - math.cos(lean) * h

            pygame.draw.line(surf, COL_INK_BLACK, (sx, sy), (top_x, top_y), 5)
            pygame.draw.line(surf, col, (sx, sy), (top_x, top_y), 3)

            for frac in (0.35, 0.7):
                nx = sx + (top_x - sx) * frac
                ny = sy + (top_y - sy) * frac
                pygame.draw.line(surf, COL_INK_BLACK, (nx - 3, ny), (nx + 3, ny), 2)

            for side in (-1, 1):
                lx = top_x + side * (9 + wind * 0.4)
                ly = top_y + 4
                leaf_pts = [
                    (top_x, top_y),
                    (top_x + side * 5, top_y - 2),
                    (lx, ly),
                    (top_x + side * 4, top_y + 3),
                ]
                pygame.draw.polygon(surf, (88, 155, 84), leaf_pts)
                pygame.draw.polygon(surf, COL_INK_BLACK, leaf_pts, 1)


class ResonanceGong:
    def __init__(self, x, y):
        self.pos = pygame.Vector2(x, y)
        self.cooldown = 0.0
        self.ring_anim = 0.0

    def trigger(self, villagers, waves, particles, sound):
        if self.cooldown > 0:
            return False
        self.cooldown = 5.0
        self.ring_anim = 1.0
        sound.play("gong")
        waves.append(SoundWave(self.pos.x, self.pos.y, COL_GOLD, 310))
        for v in villagers:
            if v.state == 0 and v.immunity_timer <= 0 and self.pos.distance_to(v.pos) < 310:
                v.set_believer(14.5)
                for _ in range(14):
                    particles.append(InkParticle(v.pos.x, v.pos.y, COL_GOLD, (30, 120), (2, 6), 0.6))
        for _ in range(25):
            particles.append(InkParticle(self.pos.x, self.pos.y, COL_GOLD, (40, 160), (3, 7), 0.7))
        return True

    def update(self, dt, villagers, waves, particles, sound):
        if self.cooldown > 0:
            self.cooldown -= dt
        if self.ring_anim > 0:
            self.ring_anim = max(0.0, self.ring_anim - dt * 2.0)

        if self.cooldown <= 0:
            for v in villagers:
                if v.state == 2 and self.pos.distance_to(v.pos) < 36:
                    self.trigger(villagers, waves, particles, sound)
                    break

    def draw(self, surf):
        x, y = int(self.pos.x), int(self.pos.y)
        s = pygame.Surface((620, 620), pygame.SRCALPHA)
        pygame.draw.circle(s, (*COL_GOLD, 16), (310, 310), 305)
        pygame.draw.circle(s, (*COL_GOLD, 50), (310, 310), 305, 1)
        surf.blit(s, (x - 310, y - 310))

        shake = math.sin(self.ring_anim * 25) * 4 if self.ring_anim > 0 else 0
        pygame.draw.line(surf, COL_INK_BLACK, (x - 18, y + 16), (x - 13, y - 19), 3)
        pygame.draw.line(surf, COL_INK_BLACK, (x + 18, y + 16), (x + 13, y - 19), 3)
        pygame.draw.line(surf, COL_VERMILION, (x - 21, y - 19), (x + 21, y - 19), 4)
        col = COL_GOLD if self.cooldown <= 0 else COL_INK_LIGHT
        pygame.draw.circle(surf, col, (int(x + shake), y - 2), 14)
        pygame.draw.circle(surf, COL_INK_BLACK, (int(x + shake), y - 2), 14, 2)
        pygame.draw.circle(surf, COL_VERMILION if self.cooldown <= 0 else COL_INK_GRAY, (int(x + shake), y - 2), 4)


class IncenseBrazier:
    def __init__(self, x, y):
        self.pos = pygame.Vector2(x, y)
        self.phase = random.uniform(0, math.pi * 2)

    def update(self, dt, villagers, particles):
        self.phase += dt * 3.0
        if random.random() < 0.25:
            particles.append(InkParticle(
                self.pos.x + random.uniform(-12, 12),
                self.pos.y - 6,
                COL_INCENSE_TEAL, (10, 35), (2, 5), 0.9
            ))
        for v in villagers:
            if v.state == 2 and self.pos.distance_to(v.pos) < 145:
                v.belief_timer = min(v.max_belief, v.belief_timer + dt * 1.2)

    def draw(self, surf):
        x, y = int(self.pos.x), int(self.pos.y)
        r = 145 + int(math.sin(self.phase) * 4)
        s = pygame.Surface((310, 310), pygame.SRCALPHA)
        pygame.draw.circle(s, (*COL_INCENSE_TEAL, 26), (155, 155), r)
        pygame.draw.circle(s, (*COL_INCENSE_TEAL, 75), (155, 155), r, 1)
        surf.blit(s, (x - 155, y - 155))

        pygame.draw.circle(surf, COL_INK_BLACK, (x - 8, y + 8), 3)
        pygame.draw.circle(surf, COL_INK_BLACK, (x + 8, y + 8), 3)
        pygame.draw.circle(surf, COL_INK_BLACK, (x, y - 9), 3)
        pygame.draw.circle(surf, COL_INK_BLACK, (x, y), 12)
        pygame.draw.circle(surf, COL_INCENSE_TEAL, (x, y), 8)
        pygame.draw.circle(surf, (180, 245, 235), (x, y), 3)

# ==============================================================================
# ENTIDADES DEL JUEGO Y JEFE FINAL (EL EMPERADOR)
# ==============================================================================
class Villager:
    def __init__(self, x, y, waypoints=None, speed=62):
        self.pos = pygame.Vector2(x, y)
        self.waypoints = [pygame.Vector2(wx, wy) for wx, wy in (waypoints or [(x, y)])]
        self.wp_idx = 0
        self.speed = speed
        self.facing = pygame.Vector2(1, 0)
        self.state = 0
        self.belief_timer = 0.0
        self.max_belief = 14.5
        self.wave_cooldown = 0.0
        self.bob_phase = random.uniform(0, math.pi * 2)
        self.immunity_timer = 0.0

    def set_believer(self, duration=14.5):
        self.state = 2
        self.max_belief = duration
        self.belief_timer = duration

    def calm_down(self):
        self.state = 0
        self.belief_timer = 0.0
        self.immunity_timer = 2.8

    def update(self, dt, solid_rects):
        self.bob_phase += dt * 7.5
        if self.immunity_timer > 0:
            self.immunity_timer -= dt

        if self.state == 2:
            self.belief_timer -= dt
            self.wave_cooldown -= dt
            if self.belief_timer <= 0:
                self.state = 0

        if len(self.waypoints) > 1:
            target = self.waypoints[self.wp_idx]
            diff = target - self.pos
            if diff.length() < 6:
                self.wp_idx = (self.wp_idx + 1) % len(self.waypoints)
            else:
                self.facing = diff.normalize()
                move_spd = self.speed * (1.35 if self.state == 2 else 1.0)
                step = self.facing * move_spd * dt
                new_rect = pygame.Rect(self.pos.x + step.x - 12, self.pos.y + step.y - 12, 24, 24)
                if not any(new_rect.colliderect(w) for w in solid_rects):
                    self.pos += step

    def draw(self, surf):
        x, y = int(self.pos.x), int(self.pos.y)
        ang = math.atan2(self.facing.y, self.facing.x)
        bob = math.sin(self.bob_phase) * (2.8 if self.state == 2 else 1.1)
        arm_swing = math.sin(self.bob_phase) * 5.0

        if self.state == 2:
            pulse = 23 + math.sin(self.bob_phase * 2) * 4
            glow = pygame.Surface((68, 68), pygame.SRCALPHA)
            pygame.draw.circle(glow, (*COL_VERMILION, 68), (34, 34), int(pulse))
            surf.blit(glow, (x - 34, y - 34))

        pygame.draw.ellipse(surf, (190, 178, 150), (x - 14, y + 9, 28, 10))

        l_hand = rot_pt(x, y + bob, 4 + arm_swing, -14, ang)
        r_hand = rot_pt(x, y + bob, 4 - arm_swing, 14, ang)
        pygame.draw.circle(surf, (225, 195, 165), (int(l_hand[0]), int(l_hand[1])), 4)
        pygame.draw.circle(surf, COL_INK_BLACK, (int(l_hand[0]), int(l_hand[1])), 4, 1)
        pygame.draw.circle(surf, (225, 195, 165), (int(r_hand[0]), int(r_hand[1])), 4)
        pygame.draw.circle(surf, COL_INK_BLACK, (int(r_hand[0]), int(r_hand[1])), 4, 1)

        tunic_col = COL_VERMILION if self.state == 2 else (COL_GUARD_BLUE if self.immunity_timer > 0 else (105, 98, 88))
        shoulder_pts = [
            rot_pt(x, y + bob, -7, -14, ang),
            rot_pt(x, y + bob, 6, -13, ang),
            rot_pt(x, y + bob, 8, 0, ang),
            rot_pt(x, y + bob, 6, 13, ang),
            rot_pt(x, y + bob, -7, 14, ang),
            rot_pt(x, y + bob, -9, 0, ang),
        ]
        pygame.draw.polygon(surf, tunic_col, shoulder_pts)
        pygame.draw.polygon(surf, COL_INK_BLACK, shoulder_pts, 2)

        hat_col = (248, 224, 195) if self.state == 2 else (232, 214, 172)
        pygame.draw.circle(surf, hat_col, (x, int(y - 2 + bob)), 12)
        pygame.draw.circle(surf, COL_INK_BLACK, (x, int(y - 2 + bob)), 12, 2)
        tip = rot_pt(x, y - 2 + bob, 2, 0, ang)
        pygame.draw.circle(surf, tunic_col, (int(tip[0]), int(tip[1])), 3)

        if self.state == 2:
            bx, by = x, int(y - 29 + bob)
            pygame.draw.circle(surf, (255, 250, 240), (bx, by), 11)
            pygame.draw.circle(surf, COL_VERMILION, (bx, by), 11, 2)
            pygame.draw.polygon(surf, COL_VERMILION, [(bx - 7, by - 6), (bx - 4, by - 12), (bx - 1, by - 6)])
            pygame.draw.polygon(surf, COL_VERMILION, [(bx + 7, by - 6), (bx + 4, by - 12), (bx + 1, by - 6)])
            pygame.draw.line(surf, COL_INK_BLACK, (bx - 4, by - 1), (bx - 2, by + 1), 2)
            pygame.draw.line(surf, COL_INK_BLACK, (bx + 4, by - 1), (bx + 2, by + 1), 2)
            ratio = max(0.0, self.belief_timer / self.max_belief)
            pygame.draw.arc(surf, COL_VERMILION, (x - 20, y - 20, 40, 40), 0, ratio * 2 * math.pi, 3)


class Guard:
    def __init__(self, x, y, waypoints, speed=100, vision_dist=185, vision_angle=55):
        self.pos = pygame.Vector2(x, y)
        self.waypoints = [pygame.Vector2(wx, wy) for wx, wy in waypoints]
        self.wp_idx = 0
        self.speed = speed
        self.facing = pygame.Vector2(1, 0)
        self.vision_dist = vision_dist
        self.vision_angle = math.radians(vision_angle)
        self.alert_timer = 0.0
        self.stun_timer = 0.0
        self.scared = False
        self.scared_dir = pygame.Vector2(0, 0)
        self.alive = True
        self.walk_phase = random.uniform(0, math.pi * 2)

    def scare_away(self, tiger_pos):
        if not self.scared:
            self.scared = True
            diff = self.pos - tiger_pos
            self.scared_dir = diff.normalize() if diff.length() > 0 else pygame.Vector2(1, 0)
            self.facing = self.scared_dir
            return True
        return False

    def can_see_point(self, target_pos, sight_walls, is_hidden=False):
        if self.scared or self.stun_timer > 0 or not self.alive or is_hidden:
            return False
        to_target = target_pos - self.pos
        dist = to_target.length()
        if dist > self.vision_dist or dist < 1:
            return False
        dir_to_target = to_target / dist
        dot = max(-1.0, min(1.0, self.facing.dot(dir_to_target)))
        angle = math.acos(dot)
        if angle <= self.vision_angle * 0.5:
            if not line_intersects_walls(self.pos, target_pos, sight_walls):
                return True
        return False

    def update(self, dt, entity, solid_rects, sight_walls, bamboo_zones, sound):
        if not self.alive:
            return

        self.walk_phase += dt * (14.0 if (self.alert_timer > 0 or self.scared) else 8.0)

        if self.scared:
            self.pos += self.scared_dir * 300 * dt
            if self.pos.x < -80 or self.pos.x > WORLD_W + 80 or self.pos.y < -80 or self.pos.y > WORLD_H + 80:
                self.alive = False
            return

        if self.stun_timer > 0:
            self.stun_timer -= dt
            return

        is_hidden = any(b.rect.collidepoint(entity.pos.x, entity.pos.y) for b in bamboo_zones)

        if not entity.is_tiger and self.can_see_point(entity.pos, sight_walls, is_hidden):
            if self.alert_timer <= 0:
                sound.play("alert")
            self.alert_timer = 3.0

        if self.alert_timer > 0 and not entity.is_tiger and not is_hidden:
            self.alert_timer -= dt
            diff = entity.pos - self.pos
            if diff.length() > 0:
                self.facing = diff.normalize()
                step = self.facing * (self.speed * 1.45) * dt
                rx = pygame.Rect(self.pos.x + step.x - 13, self.pos.y - 13, 26, 26)
                if not any(rx.colliderect(w) for w in solid_rects):
                    self.pos.x += step.x
                ry = pygame.Rect(self.pos.x - 13, self.pos.y + step.y - 13, 26, 26)
                if not any(ry.colliderect(w) for w in solid_rects):
                    self.pos.y += step.y
            return

        self.alert_timer = 0.0
        if len(self.waypoints) > 1:
            target = self.waypoints[self.wp_idx]
            diff = target - self.pos
            if diff.length() < 6:
                self.wp_idx = (self.wp_idx + 1) % len(self.waypoints)
            else:
                self.facing = diff.normalize()
                self.pos += self.facing * self.speed * dt

    def draw(self, surf, sight_walls):
        if not self.alive:
            return
        x, y = int(self.pos.x), int(self.pos.y)
        ang = math.atan2(self.facing.y, self.facing.x)

        if not self.scared and self.stun_timer <= 0:
            r = int(self.vision_dist)
            cone_surf = pygame.Surface((r * 2 + 4, r * 2 + 4), pygame.SRCALPHA)
            half_a = self.vision_angle * 0.5
            pts = [(r + 2, r + 2)]
            steps = 22
            for i in range(steps + 1):
                ray_a = ang - half_a + (self.vision_angle * i / steps)
                wx, wy = cast_ray(self.pos, ray_a, self.vision_dist, sight_walls)
                pts.append((wx - x + r + 2, wy - y + r + 2))
            cone_col = (*COL_ALERT_ORANGE, 68) if self.alert_timer > 0 else (*COL_GUARD_BLUE, 42)
            pygame.draw.polygon(cone_surf, cone_col, pts)
            surf.blit(cone_surf, (x - r - 2, y - r - 2))
            pygame.draw.circle(surf, (*COL_GUARD_BLUE, 90), (x, y), 44, 1)

        pygame.draw.ellipse(surf, (182, 170, 142), (x - 16, y + 10, 32, 11))

        cape_wave = math.sin(self.walk_phase) * 3.5
        cape_pts = [
            rot_pt(x, y, -6, -12, ang),
            rot_pt(x, y, -18, -14 + cape_wave, ang),
            rot_pt(x, y, -21, 0 + cape_wave * 0.6, ang),
            rot_pt(x, y, -18, 14 + cape_wave, ang),
            rot_pt(x, y, -6, 12, ang),
        ]
        cape_col = COL_VERMILION if self.alert_timer > 0 else COL_GUARD_DARK
        pygame.draw.polygon(surf, cape_col, cape_pts)
        pygame.draw.polygon(surf, COL_INK_BLACK, cape_pts, 2)

        thrust = math.sin(self.walk_phase) * 2.5 if self.alert_timer > 0 else 0
        spear_back = rot_pt(x, y, -14 + thrust, 11, ang)
        spear_tip = rot_pt(x, y, 28 + thrust, 11, ang)
        spear_neck = rot_pt(x, y, 21 + thrust, 11, ang)
        pygame.draw.line(surf, (70, 45, 25), spear_back, spear_neck, 3)
        tassel_end = rot_pt(x, y, 18 + thrust, 15 + math.sin(self.walk_phase * 1.5) * 2, ang)
        pygame.draw.line(surf, COL_VERMILION, spear_neck, tassel_end, 3)
        blade_l = rot_pt(x, y, 21 + thrust, 8, ang)
        blade_r = rot_pt(x, y, 21 + thrust, 14, ang)
        pygame.draw.polygon(surf, (220, 225, 232), [spear_tip, blade_l, blade_r])
        pygame.draw.polygon(surf, COL_INK_BLACK, [spear_tip, blade_l, blade_r], 1)

        armor_col = COL_ALERT_ORANGE if self.alert_timer > 0 else COL_GUARD_BLUE
        for side in (-1, 1):
            pauldron = [
                rot_pt(x, y, -6, side * 9, ang),
                rot_pt(x, y, 6, side * 9, ang),
                rot_pt(x, y, 5, side * 17, ang),
                rot_pt(x, y, -7, side * 17, ang),
            ]
            pygame.draw.polygon(surf, COL_GUARD_DARK, pauldron)
            pygame.draw.polygon(surf, COL_GOLD, pauldron, 1)

        pygame.draw.circle(surf, armor_col, (x, y), 13)
        pygame.draw.circle(surf, COL_INK_BLACK, (x, y), 13, 2)

        pygame.draw.circle(surf, (42, 58, 76), (x, y - 2), 10)
        pygame.draw.circle(surf, COL_GOLD, (x, y - 2), 10, 2)
        crest = rot_pt(x, y - 2, 4, 0, ang)
        pygame.draw.circle(surf, COL_VERMILION if self.alert_timer > 0 else COL_GOLD, (int(crest[0]), int(crest[1])), 3)

        font = pygame.font.SysFont("georgia", 18, bold=True)
        if self.scared:
            surf.blit(font.render("!!", True, COL_VERMILION), (x - 6, y - 36))
        elif self.stun_timer > 0:
            surf.blit(font.render("?", True, COL_GOLD), (x - 5, y - 36))
        elif self.alert_timer > 0:
            surf.blit(font.render("!", True, COL_ALERT_ORANGE), (x - 4, y - 38))


class SkepticMagistrate:
    def __init__(self, x, y, waypoints, speed=58):
        self.pos = pygame.Vector2(x, y)
        self.waypoints = [pygame.Vector2(wx, wy) for wx, wy in waypoints]
        self.wp_idx = 0
        self.speed = speed
        self.facing = pygame.Vector2(1, 0)
        self.counter_charge = 0.0
        self.phase = random.uniform(0, math.pi * 2)

    def update(self, dt, villagers, is_tiger):
        self.phase += dt * 5.0
        if len(self.waypoints) > 1:
            target = self.waypoints[self.wp_idx]
            diff = target - self.pos
            if diff.length() < 6:
                self.wp_idx = (self.wp_idx + 1) % len(self.waypoints)
            else:
                self.facing = diff.normalize()
                self.pos += self.facing * self.speed * dt

        calm_near = [v for v in villagers if v.state == 0 and self.pos.distance_to(v.pos) < 170]
        if len(calm_near) >= 3 and not is_tiger:
            self.counter_charge = min(1.0, self.counter_charge + dt * 0.13)
        else:
            self.counter_charge = max(0.0, self.counter_charge - dt * 0.14)

    def draw(self, surf, villagers):
        x, y = int(self.pos.x), int(self.pos.y)
        ang = math.atan2(self.facing.y, self.facing.x)

        aura = pygame.Surface((340, 340), pygame.SRCALPHA)
        pygame.draw.circle(aura, (*COL_HUNTER_PURPLE, 24), (170, 170), 165)
        pygame.draw.circle(aura, (*COL_HUNTER_PURPLE, 75), (170, 170), 165, 1)
        surf.blit(aura, (x - 170, y - 170))

        calm_near = [v for v in villagers if v.state == 0 and self.pos.distance_to(v.pos) < 170]
        if len(calm_near) >= 2:
            for v in calm_near[:3]:
                pygame.draw.line(surf, COL_HUNTER_PURPLE, self.pos, v.pos, 2)

        pygame.draw.ellipse(surf, (182, 170, 142), (x - 17, y + 10, 34, 12))
        robe_pts = [
            rot_pt(x, y, -10, -16, ang),
            rot_pt(x, y, 8, -15, ang),
            rot_pt(x, y, 11, 0, ang),
            rot_pt(x, y, 8, 15, ang),
            rot_pt(x, y, -10, 16, ang),
        ]
        pygame.draw.polygon(surf, COL_HUNTER_PURPLE, robe_pts)
        pygame.draw.polygon(surf, COL_GOLD, robe_pts, 2)

        scr_a = rot_pt(x, y, 12, 8, ang)
        scr_b = rot_pt(x, y, 12, 18, ang)
        pygame.draw.line(surf, (250, 246, 232), scr_a, scr_b, 5)
        pygame.draw.line(surf, COL_INK_BLACK, scr_a, scr_b, 1)

        pygame.draw.circle(surf, COL_INK_BLACK, (x, y - 2), 10)
        wing_l = rot_pt(x, y - 2, -2, -16, ang)
        wing_r = rot_pt(x, y - 2, -2, 16, ang)
        pygame.draw.line(surf, COL_INK_BLACK, wing_l, wing_r, 4)
        pygame.draw.circle(surf, COL_GOLD, (x, y - 2), 3)

        if self.counter_charge > 0.02:
            bar_w = 48
            pygame.draw.rect(surf, COL_INK_BLACK, (x - bar_w // 2, y - 30, bar_w, 7))
            pygame.draw.rect(surf, COL_HUNTER_PURPLE, (x - bar_w // 2, y - 30, int(bar_w * self.counter_charge), 7))


class EmperorBoss:
    def __init__(self, x, y):
        self.pos = pygame.Vector2(x, y)
        self.facing = pygame.Vector2(0, 1)
        self.hp = 140
        self.max_hp = 140
        self.confused_timer = 0.0
        self.hurt_flash = 0.0
        self.attack_cooldown = 1.6
        self.dash_timer = 0.0
        self.dash_dir = pygame.Vector2(0, 0)
        self.walk_phase = 0.0
        self.shockwaves = []

    def confuse(self, duration=4.2):
        self.confused_timer = duration
        self.dash_timer = 0.0

    def take_damage(self, amount, knock_dir, particles, sound):
        self.hp = max(0, self.hp - amount)
        self.hurt_flash = 0.22
        sound.play("smash")
        self.pos += knock_dir * 26
        for _ in range(22):
            particles.append(InkParticle(self.pos.x, self.pos.y, COL_VERMILION, (40, 180), (3, 7), 0.65))
        for _ in range(10):
            particles.append(InkParticle(self.pos.x, self.pos.y, COL_GOLD, (30, 140), (2, 6), 0.55))

    def update(self, dt, cat, solid_rects, bamboo_zones, sound):
        self.walk_phase += dt * 7.0
        if self.hurt_flash > 0:
            self.hurt_flash = max(0.0, self.hurt_flash - dt)

        for sw in self.shockwaves:
            sw["r"] += 235.0 * dt
        self.shockwaves = [sw for sw in self.shockwaves if sw["r"] < sw["max_r"]]

        for sw in self.shockwaves:
            dist = self.pos.distance_to(cat.pos)
            if abs(dist - sw["r"]) < 14 and not cat.is_hidden:
                return "Fuiste alcanzado por la onda imperial del Emperador."

        if self.confused_timer > 0:
            self.confused_timer -= dt
            ang = math.atan2(self.facing.y, self.facing.x) + dt * 4.2
            self.facing = pygame.Vector2(math.cos(ang), math.sin(ang))
            return None

        is_hidden = any(b.rect.collidepoint(cat.pos.x, cat.pos.y) for b in bamboo_zones)
        to_cat = cat.pos - self.pos
        dist = to_cat.length()

        if self.dash_timer > 0:
            self.dash_timer -= dt
            step = self.dash_dir * 345.0 * dt
            rx = pygame.Rect(self.pos.x + step.x - 18, self.pos.y - 18, 36, 36)
            if not any(rx.colliderect(w) for w in solid_rects):
                self.pos.x += step.x
            ry = pygame.Rect(self.pos.x - 18, self.pos.y + step.y - 18, 36, 36)
            if not any(ry.colliderect(w) for w in solid_rects):
                self.pos.y += step.y

            if self.pos.distance_to(cat.pos) < 34:
                return "¡El Emperador te atravesó con su alabarda imperial!"
            return None

        if not is_hidden and dist > 0:
            self.facing = self.facing.lerp(to_cat.normalize(), min(1.0, dt * 6.0))
            if self.facing.length() > 0:
                self.facing = self.facing.normalize()
            spd = 132.0 if self.hp > self.max_hp * 0.5 else 154.0
            step = self.facing * spd * dt
            rx = pygame.Rect(self.pos.x + step.x - 18, self.pos.y - 18, 36, 36)
            if not any(rx.colliderect(w) for w in solid_rects):
                self.pos.x += step.x
            ry = pygame.Rect(self.pos.x - 18, self.pos.y + step.y - 18, 36, 36)
            if not any(ry.colliderect(w) for w in solid_rects):
                self.pos.y += step.y

            self.attack_cooldown -= dt
            if self.attack_cooldown <= 0:
                if dist < 240:
                    self.dash_timer = 0.42
                    self.dash_dir = to_cat.normalize()
                    self.facing = self.dash_dir
                    self.attack_cooldown = 2.1
                    sound.play("alert")
                else:
                    self.shockwaves.append({"r": 25.0, "max_r": 320.0})
                    self.attack_cooldown = 2.4
                    sound.play("gong")
        else:
            ang = math.atan2(self.facing.y, self.facing.x) + dt * 1.4
            self.facing = pygame.Vector2(math.cos(ang), math.sin(ang))

        if not is_hidden and self.pos.distance_to(cat.pos) < 30:
            return "¡Fuiste atrapado por el Emperador en el Salón del Trono!"
        return None

    def draw(self, surf):
        x, y = int(self.pos.x), int(self.pos.y)
        ang = math.atan2(self.facing.y, self.facing.x)

        for sw in self.shockwaves:
            r = int(sw["r"])
            alpha = int(210 * (1.0 - sw["r"] / sw["max_r"]))
            s = pygame.Surface((r * 2 + 6, r * 2 + 6), pygame.SRCALPHA)
            pygame.draw.circle(s, (*COL_GOLD, alpha), (r + 3, r + 3), r, 4)
            surf.blit(s, (x - r - 3, y - r - 3))

        aura = pygame.Surface((120, 120), pygame.SRCALPHA)
        aura_col = COL_INCENSE_TEAL if self.confused_timer > 0 else COL_GOLD
        pygame.draw.circle(aura, (*aura_col, 48), (60, 60), 54)
        surf.blit(aura, (x - 60, y - 60))

        pygame.draw.ellipse(surf, (175, 162, 132), (x - 22, y + 14, 44, 14))

        cape_wave = math.sin(self.walk_phase) * 4.5
        cape_pts = [
            rot_pt(x, y, -8, -18, ang),
            rot_pt(x, y, -26, -21 + cape_wave, ang),
            rot_pt(x, y, -30, 0 + cape_wave * 0.5, ang),
            rot_pt(x, y, -26, 21 + cape_wave, ang),
            rot_pt(x, y, -8, 18, ang),
        ]
        pygame.draw.polygon(surf, COL_VERMILION, cape_pts)
        pygame.draw.polygon(surf, COL_GOLD, cape_pts, 2)

        thrust = 10 if self.dash_timer > 0 else 0
        h_back = rot_pt(x, y, -18 + thrust, 15, ang)
        h_tip = rot_pt(x, y, 40 + thrust, 15, ang)
        h_neck = rot_pt(x, y, 28 + thrust, 15, ang)
        pygame.draw.line(surf, COL_INK_BLACK, h_back, h_neck, 4)
        crescent = [
            rot_pt(x, y, 26 + thrust, 9, ang),
            rot_pt(x, y, 33 + thrust, 22, ang),
            rot_pt(x, y, 40 + thrust, 15, ang),
        ]
        pygame.draw.polygon(surf, COL_GOLD, crescent)
        pygame.draw.polygon(surf, COL_INK_BLACK, crescent, 1)

        body_col = (255, 245, 225) if self.hurt_flash > 0 else COL_GOLD
        pygame.draw.circle(surf, body_col, (x, y), 18)
        pygame.draw.circle(surf, COL_INK_BLACK, (x, y), 18, 2)
        pygame.draw.circle(surf, COL_VERMILION, (x, y), 11, 2)

        pygame.draw.circle(surf, COL_INK_BLACK, (x, y - 3), 12)
        crown_l = rot_pt(x, y - 3, -2, -16, ang)
        crown_r = rot_pt(x, y - 3, -2, 16, ang)
        pygame.draw.line(surf, COL_GOLD, crown_l, crown_r, 4)
        pygame.draw.circle(surf, COL_GOLD, (x, y - 3), 4)

        if self.confused_timer > 0:
            orbit = pygame.time.get_ticks() * 0.008
            for i in range(3):
                sx = x + math.cos(orbit + i * 2.09) * 18
                sy = y - 28 + math.sin(orbit + i * 2.09) * 6
                pygame.draw.circle(surf, COL_INCENSE_TEAL, (int(sx), int(sy)), 4)
                pygame.draw.circle(surf, (255, 255, 255), (int(sx), int(sy)), 2)


class CatTigerEntity:
    def __init__(self, x, y):
        self.pos = pygame.Vector2(x, y)
        self.facing = pygame.Vector2(1, 0)
        self.is_tiger = False
        self.is_hidden = False
        self.transform_anim = 0.0
        self.speed_cat = 215.0
        self.speed_tiger = 290.0
        self.trail = []
        self.step_phase = 0.0
        self.roar_cooldown = 0.0
        self.claw_cooldown = 0.0
        self.meow_cooldown = 0.0

    def set_tiger_state(self, active):
        self.is_tiger = active

    def resolve_overlap(self, solid_rects, radius):
        for _ in range(4):
            moved = False
            player_rect = pygame.Rect(self.pos.x - radius, self.pos.y - radius, radius * 2, radius * 2)
            for w in solid_rects:
                if player_rect.colliderect(w):
                    overlap_left = player_rect.right - w.left
                    overlap_right = w.right - player_rect.left
                    overlap_top = player_rect.bottom - w.top
                    overlap_bottom = w.bottom - player_rect.top

                    min_x = overlap_left if overlap_left < overlap_right else -overlap_right
                    min_y = overlap_top if overlap_top < overlap_bottom else -overlap_bottom

                    if abs(min_x) < abs(min_y):
                        self.pos.x -= min_x
                    else:
                        self.pos.y -= min_y
                    player_rect = pygame.Rect(self.pos.x - radius, self.pos.y - radius, radius * 2, radius * 2)
                    moved = True
            if not moved:
                break

    def cat_claw_attack(self, target_pos, boss, slashes, particles, sound):
        if self.claw_cooldown > 0 or not boss:
            return False
        self.claw_cooldown = 0.42
        aim = target_pos - self.pos
        if aim.length() > 0:
            self.facing = aim.normalize()
        ang = math.atan2(self.facing.y, self.facing.x)
        slash_pos = self.pos + self.facing * 26
        slashes.append(ClawSlashEffect(slash_pos.x, slash_pos.y, ang))
        sound.play("claw")

        to_boss = boss.pos - self.pos
        dist = to_boss.length()
        if dist < 74:
            dir_b = to_boss.normalize() if dist > 0 else self.facing
            if self.facing.dot(dir_b) > 0.25 or dist < 38:
                dmg = 22 if (boss.confused_timer > 0 or boss.facing.dot(dir_b) > 0.35) else 14
                boss.take_damage(dmg, dir_b, particles, sound)
                return True
        return False

    def cat_meow_ability(self, boss, waves, particles, sound):
        if self.meow_cooldown > 0 or not boss:
            return False
        self.meow_cooldown = 3.2
        sound.play("meow")
        waves.append(SoundWave(self.pos.x, self.pos.y, COL_INCENSE_TEAL, 230))
        if self.pos.distance_to(boss.pos) < 235:
            boss.confuse(4.4)
            for _ in range(20):
                particles.append(InkParticle(boss.pos.x, boss.pos.y, COL_INCENSE_TEAL, (30, 120), (2, 6), 0.6))
        return True

    def roar_ability(self, villagers, guards, gongs, waves, particles, sound):
        if not self.is_tiger or self.roar_cooldown > 0:
            return False
        self.roar_cooldown = 3.5
        sound.play("roar")
        waves.append(SoundWave(self.pos.x, self.pos.y, COL_VERMILION_GLOW, 275))
        for g in guards:
            if g.alive and not g.scared and self.pos.distance_to(g.pos) < 275:
                g.stun_timer = 3.8
                g.alert_timer = 0.0
        for v in villagers:
            if v.state == 2 and self.pos.distance_to(v.pos) < 290:
                v.belief_timer = min(v.max_belief, v.belief_timer + 4.5)
        for gong in gongs:
            if self.pos.distance_to(gong.pos) < 275:
                gong.trigger(villagers, waves, particles, sound)
        for _ in range(30):
            particles.append(InkParticle(self.pos.x, self.pos.y, COL_VERMILION_GLOW, (60, 210), (3, 7), 0.7))
        return True

    def update(self, dt, keys, solid_rects, barricades, guards, bamboo_zones, particles, sound):
        bonus_whispers = 0
        if self.roar_cooldown > 0:
            self.roar_cooldown -= dt
        if self.claw_cooldown > 0:
            self.claw_cooldown -= dt
        if self.meow_cooldown > 0:
            self.meow_cooldown -= dt

        self.is_hidden = (not self.is_tiger) and any(b.rect.collidepoint(self.pos.x, self.pos.y) for b in bamboo_zones)

        target_anim = 1.0 if self.is_tiger else 0.0
        self.transform_anim += (target_anim - self.transform_anim) * min(1.0, dt * 10.0)

        radius = 19 if self.is_tiger else 11
        self.resolve_overlap(solid_rects, radius)

        move = pygame.Vector2(0, 0)
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            move.y -= 1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            move.y += 1
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            move.x -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            move.x += 1

        if move.length() > 0:
            move = move.normalize()
            self.facing = self.facing.lerp(move, min(1.0, dt * 16.0))
            if self.facing.length() > 0:
                self.facing = self.facing.normalize()
            self.step_phase += dt * 14.0
            spd = self.speed_tiger if self.is_tiger else self.speed_cat

            if self.is_tiger:
                reach_rect = pygame.Rect(
                    self.pos.x + move.x * 12 - 26,
                    self.pos.y + move.y * 12 - 26,
                    52, 52
                )
                for b in barricades:
                    if not b["broken"] and reach_rect.colliderect(b["rect"]):
                        b["broken"] = True
                        bonus_whispers += 1
                        sound.play("smash")
                        for _ in range(28):
                            particles.append(InkParticle(b["rect"].centerx, b["rect"].centery, COL_WALL, (40, 180), (3, 8), 0.8))

            new_x = self.pos.x + move.x * spd * dt
            rect_x = pygame.Rect(new_x - radius, self.pos.y - radius, radius * 2, radius * 2)
            blocked_x = any(rect_x.colliderect(w) for w in solid_rects)
            if not self.is_tiger and any(rect_x.colliderect(b["rect"]) for b in barricades if not b["broken"]):
                blocked_x = True
            if not blocked_x:
                self.pos.x = new_x

            new_y = self.pos.y + move.y * spd * dt
            rect_y = pygame.Rect(self.pos.x - radius, new_y - radius, radius * 2, radius * 2)
            blocked_y = any(rect_y.colliderect(w) for w in solid_rects)
            if not self.is_tiger and any(rect_y.colliderect(b["rect"]) for b in barricades if not b["broken"]):
                blocked_y = True
            if not blocked_y:
                self.pos.y = new_y

            if self.is_tiger and random.random() < 0.65:
                self.trail.append([self.pos.x, self.pos.y, 0.35])
        else:
            self.step_phase += dt * 2.5

        if self.is_tiger:
            tiger_rect = pygame.Rect(self.pos.x - 28, self.pos.y - 28, 56, 56)
            for b in barricades:
                if not b["broken"] and tiger_rect.colliderect(b["rect"]):
                    b["broken"] = True
                    bonus_whispers += 1
                    sound.play("smash")
                    for _ in range(28):
                        particles.append(InkParticle(b["rect"].centerx, b["rect"].centery, COL_WALL, (40, 180), (3, 8), 0.8))

            for g in guards:
                if g.alive and not g.scared and self.pos.distance_to(g.pos) < 82:
                    if g.scare_away(self.pos):
                        bonus_whispers += 1
                        sound.play("roar")

        for tr in self.trail:
            tr[2] -= dt
        self.trail = [tr for tr in self.trail if tr[2] > 0]
        return bonus_whispers

    def draw(self, surf):
        for tx, ty, life in self.trail:
            r = int(20 * (life / 0.35))
            s = pygame.Surface((r * 2 + 2, r * 2 + 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*COL_VERMILION, int(110 * (life / 0.35))), (r + 1, r + 1), r)
            surf.blit(s, (tx - r - 1, ty - r - 1))

        x, y = int(self.pos.x), int(self.pos.y)
        ang = math.atan2(self.facing.y, self.facing.x)
        t = self.transform_anim
        scale = 1.0 + t * 1.10

        if t > 0.2:
            aura_r = int(28 * scale)
            s = pygame.Surface((aura_r * 2, aura_r * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*COL_VERMILION, int(72 * t)), (aura_r, aura_r), aura_r)
            surf.blit(s, (x - aura_r, y - aura_r))

        if self.is_hidden:
            fur_col = COL_BAMBOO_GREEN
            accent_col = (145, 210, 145)
        else:
            fur_col = (
                int(105 * (1 - t) + COL_INK_BLACK[0] * t),
                int(100 * (1 - t) + COL_INK_BLACK[1] * t),
                int(96 * (1 - t) + COL_INK_BLACK[2] * t),
            )
            accent_col = COL_VERMILION if t > 0.35 else (165, 158, 148)

        pygame.draw.ellipse(surf, (175, 162, 132), (x - int(15 * scale), y + int(7 * scale), int(30 * scale), int(11 * scale)))

        wag1 = math.sin(self.step_phase) * (6 * scale)
        wag2 = math.cos(self.step_phase) * (9 * scale)
        tail_pts = [
            rot_pt(x, y, -11 * scale, 0, ang),
            rot_pt(x, y, -19 * scale, wag1 * 0.6, ang),
            rot_pt(x, y, -27 * scale, wag2, ang),
        ]
        pygame.draw.lines(surf, fur_col, False, tail_pts, max(3, int(4 * scale)))
        if t > 0.4:
            pygame.draw.circle(surf, COL_VERMILION, (int(tail_pts[-1][0]), int(tail_pts[-1][1])), max(2, int(3 * scale)))

        stride = math.sin(self.step_phase) * (5.5 * scale)
        paws = [
            (8 * scale + stride, -9 * scale),
            (8 * scale - stride, 9 * scale),
            (-8 * scale - stride, -9 * scale),
            (-8 * scale + stride, 9 * scale),
        ]
        for px, py in paws:
            pt = rot_pt(x, y, px, py, ang)
            pygame.draw.circle(surf, fur_col, (int(pt[0]), int(pt[1])), max(3, int(4 * scale)))
            if t > 0.5:
                pygame.draw.circle(surf, COL_VERMILION_GLOW, (int(pt[0]), int(pt[1])), max(1, int(2 * scale)))

        body_pts = [
            rot_pt(x, y, -13 * scale, -6 * scale, ang),
            rot_pt(x, y, 2 * scale, -8 * scale, ang),
            rot_pt(x, y, 10 * scale, -6 * scale, ang),
            rot_pt(x, y, 10 * scale, 6 * scale, ang),
            rot_pt(x, y, 2 * scale, 8 * scale, ang),
            rot_pt(x, y, -13 * scale, 6 * scale, ang),
        ]
        pygame.draw.polygon(surf, fur_col, body_pts)

        if t > 0.25:
            sw = max(2, int(2.5 * t))
            for bx in (-6, -1, 4):
                s1 = rot_pt(x, y, bx * scale, -7 * scale, ang)
                s2 = rot_pt(x, y, bx * scale, -2 * scale, ang)
                s3 = rot_pt(x, y, bx * scale, 2 * scale, ang)
                s4 = rot_pt(x, y, bx * scale, 7 * scale, ang)
                pygame.draw.line(surf, COL_VERMILION, s1, s2, sw)
                pygame.draw.line(surf, COL_VERMILION, s3, s4, sw)

        head_c = rot_pt(x, y, 11 * scale, 0, ang)
        head_r = int(8.5 * scale)
        pygame.draw.circle(surf, fur_col, (int(head_c[0]), int(head_c[1])), head_r)

        for side in (-1, 1):
            ear = [
                rot_pt(x, y, 8 * scale, side * 5 * scale, ang),
                rot_pt(x, y, 5 * scale, side * 12 * scale, ang),
                rot_pt(x, y, 13 * scale, side * 8 * scale, ang),
            ]
            pygame.draw.polygon(surf, fur_col, ear)
            eye = rot_pt(x, y, 14 * scale, side * 3.5 * scale, ang)
            eye_col = COL_GOLD if t < 0.5 else COL_VERMILION_GLOW
            pygame.draw.circle(surf, eye_col, (int(eye[0]), int(eye[1])), max(2, int(2.4 * scale)))
            w_start = rot_pt(x, y, 16 * scale, side * 4 * scale, ang)
            w_end1 = rot_pt(x, y, 18 * scale, side * 12 * scale, ang)
            w_end2 = rot_pt(x, y, 14 * scale, side * 12 * scale, ang)
            pygame.draw.line(surf, accent_col, w_start, w_end1, 1)
            pygame.draw.line(surf, accent_col, w_start, w_end2, 1)

# ==============================================================================
# DISEÑO DE LOS 11 ACTOS (ACTOS I-X CON RUMORES + ACTO XI DUELO FINAL)
# ==============================================================================
def get_outer_walls():
    return [
        pygame.Rect(24, 24, WORLD_W - 48, 22),
        pygame.Rect(24, WORLD_H - 46, WORLD_W - 48, 22),
        pygame.Rect(24, 24, 22, WORLD_H - 48),
        pygame.Rect(WORLD_W - 46, 24, 22, WORLD_H - 48),
    ]

def load_level(idx):
    base_walls = get_outer_walls()

    if idx == 0:
        return {
            "title": "Acto I: El Gran Mercado de los Puestos",
            "subtitle": "Explora las plazas norte y sur. Convence a 3 mercaderes para derribar la puerta oriental.",
            "player_start": (140, 680),
            "goal": pygame.Rect(2020, 615, 115, 130),
            "whispers_max": 7,
            "walls": base_walls + [
                pygame.Rect(380, 220, 240, 24),
                pygame.Rect(380, 220, 24, 210),
                pygame.Rect(380, 1116, 240, 24),
                pygame.Rect(380, 930, 24, 210),
                pygame.Rect(980, 46, 24, 380),
                pygame.Rect(980, 934, 24, 380),
                pygame.Rect(1480, 46, 24, 480),
                pygame.Rect(1480, 834, 24, 480),
            ],
            "ponds": [
                KoiPond(720, 560, 220, 240),
                KoiPond(1180, 210, 180, 160),
                KoiPond(1180, 990, 180, 160),
            ],
            "barricades": [
                {"rect": pygame.Rect(1480, 526, 24, 308), "broken": False}
            ],
            "villagers": [
                Villager(520, 135, [(240, 135), (840, 135)], 58),
                Villager(520, 1225, [(240, 1225), (840, 1225)], 58),
                Villager(620, 420, [(500, 420), (860, 420)], 56),
                Villager(620, 940, [(500, 940), (860, 940)], 56),
                Villager(1260, 520, [(1120, 520), (1400, 520)], 58),
                Villager(1260, 840, [(1120, 840), (1400, 840)], 58),
                Villager(1750, 420, [(1600, 420), (1920, 420)], 60),
            ],
            "guards": [
                Guard(650, 320, [(450, 320), (920, 320)], 92, 185, 54),
                Guard(920, 1040, [(920, 1040), (450, 1040)], 92, 185, 54),
                Guard(1260, 680, [(1060, 680), (1420, 680)], 96, 185, 54),
                Guard(1750, 900, [(1580, 900), (1940, 900)], 96, 185, 54),
                Guard(1260, 440, [(1080, 440), (1420, 440)], 94, 180, 54),
                Guard(1750, 340, [(1580, 340), (1940, 340)], 95, 180, 54),
            ],
            "magistrates": [],
            "gongs": [],
            "braziers": [],
            "bamboo": [
                BambooCover(450, 610, 130, 140),
                BambooCover(1060, 610, 120, 140),
            ],
            "lanterns": [
                PalaceLantern(380, 220), PalaceLantern(380, 1140),
                PalaceLantern(1480, 526), PalaceLantern(1480, 834),
            ]
        }

    elif idx == 1:
        return {
            "title": "Acto II: Los Puentes de Bambú",
            "subtitle": "Atraviesa los tres canales imperiales ocultándote en los bosques de bambú.",
            "player_start": (140, 680),
            "goal": pygame.Rect(2030, 615, 110, 130),
            "whispers_max": 8,
            "walls": base_walls + [
                pygame.Rect(680, 380, 24, 190),
                pygame.Rect(680, 790, 24, 190),
                pygame.Rect(1420, 380, 24, 190),
                pygame.Rect(1420, 790, 24, 190),
            ],
            "ponds": [
                KoiPond(600, 60, 180, 300),
                KoiPond(600, 1000, 180, 300),
                KoiPond(1340, 60, 180, 300),
                KoiPond(1340, 1000, 180, 300),
                KoiPond(980, 580, 160, 200),
            ],
            "barricades": [
                {"rect": pygame.Rect(1420, 570, 24, 220), "broken": False}
            ],
            "villagers": [
                Villager(340, 260, [(140, 260), (520, 260)], 60),
                Villager(340, 1100, [(140, 1100), (520, 1100)], 60),
                Villager(1060, 260, [(840, 260), (1260, 260)], 62),
                Villager(1060, 1100, [(840, 1100), (1260, 1100)], 62),
                Villager(860, 680, [(750, 680), (930, 680)], 58),
                Villager(1240, 680, [(1180, 680), (1360, 680)], 58),
                Villager(1750, 340, [(1580, 340), (1940, 340)], 62),
                Villager(1750, 1020, [(1580, 1020), (1940, 1020)], 62),
            ],
            "guards": [
                Guard(440, 680, [(220, 680), (620, 680)], 98, 185, 55),
                Guard(850, 420, [(850, 380), (1270, 380), (1270, 980), (850, 980)], 104, 185, 55),
                Guard(1270, 980, [(1270, 980), (850, 980), (850, 380), (1270, 380)], 104, 185, 55),
                Guard(1750, 680, [(1540, 680), (1960, 680)], 102, 185, 55),
                Guard(360, 360, [(180, 360), (540, 360)], 98, 180, 55),
                Guard(1750, 940, [(1560, 940), (1940, 940)], 100, 180, 55),
            ],
            "magistrates": [],
            "gongs": [],
            "braziers": [],
            "bamboo": [
                BambooCover(280, 600, 130, 160),
                BambooCover(860, 440, 130, 110),
                BambooCover(860, 810, 130, 110),
                BambooCover(1600, 600, 130, 160),
            ],
            "lanterns": [
                PalaceLantern(680, 570), PalaceLantern(680, 790),
                PalaceLantern(1420, 570), PalaceLantern(1420, 790),
            ]
        }

    elif idx == 2:
        return {
            "title": "Acto III: El Claustro en Espiral",
            "subtitle": "Un laberinto concéntrico gigante. Derriba barricadas como Tigre para ganar +1 Susurro.",
            "player_start": (150, 170),
            "goal": pygame.Rect(1030, 625, 140, 110),
            "whispers_max": 8,
            "walls": base_walls + [
                pygame.Rect(300, 310, 1560, 24),
                pygame.Rect(1836, 310, 24, 740),
                pygame.Rect(300, 1026, 1300, 24),
                pygame.Rect(300, 540, 24, 510),
                pygame.Rect(560, 540, 1020, 24),
                pygame.Rect(560, 540, 24, 280),
                pygame.Rect(1556, 540, 24, 280),
            ],
            "ponds": [
                KoiPond(1320, 105, 180, 140),
                KoiPond(680, 1110, 180, 140),
            ],
            "barricades": [
                {"rect": pygame.Rect(1600, 1026, 236, 24), "broken": False},
                {"rect": pygame.Rect(584, 796, 972, 24), "broken": False},
            ],
            "villagers": [
                Villager(650, 175, [(360, 175), (1180, 175)], 64),
                Villager(1650, 175, [(1540, 175), (2020, 175)], 64),
                Villager(2020, 680, [(2020, 360), (2020, 1020)], 64),
                Villager(1280, 1180, [(920, 1180), (1740, 1180)], 64),
                Villager(175, 750, [(175, 420), (175, 1120)], 62),
                Villager(1050, 425, [(650, 425), (1480, 425)], 62),
                Villager(1050, 910, [(650, 910), (1480, 910)], 62),
            ],
            "guards": [
                Guard(920, 175, [(340, 175), (1950, 175)], 112, 190, 56),
                Guard(2020, 740, [(2020, 260), (2020, 1140)], 112, 190, 56),
                Guard(1050, 1180, [(340, 1180), (1850, 1180)], 112, 190, 56),
                Guard(1050, 425, [(420, 425), (1680, 425)], 108, 185, 55),
                Guard(175, 820, [(175, 420), (175, 1160)], 108, 185, 55),
                Guard(1050, 910, [(420, 910), (1680, 910)], 110, 185, 55),
            ],
            "magistrates": [],
            "gongs": [],
            "braziers": [],
            "bamboo": [
                BambooCover(380, 380, 140, 120),
                BambooCover(1640, 380, 140, 120),
                BambooCover(380, 860, 140, 120),
            ],
            "lanterns": [
                PalaceLantern(300, 310), PalaceLantern(1860, 310),
                PalaceLantern(300, 1050), PalaceLantern(560, 540), PalaceLantern(1580, 540),
            ]
        }

    elif idx == 3:
        return {
            "title": "Acto IV: El Anfiteatro de los Tambores",
            "subtitle": "Dos grandes Gongs dominan el anfiteatro. Úsalos para propagar el rumor por todo el patio.",
            "player_start": (160, 1160),
            "goal": pygame.Rect(2010, 110, 125, 125),
            "whispers_max": 8,
            "walls": base_walls + [
                pygame.Rect(680, 360, 260, 24),
                pygame.Rect(680, 360, 24, 180),
                pygame.Rect(1260, 360, 260, 24),
                pygame.Rect(1496, 360, 24, 180),
                pygame.Rect(680, 976, 260, 24),
                pygame.Rect(680, 820, 24, 180),
                pygame.Rect(1260, 976, 260, 24),
                pygame.Rect(1496, 820, 24, 180),
                pygame.Rect(1780, 46, 24, 340),
            ],
            "ponds": [
                KoiPond(220, 220, 210, 190),
                KoiPond(1780, 960, 220, 190),
            ],
            "barricades": [
                {"rect": pygame.Rect(1804, 362, 350, 24), "broken": False},
            ],
            "villagers": [
                Villager(360, 760, [(200, 760), (520, 760)], 62),
                Villager(830, 490, [(750, 490), (960, 490)], 60),
                Villager(1370, 490, [(1240, 490), (1450, 490)], 60),
                Villager(830, 870, [(750, 870), (960, 870)], 60),
                Villager(1370, 870, [(1240, 870), (1450, 870)], 60),
                Villager(1100, 210, [(840, 210), (1360, 210)], 64),
                Villager(1100, 1150, [(840, 1150), (1360, 1150)], 64),
                Villager(1920, 680, [(1720, 680), (2080, 680)], 62),
            ],
            "guards": [
                Guard(1100, 420, [(780, 420), (1420, 420)], 112, 190, 56),
                Guard(1100, 940, [(1420, 940), (780, 940)], 112, 190, 56),
                Guard(560, 680, [(560, 320), (560, 1040)], 108, 190, 55),
                Guard(1640, 680, [(1640, 320), (1640, 1040)], 112, 190, 55),
                Guard(1100, 220, [(760, 220), (1440, 220)], 110, 185, 56),
                Guard(1950, 560, [(1740, 560), (2100, 560)], 114, 185, 56),
            ],
            "magistrates": [],
            "gongs": [
                ResonanceGong(920, 680),
                ResonanceGong(1280, 680),
            ],
            "braziers": [],
            "bamboo": [
                BambooCover(240, 900, 150, 130),
                BambooCover(1030, 620, 140, 120),
            ],
            "lanterns": [
                PalaceLantern(680, 360), PalaceLantern(1520, 360),
                PalaceLantern(680, 1000), PalaceLantern(1520, 1000),
            ]
        }

    elif idx == 4:
        return {
            "title": "Acto V: La Gran Sala de Audiencias",
            "subtitle": "Flanquea por las galerías laterales antes de que los Magistrados invoquen al Cazador.",
            "player_start": (1100, 1210),
            "goal": pygame.Rect(1020, 80, 160, 110),
            "whispers_max": 9,
            "walls": base_walls + [
                pygame.Rect(520, 310, 24, 280),
                pygame.Rect(520, 770, 24, 280),
                pygame.Rect(1656, 310, 24, 280),
                pygame.Rect(1656, 770, 24, 280),
                pygame.Rect(520, 310, 410, 24),
                pygame.Rect(1270, 310, 410, 24),
            ],
            "ponds": [
                KoiPond(200, 580, 180, 200),
                KoiPond(1820, 580, 180, 200),
            ],
            "barricades": [
                {"rect": pygame.Rect(930, 310, 340, 24), "broken": False},
                {"rect": pygame.Rect(520, 590, 24, 180), "broken": False},
                {"rect": pygame.Rect(1656, 590, 24, 180), "broken": False},
            ],
            "villagers": [
                Villager(300, 340, [(140, 340), (440, 340)], 64),
                Villager(300, 1020, [(140, 1020), (440, 1020)], 64),
                Villager(1900, 340, [(1760, 340), (2060, 340)], 64),
                Villager(1900, 1020, [(1760, 1020), (2060, 1020)], 64),
                Villager(820, 520, [(640, 520), (1020, 520)], 62),
                Villager(1380, 520, [(1180, 520), (1560, 520)], 62),
                Villager(1100, 820, [(740, 820), (1460, 820)], 62),
            ],
            "guards": [
                Guard(1100, 980, [(620, 980), (1580, 980)], 116, 190, 56),
                Guard(1100, 420, [(620, 420), (1580, 420)], 116, 190, 56),
                Guard(450, 680, [(450, 200), (450, 1140)], 110, 185, 55),
                Guard(1750, 680, [(1750, 1140), (1750, 200)], 110, 185, 55),
                Guard(280, 430, [(140, 430), (430, 430)], 112, 185, 55),
                Guard(1920, 430, [(1770, 430), (2060, 430)], 112, 185, 55),
            ],
            "magistrates": [
                SkepticMagistrate(860, 660, [(640, 660), (1040, 660)], 58),
                SkepticMagistrate(1340, 660, [(1560, 660), (1160, 660)], 58),
            ],
            "gongs": [],
            "braziers": [],
            "bamboo": [
                BambooCover(720, 1100, 140, 120),
                BambooCover(1340, 1100, 140, 120),
            ],
            "lanterns": [
                PalaceLantern(520, 310), PalaceLantern(1680, 310),
                PalaceLantern(930, 310), PalaceLantern(1270, 310),
            ]
        }

    elif idx == 5:
        return {
            "title": "Acto VI: El Laberinto de Incienso",
            "subtitle": "Las terrazas de incienso mantienen vivo el rumor a través de los muros.",
            "player_start": (160, 180),
            "goal": pygame.Rect(2010, 1140, 120, 135),
            "whispers_max": 10,
            "walls": base_walls + [
                pygame.Rect(460, 46, 24, 820),
                pygame.Rect(900, 490, 24, 824),
                pygame.Rect(1340, 46, 24, 820),
                pygame.Rect(1760, 490, 24, 540),
            ],
            "ponds": [
                KoiPond(580, 160, 200, 160),
                KoiPond(1020, 1040, 200, 160),
            ],
            "barricades": [
                {"rect": pygame.Rect(460, 866, 24, 448), "broken": False},
                {"rect": pygame.Rect(1340, 866, 24, 448), "broken": False},
                {"rect": pygame.Rect(1760, 1030, 24, 284), "broken": False},
            ],
            "villagers": [
                Villager(260, 560, [(140, 560), (380, 560)], 58),
                Villager(260, 1060, [(140, 1060), (380, 1060)], 60),
                Villager(680, 580, [(540, 580), (820, 580)], 60),
                Villager(680, 1060, [(540, 1060), (820, 1060)], 62),
                Villager(1120, 300, [(980, 300), (1260, 300)], 60),
                Villager(1120, 760, [(980, 760), (1260, 760)], 62),
                Villager(1550, 340, [(1420, 340), (1680, 340)], 62),
                Villager(1960, 340, [(1840, 340), (2090, 340)], 64),
            ],
            "guards": [
                Guard(680, 800, [(530, 800), (830, 800)], 114, 185, 56),
                Guard(1120, 520, [(970, 520), (1270, 520)], 116, 185, 56),
                Guard(1550, 720, [(1410, 720), (1690, 720)], 118, 190, 56),
                Guard(1960, 700, [(1830, 700), (2100, 700)], 118, 190, 56),
                Guard(260, 960, [(130, 960), (390, 960)], 112, 185, 56),
                Guard(1960, 940, [(1830, 940), (2100, 940)], 118, 190, 56),
            ],
            "magistrates": [
                SkepticMagistrate(1550, 1080, [(1410, 1080), (1690, 1080)], 56)
            ],
            "gongs": [],
            "braziers": [
                IncenseBrazier(260, 560),
                IncenseBrazier(680, 580),
                IncenseBrazier(1120, 300),
                IncenseBrazier(1550, 340),
            ],
            "bamboo": [
                BambooCover(180, 760, 150, 140),
            ],
            "lanterns": [
                PalaceLantern(460, 866), PalaceLantern(900, 490),
                PalaceLantern(1340, 866), PalaceLantern(1760, 490),
            ]
        }

    elif idx == 6:
        return {
            "title": "Acto VII: La Encrucijada de los Cuatro Patios",
            "subtitle": "Cuatro extensos patios alrededor del pabellón central. Sincroniza los dos Gongs.",
            "player_start": (150, 680),
            "goal": pygame.Rect(2020, 610, 120, 140),
            "whispers_max": 10,
            "walls": base_walls + [
                pygame.Rect(740, 46, 24, 460),
                pygame.Rect(740, 854, 24, 460),
                pygame.Rect(1440, 46, 24, 460),
                pygame.Rect(1440, 854, 24, 460),
                pygame.Rect(940, 530, 320, 24),
                pygame.Rect(940, 806, 320, 24),
            ],
            "ponds": [
                KoiPond(280, 200, 220, 180),
                KoiPond(280, 980, 220, 180),
                KoiPond(1700, 200, 220, 180),
                KoiPond(1700, 980, 220, 180),
            ],
            "barricades": [
                {"rect": pygame.Rect(1440, 506, 24, 348), "broken": False},
            ],
            "villagers": [
                Villager(620, 280, [(580, 160), (580, 440)], 64),
                Villager(620, 1080, [(580, 920), (580, 1200)], 64),
                Villager(1100, 260, [(840, 260), (1360, 260)], 66),
                Villager(1100, 1100, [(840, 1100), (1360, 1100)], 66),
                Villager(1100, 680, [(980, 680), (1220, 680)], 60),
                Villager(1580, 300, [(1530, 160), (1530, 440)], 64),
                Villager(1580, 1060, [(1530, 920), (1530, 1200)], 64),
            ],
            "guards": [
                Guard(440, 680, [(200, 680), (680, 680)], 114, 195, 58),
                Guard(850, 420, [(850, 390), (1350, 390), (1350, 970), (850, 970)], 120, 195, 58),
                Guard(1350, 970, [(1350, 970), (850, 970), (850, 390), (1350, 390)], 120, 195, 58),
                Guard(1780, 680, [(1560, 680), (2000, 680)], 118, 195, 58),
                Guard(1100, 330, [(840, 330), (1360, 330)], 116, 190, 58),
                Guard(1100, 1030, [(1360, 1030), (840, 1030)], 116, 190, 58),
            ],
            "magistrates": [],
            "gongs": [
                ResonanceGong(1100, 260),
                ResonanceGong(1100, 1100),
            ],
            "braziers": [],
            "bamboo": [
                BambooCover(320, 600, 150, 160),
                BambooCover(1020, 610, 160, 140),
            ],
            "lanterns": [
                PalaceLantern(740, 506), PalaceLantern(740, 854),
                PalaceLantern(1440, 506), PalaceLantern(1440, 854),
            ]
        }

    elif idx == 7:
        return {
            "title": "Acto VIII: El Gran Cuartel de los Lanceros",
            "subtitle": "Plaza de armas custodiada por patrullas rápidas. Usa el Rugido [ESPACIO] para abrir brecha.",
            "player_start": (1100, 1210),
            "goal": pygame.Rect(1020, 80, 160, 105),
            "whispers_max": 11,
            "walls": base_walls + [
                pygame.Rect(520, 260, 24, 310),
                pygame.Rect(520, 790, 24, 310),
                pygame.Rect(1656, 260, 24, 310),
                pygame.Rect(1656, 790, 24, 310),
                pygame.Rect(780, 480, 640, 24),
                pygame.Rect(780, 860, 220, 24),
                pygame.Rect(1200, 860, 220, 24),
            ],
            "ponds": [
                KoiPond(190, 590, 190, 180),
                KoiPond(1820, 590, 190, 180),
            ],
            "barricades": [
                {"rect": pygame.Rect(544, 480, 236, 24), "broken": False},
                {"rect": pygame.Rect(1420, 480, 236, 24), "broken": False},
                {"rect": pygame.Rect(1000, 860, 200, 24), "broken": False},
            ],
            "villagers": [
                Villager(300, 320, [(140, 320), (450, 320)], 66),
                Villager(300, 1040, [(140, 1040), (450, 1040)], 66),
                Villager(1900, 320, [(1750, 320), (2060, 320)], 66),
                Villager(1900, 1040, [(1750, 1040), (2060, 1040)], 66),
                Villager(840, 670, [(620, 670), (1040, 670)], 64),
                Villager(1360, 670, [(1160, 670), (1580, 670)], 64),
                Villager(1100, 340, [(660, 340), (1540, 340)], 66),
            ],
            "guards": [
                Guard(440, 680, [(440, 200), (440, 1140)], 118, 190, 58),
                Guard(1760, 680, [(1760, 1140), (1760, 200)], 118, 190, 58),
                Guard(720, 1020, [(620, 1020), (1580, 1020)], 122, 195, 58),
                Guard(1480, 260, [(1580, 260), (620, 260)], 124, 195, 58),
                Guard(780, 670, [(600, 670), (1000, 670)], 120, 190, 58),
                Guard(1420, 670, [(1600, 670), (1200, 670)], 120, 190, 58),
            ],
            "magistrates": [
                SkepticMagistrate(1100, 670, [(720, 670), (1480, 670)], 58)
            ],
            "gongs": [
                ResonanceGong(660, 670),
                ResonanceGong(1540, 670),
            ],
            "braziers": [],
            "bamboo": [
                BambooCover(760, 1080, 150, 120),
                BambooCover(1290, 1080, 150, 120),
            ],
            "lanterns": [
                PalaceLantern(780, 480), PalaceLantern(1420, 480),
                PalaceLantern(1000, 860), PalaceLantern(1200, 860),
            ]
        }

    elif idx == 8:
        return {
            "title": "Acto IX: La Ciudadela Concéntrica",
            "subtitle": "Supera las tres murallas de la ciudadela y neutraliza a los Magistrados reales.",
            "player_start": (140, 680),
            "goal": pygame.Rect(2020, 610, 120, 140),
            "whispers_max": 12,
            "walls": base_walls + [
                pygame.Rect(520, 46, 24, 480),
                pygame.Rect(520, 834, 24, 480),
                pygame.Rect(840, 340, 560, 24),
                pygame.Rect(840, 996, 560, 24),
                pygame.Rect(840, 340, 24, 220),
                pygame.Rect(840, 800, 24, 220),
                pygame.Rect(1376, 340, 24, 220),
                pygame.Rect(1376, 800, 24, 220),
                pygame.Rect(1720, 46, 24, 480),
                pygame.Rect(1720, 834, 24, 480),
            ],
            "ponds": [
                KoiPond(1020, 600, 200, 160),
            ],
            "barricades": [
                {"rect": pygame.Rect(520, 526, 24, 308), "broken": False},
                {"rect": pygame.Rect(840, 560, 24, 240), "broken": False},
                {"rect": pygame.Rect(1720, 526, 24, 308), "broken": False},
            ],
            "villagers": [
                Villager(300, 320, [(140, 320), (440, 320)], 66),
                Villager(300, 1040, [(140, 1040), (440, 1040)], 66),
                Villager(680, 320, [(580, 320), (780, 320)], 66),
                Villager(680, 1040, [(580, 1040), (780, 1040)], 66),
                Villager(1120, 200, [(860, 200), (1380, 200)], 68),
                Villager(1120, 1160, [(860, 1160), (1380, 1160)], 68),
                Villager(1550, 380, [(1440, 380), (1660, 380)], 66),
                Villager(1550, 980, [(1440, 980), (1660, 980)], 66),
                Villager(1940, 300, [(1800, 300), (2100, 300)], 68),
            ],
            "guards": [
                Guard(680, 680, [(680, 200), (680, 1160)], 120, 190, 58),
                Guard(1120, 460, [(920, 460), (1320, 460)], 122, 190, 58),
                Guard(1120, 900, [(1320, 900), (920, 900)], 122, 190, 58),
                Guard(1550, 680, [(1550, 1160), (1550, 200)], 124, 195, 58),
                Guard(360, 430, [(160, 430), (460, 430)], 118, 190, 58),
                Guard(1920, 680, [(1800, 680), (2080, 680)], 124, 195, 58),
            ],
            "magistrates": [
                SkepticMagistrate(1120, 200, [(880, 200), (1360, 200)], 58),
                SkepticMagistrate(1120, 1160, [(1360, 1160), (880, 1160)], 58),
            ],
            "gongs": [
                ResonanceGong(680, 1040),
                ResonanceGong(1550, 380),
            ],
            "braziers": [
                IncenseBrazier(300, 320),
                IncenseBrazier(1120, 460),
            ],
            "bamboo": [
                BambooCover(280, 600, 140, 160),
            ],
            "lanterns": [
                PalaceLantern(520, 526), PalaceLantern(520, 834),
                PalaceLantern(840, 340), PalaceLantern(1400, 340),
                PalaceLantern(840, 1020), PalaceLantern(1400, 1020),
                PalaceLantern(1720, 526), PalaceLantern(1720, 834),
            ]
        }

    elif idx == 9:
        return {
            "title": "Acto X: Las Terrazas de la Guardia Real",
            "subtitle": "Último bastión antes del Salón del Trono. Asciende con el engaño del tigre.",
            "player_start": (1100, 1225),
            "goal": pygame.Rect(990, 75, 220, 115),
            "whispers_max": 14,
            "walls": base_walls + [
                pygame.Rect(320, 1010, 580, 24),
                pygame.Rect(1300, 1010, 580, 24),
                pygame.Rect(320, 680, 360, 24),
                pygame.Rect(840, 680, 520, 24),
                pygame.Rect(1520, 680, 360, 24),
                pygame.Rect(420, 350, 500, 24),
                pygame.Rect(1280, 350, 500, 24),
            ],
            "ponds": [
                KoiPond(150, 760, 190, 160),
                KoiPond(1860, 760, 190, 160),
                KoiPond(150, 430, 190, 160),
                KoiPond(1860, 430, 190, 160),
            ],
            "barricades": [
                {"rect": pygame.Rect(900, 1010, 400, 24), "broken": False},
                {"rect": pygame.Rect(680, 680, 160, 24), "broken": False},
                {"rect": pygame.Rect(1360, 680, 160, 24), "broken": False},
                {"rect": pygame.Rect(920, 350, 360, 24), "broken": False},
            ],
            "villagers": [
                Villager(260, 1160, [(120, 1160), (660, 1160)], 70),
                Villager(1940, 1160, [(2080, 1160), (1540, 1160)], 70),
                Villager(660, 845, [(420, 845), (920, 845)], 70),
                Villager(1540, 845, [(1280, 845), (1780, 845)], 70),
                Villager(1100, 845, [(940, 845), (1260, 845)], 66),
                Villager(660, 515, [(420, 515), (920, 515)], 70),
                Villager(1540, 515, [(1280, 515), (1780, 515)], 70),
                Villager(660, 210, [(400, 210), (900, 210)], 72),
                Villager(1540, 210, [(1300, 210), (1800, 210)], 72),
            ],
            "guards": [
                Guard(1100, 1120, [(540, 1120), (1660, 1120)], 124, 195, 58),
                Guard(1100, 845, [(500, 845), (1700, 845)], 126, 195, 58),
                Guard(1100, 515, [(500, 515), (1700, 515)], 130, 200, 60),
                Guard(1100, 220, [(540, 220), (1660, 220)], 132, 200, 60),
                Guard(440, 845, [(380, 845), (840, 845)], 126, 195, 58),
                Guard(1760, 515, [(1820, 515), (1360, 515)], 130, 200, 60),
            ],
            "magistrates": [
                SkepticMagistrate(660, 845, [(440, 845), (900, 845)], 60),
                SkepticMagistrate(1540, 515, [(1300, 515), (1760, 515)], 60),
            ],
            "gongs": [
                ResonanceGong(1100, 845),
                ResonanceGong(1100, 515),
            ],
            "braziers": [
                IncenseBrazier(660, 515),
                IncenseBrazier(1540, 845),
            ],
            "bamboo": [
                BambooCover(740, 1110, 150, 120),
                BambooCover(1310, 1110, 150, 120),
            ],
            "lanterns": [
                PalaceLantern(900, 1010), PalaceLantern(1300, 1010),
                PalaceLantern(680, 680), PalaceLantern(840, 680),
                PalaceLantern(1360, 680), PalaceLantern(1520, 680),
                PalaceLantern(920, 350), PalaceLantern(1280, 350),
            ]
        }

    else:
        # ======================================================================
        # ACTO XI (FINAL): EL DESPERTAR EN EL SALÓN DEL TRONO
        # Sin aldeanos, sin ilusión de tigre, sin límite de tiempo.
        # Solo un gato real contra el Emperador: Garrazo (Clic) y Maullido (Espacio).
        # ======================================================================
        return {
            "title": "Acto XI: El Despertar en el Salón del Trono",
            "subtitle": "Nadie queda para creer el rumor. Eres solo un gato: usa [ESPACIO] para maullar y confundirlo, y [CLIC] para dar un garrazo.",
            "is_boss_level": True,
            "player_start": (1100, 1180),
            "goal": pygame.Rect(980, 75, 240, 120),
            "whispers_max": 0,
            "boss_start": (1100, 360),
            "walls": base_walls + [
                pygame.Rect(680, 420, 70, 70),
                pygame.Rect(1450, 420, 70, 70),
                pygame.Rect(680, 860, 70, 70),
                pygame.Rect(1450, 860, 70, 70),
                pygame.Rect(420, 230, 380, 24),
                pygame.Rect(1400, 230, 380, 24),
            ],
            "ponds": [
                KoiPond(160, 560, 200, 240),
                KoiPond(1840, 560, 200, 240),
            ],
            "barricades": [],
            "villagers": [],
            "guards": [],
            "magistrates": [],
            "gongs": [],
            "braziers": [],
            "bamboo": [
                BambooCover(470, 610, 140, 140),
                BambooCover(1590, 610, 140, 140),
            ],
            "lanterns": [
                PalaceLantern(680, 420), PalaceLantern(1520, 420),
                PalaceLantern(680, 930), PalaceLantern(1520, 930),
                PalaceLantern(960, 195), PalaceLantern(1240, 195),
            ]
        }

# ==============================================================================
# MOTOR PRINCIPAL DEL JUEGO CON CÁMARA DINÁMICA Y MINIMAPA
# ==============================================================================
class ThreeMakeATigerGame:
    TOTAL_LEVELS = 11

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.SCALED)
        pygame.display.set_caption("Tres Hacen un Tigre — Edición Imperial (11 Actos)")
        self.clock = pygame.time.Clock()
        self.sound = SoundEngine()
        self.sound.play_music()

        self.font_title = pygame.font.SysFont("georgia", 46, bold=True)
        self.font_sub = pygame.font.SysFont("georgia", 19, italic=True)
        self.font_hud = pygame.font.SysFont("georgia", 17, bold=True)
        self.font_small = pygame.font.SysFont("georgia", 14)

        self.menu_parchment = generate_parchment_surface(WIDTH, HEIGHT, with_frame=True)
        self.world_parchment = generate_parchment_surface(WORLD_W, WORLD_H, with_frame=False)
        self.world_surf = pygame.Surface((WORLD_W, WORLD_H))

        self.menu_leaves = [AmbientLeaf(WIDTH, HEIGHT) for _ in range(28)]
        self.world_leaves = [AmbientLeaf(WORLD_W, WORLD_H) for _ in range(55)]

        self.state = "INTRO"
        self.intro_timer = 0.0
        self.intro_roar_played = False

        self.global_time_left = TOTAL_GAME_TIME
        self.level_idx = 0
        self.is_boss_level = False
        self.boss = None
        self.shake_timer = 0.0
        self.flash_alpha = 0.0
        self.was_tiger = False
        self.defeat_reason = ""
        self.bonus_popup_timer = 0.0

        self.cam_x = 0.0
        self.cam_y = 0.0

        self.particles = []
        self.waves = []
        self.slashes = []
        self.setup_level(0)

    def snap_camera_to_player(self):
        target_x = self.entity.pos.x - WIDTH / 2
        target_y = self.entity.pos.y - VIEW_H / 2
        self.cam_x = max(0.0, min(float(WORLD_W - WIDTH), target_x))
        self.cam_y = max(0.0, min(float(WORLD_H - VIEW_H), target_y))

    def update_camera(self, dt):
        target_x = self.entity.pos.x - WIDTH / 2
        target_y = self.entity.pos.y - VIEW_H / 2
        target_x = max(0.0, min(float(WORLD_W - WIDTH), target_x))
        target_y = max(0.0, min(float(WORLD_H - VIEW_H), target_y))
        lerp_t = min(1.0, dt * 7.5)
        self.cam_x += (target_x - self.cam_x) * lerp_t
        self.cam_y += (target_y - self.cam_y) * lerp_t

    def screen_to_world(self, sx, sy):
        return pygame.Vector2(sx + self.cam_x, sy - HUD_TOP + self.cam_y)

    def setup_level(self, idx):
        self.level_idx = max(0, min(self.TOTAL_LEVELS - 1, idx))
        data = load_level(self.level_idx)
        self.is_boss_level = data.get("is_boss_level", False)
        self.lvl_title = data["title"]
        self.lvl_subtitle = data["subtitle"]
        self.goal = data["goal"]
        self.whispers_left = data["whispers_max"]
        self.whispers_max = data["whispers_max"]
        self.walls = data["walls"]
        self.ponds = data.get("ponds", [])
        self.barricades = data["barricades"]
        self.villagers = data["villagers"]
        self.guards = data["guards"]
        self.magistrates = data["magistrates"]
        self.gongs = data["gongs"]
        self.braziers = data["braziers"]
        self.bamboo = data["bamboo"]
        self.lanterns = data.get("lanterns", [])
        self.entity = CatTigerEntity(*data["player_start"])
        self.boss = EmperorBoss(*data["boss_start"]) if self.is_boss_level else None
        self.particles.clear()
        self.waves.clear()
        self.slashes.clear()
        self.was_tiger = False
        self.shake_timer = 0.0
        self.flash_alpha = 0.0
        self.snap_camera_to_player()

    def get_solid_rects(self):
        return self.walls + [p.rect for p in self.ponds]

    def get_sight_walls(self):
        active_barricades = [b["rect"] for b in self.barricades if not b["broken"]]
        return self.walls + active_barricades

    def trigger_defeat(self, reason):
        self.defeat_reason = reason
        self.state = "DEFEAT"
        self.shake_timer = 0.0
        self.sound.play("lose")

    def start_new_game(self, start_lvl=0):
        self.global_time_left = TOTAL_GAME_TIME
        self.defeat_reason = ""
        self.setup_level(start_lvl)
        self.state = "PLAYING"
        self.sound.play("bell")

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                elif event.key == pygame.K_m:
                    self.sound.toggle_music()

                chosen = None
                if pygame.K_1 <= event.key <= pygame.K_9:
                    chosen = event.key - pygame.K_1
                elif event.key == pygame.K_0:
                    chosen = 9
                elif event.key == pygame.K_b:
                    chosen = 10

                if chosen is not None:
                    if self.state == "PLAYING":
                        self.setup_level(chosen)
                        self.sound.play("bell")
                    elif self.state in ("MENU", "VICTORY", "DEFEAT"):
                        self.start_new_game(chosen)

                if self.state == "INTRO":
                    self.state = "MENU"
                elif self.state == "MENU" and event.key in (pygame.K_SPACE, pygame.K_RETURN):
                    self.start_new_game(0)
                elif self.state == "PLAYING":
                    if event.key == pygame.K_r:
                        self.setup_level(self.level_idx)
                        self.sound.play("dispel")
                    elif event.key == pygame.K_SPACE:
                        if self.is_boss_level:
                            self.entity.cat_meow_ability(self.boss, self.waves, self.particles, self.sound)
                        else:
                            if self.entity.roar_ability(self.villagers, self.guards, self.gongs, self.waves, self.particles, self.sound):
                                self.shake_timer = 0.35
                elif self.state in ("VICTORY", "DEFEAT") and event.key in (pygame.K_SPACE, pygame.K_RETURN):
                    self.start_new_game(self.level_idx if self.state == "DEFEAT" else 0)

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos
                if self.state == "INTRO":
                    self.state = "MENU"
                elif self.state == "MENU":
                    btn = pygame.Rect(WIDTH // 2 - 150, 645, 300, 56)
                    if btn.collidepoint(mx, my):
                        self.start_new_game(0)
                    for i in range(self.TOTAL_LEVELS):
                        bx = WIDTH // 2 - 375 + i * 69
                        by = 572
                        if pygame.Rect(bx, by, 60, 42).collidepoint(mx, my):
                            self.start_new_game(i)
                elif self.state in ("VICTORY", "DEFEAT"):
                    btn = pygame.Rect(WIDTH // 2 - 150, 560, 300, 56)
                    if btn.collidepoint(mx, my):
                        self.start_new_game(self.level_idx if self.state == "DEFEAT" else 0)
                elif self.state == "PLAYING":
                    if HUD_TOP <= my <= HEIGHT - HUD_BOTTOM:
                        world_click = self.screen_to_world(mx, my)
                        if self.is_boss_level:
                            if self.entity.cat_claw_attack(world_click, self.boss, self.slashes, self.particles, self.sound):
                                self.shake_timer = 0.25
                        else:
                            self.try_whisper_at(world_click)

    def try_whisper_at(self, click_pos):
        if self.whispers_left <= 0:
            return
        for v in self.villagers:
            if v.pos.distance_to(click_pos) <= 42 and v.state != 2:
                guarded = any(g.alive and not g.scared and g.stun_timer <= 0 and g.pos.distance_to(v.pos) < 48 for g in self.guards)
                if guarded or v.immunity_timer > 0:
                    self.sound.play("dispel")
                    for _ in range(12):
                        self.particles.append(InkParticle(v.pos.x, v.pos.y, COL_GUARD_BLUE, (20, 80), (2, 5), 0.5))
                    return

                v.set_believer(14.5)
                self.whispers_left -= 1
                self.sound.play("whisper")
                self.waves.append(SoundWave(v.pos.x, v.pos.y, COL_VERMILION, 155))
                for _ in range(18):
                    self.particles.append(InkParticle(v.pos.x, v.pos.y, COL_VERMILION, (25, 110), (2, 6), 0.65))
                break

    def update(self, dt):
        if self.state in ("MENU", "VICTORY", "DEFEAT"):
            for leaf in self.menu_leaves:
                leaf.update(dt)

        if self.state == "INTRO":
            self.intro_timer += dt
            if self.intro_timer >= 2.8 and not self.intro_roar_played:
                self.intro_roar_played = True
                self.sound.play("roar")
            if self.intro_timer >= 4.5:
                self.state = "MENU"
            return

        if self.state != "PLAYING":
            return

        for leaf in self.world_leaves:
            leaf.update(dt)

        if not self.is_boss_level:
            self.global_time_left -= dt
            if self.global_time_left <= 0:
                self.global_time_left = 0
                self.trigger_defeat("El reloj de arena se vació antes de llegar al Salón del Trono.")
                return

        if self.shake_timer > 0:
            self.shake_timer = max(0.0, self.shake_timer - dt)
        if self.flash_alpha > 0:
            self.flash_alpha = max(0.0, self.flash_alpha - 280 * dt)
        if self.bonus_popup_timer > 0:
            self.bonus_popup_timer -= dt

        solid_rects = self.get_solid_rects()
        sight_walls = self.get_sight_walls()

        for pond in self.ponds:
            pond.update(dt)
        for bam in self.bamboo:
            bam.update(dt, self.entity, self.particles)
        for lantern in self.lanterns:
            lantern.update(dt, self.particles)
        for br in self.braziers:
            br.update(dt, self.villagers, self.particles)
        for gong in self.gongs:
            gong.update(dt, self.villagers, self.waves, self.particles, self.sound)

        if self.is_boss_level:
            self.entity.set_tiger_state(False)
            keys = pygame.key.get_pressed()
            self.entity.update(dt, keys, solid_rects, self.barricades, self.guards, self.bamboo, self.particles, self.sound)

            if self.boss and self.boss.hp > 0:
                defeat_msg = self.boss.update(dt, self.entity, solid_rects, self.bamboo, self.sound)
                if defeat_msg:
                    self.trigger_defeat(defeat_msg)
                    return

                if self.boss.hp <= 0:
                    self.sound.play("win")
                    self.shake_timer = 0.65
                    self.flash_alpha = 150.0
                    for _ in range(55):
                        self.particles.append(InkParticle(self.boss.pos.x, self.boss.pos.y, COL_GOLD, (40, 220), (3, 9), 1.0))
                        self.particles.append(InkParticle(self.boss.pos.x, self.boss.pos.y, COL_VERMILION, (40, 200), (3, 8), 0.9))
                    self.boss = None
            else:
                if self.goal.collidepoint(self.entity.pos.x, self.entity.pos.y):
                    self.sound.play("win")
                    self.state = "VICTORY"
                    return

            self.update_camera(dt)
            for w in self.waves:
                w.update(dt)
            self.waves = [w for w in self.waves if w.alive]
            for sl in self.slashes:
                sl.update(dt)
            self.slashes = [sl for sl in self.slashes if sl.life > 0]
            for p in self.particles:
                p.update(dt)
            self.particles = [p for p in self.particles if p.life > 0]
            return

        for v in self.villagers:
            v.update(dt, solid_rects)
            if v.state == 2 and v.wave_cooldown <= 0:
                v.wave_cooldown = 2.6
                self.waves.append(SoundWave(v.pos.x, v.pos.y, COL_VERMILION, 145))
                for other in self.villagers:
                    if other is not v and other.state == 0 and other.immunity_timer <= 0 and v.pos.distance_to(other.pos) < 145:
                        other.set_believer(13.5)
                        self.sound.play("link")
                        for _ in range(12):
                            self.particles.append(InkParticle(other.pos.x, other.pos.y, COL_VERMILION, (20, 90), (2, 5), 0.5))

        for g in self.guards:
            g.update(dt, self.entity, solid_rects, sight_walls, self.bamboo, self.sound)
            if g.alive and not g.scared and g.stun_timer <= 0:
                for v in self.villagers:
                    if v.state == 2 and g.pos.distance_to(v.pos) < 48:
                        v.calm_down()
                        self.sound.play("dispel")
                        for _ in range(14):
                            self.particles.append(InkParticle(v.pos.x, v.pos.y, COL_GUARD_BLUE, (25, 95), (2, 6), 0.6))

                if not self.entity.is_tiger and not self.entity.is_hidden and g.pos.distance_to(self.entity.pos) < 26:
                    self.trigger_defeat("¡Fuiste capturado por la Guardia mientras eras un simple gato!")
                    return

        believers = [v for v in self.villagers if v.state == 2]
        is_tiger_now = len(believers) >= 3

        if not is_tiger_now and len(believers) == 0 and self.whispers_left == 0:
            self.trigger_defeat("Te quedaste sin susurros y nadie cree en el tigre. El rumor murió.")
            return

        for mag in self.magistrates:
            mag.update(dt, self.villagers, is_tiger_now)
            if mag.counter_charge >= 1.0:
                self.trigger_defeat("Un Magistrado reunió 3 escépticos e invocó al Cazador Imperial.")
                return

        if is_tiger_now and not self.was_tiger:
            self.sound.play("roar")
            self.shake_timer = 0.55
            self.flash_alpha = 140.0
            for _ in range(45):
                self.particles.append(InkParticle(self.entity.pos.x, self.entity.pos.y, COL_VERMILION, (50, 220), (3, 9), 0.9))
                self.particles.append(InkParticle(self.entity.pos.x, self.entity.pos.y, COL_INK_BLACK, (30, 170), (3, 8), 0.9))
        elif not is_tiger_now and self.was_tiger:
            self.sound.play("dispel")
            for _ in range(25):
                self.particles.append(InkParticle(self.entity.pos.x, self.entity.pos.y, COL_INK_GRAY, (20, 110), (2, 6), 0.6))

        self.was_tiger = is_tiger_now
        self.entity.set_tiger_state(is_tiger_now)

        keys = pygame.key.get_pressed()
        bonus = self.entity.update(dt, keys, solid_rects, self.barricades, self.guards, self.bamboo, self.particles, self.sound)
        if bonus > 0:
            self.whispers_left = min(self.whispers_max, self.whispers_left + bonus)
            self.bonus_popup_timer = 1.5

        self.update_camera(dt)

        for w in self.waves:
            w.update(dt)
        self.waves = [w for w in self.waves if w.alive]

        for p in self.particles:
            p.update(dt)
        self.particles = [p for p in self.particles if p.life > 0]

        if self.goal.collidepoint(self.entity.pos.x, self.entity.pos.y):
            if self.entity.is_tiger:
                self.sound.play("win")
                if self.level_idx < self.TOTAL_LEVELS - 1:
                    self.setup_level(self.level_idx + 1)
                else:
                    self.state = "VICTORY"

    # ==========================================================================
    # RENDERIZADO
    # ==========================================================================
    def draw(self):
        canvas = pygame.Surface((WIDTH, HEIGHT))

        if self.state == "INTRO":
            self.draw_intro(canvas)
        elif self.state == "MENU":
            self.draw_menu(canvas)
        elif self.state == "PLAYING":
            self.draw_gameplay(canvas)
        elif self.state in ("VICTORY", "DEFEAT"):
            self.draw_end_screen(canvas)

        offset_x, offset_y = 0, 0
        if self.state == "PLAYING" and self.shake_timer > 0:
            mag = int(10 * (self.shake_timer / 0.55))
            offset_x = random.randint(-mag, mag)
            offset_y = random.randint(-mag, mag)

        self.screen.fill(COL_INK_BLACK)
        self.screen.blit(canvas, (offset_x, offset_y))
        pygame.display.flip()

    def draw_intro(self, surf):
        surf.fill(COL_INK_BLACK)
        t = self.intro_timer
        pts = [(WIDTH // 2 - 150, 290), (WIDTH // 2 + 150, 290), (WIDTH // 2, 155)]
        if t > 0.35:
            pygame.draw.circle(surf, COL_VERMILION, pts[0], 13)
            txt1 = self.font_sub.render("1 persona lo dice: es una broma.", True, (210, 200, 185))
            surf.blit(txt1, (WIDTH // 2 - txt1.get_width() // 2, 370))
        if t > 1.5:
            pygame.draw.circle(surf, COL_VERMILION, pts[1], 13)
            pygame.draw.line(surf, COL_VERMILION, pts[0], pts[1], 3)
            txt2 = self.font_sub.render("2 personas lo repiten: nace la duda.", True, (225, 215, 200))
            surf.blit(txt2, (WIDTH // 2 - txt2.get_width() // 2, 415))
        if t > 2.8:
            pygame.draw.circle(surf, COL_VERMILION_GLOW, pts[2], 16)
            pygame.draw.polygon(surf, COL_VERMILION, pts, 4)
            txt3 = self.font_title.render("3 PERSONAS HACEN UN TIGRE.", True, COL_VERMILION_GLOW)
            surf.blit(txt3, (WIDTH // 2 - txt3.get_width() // 2, 475))

    def draw_menu(self, surf):
        surf.blit(self.menu_parchment, (0, 0))
        for leaf in self.menu_leaves:
            leaf.draw(surf)

        seal = pygame.Rect(WIDTH // 2 - 44, 52, 88, 88)
        pygame.draw.rect(surf, COL_VERMILION, seal, border_radius=8)
        pygame.draw.rect(surf, COL_INK_BLACK, seal, 3, border_radius=8)
        kanji = self.font_title.render("虎", True, (250, 242, 225))
        surf.blit(kanji, (seal.centerx - kanji.get_width() // 2, seal.centery - kanji.get_height() // 2))

        title = self.font_title.render("TRES HACEN UN TIGRE", True, COL_INK_BLACK)
        surf.blit(title, (WIDTH // 2 - title.get_width() // 2, 155))

        sub = self.font_sub.render("«11 Actos de Sigilo, Engaño y el Despertar ante el Emperador»", True, COL_INK_GRAY)
        surf.blit(sub, (WIDTH // 2 - sub.get_width() // 2, 212))

        panel = pygame.Rect(WIDTH // 2 - 440, 255, 880, 265)
        pygame.draw.rect(surf, (233, 221, 192), panel, border_radius=10)
        pygame.draw.rect(surf, COL_INK_BLACK, panel, 2, border_radius=10)

        rules = [
            ("1. EXPLORACIÓN Y SIGILO:", "Muévete con WASD/Flechas por mapas extensos con cámara dinámica. Guíate con el minimapa."),
            ("2. SEMBRAR Y RECARGAR:", "Haz CLIC en aldeanos para susurrar. Espantar guardias o romper muros recarga +1 susurro."),
            ("3. PODER DEL TIGRE (ACTOS I-X):", "Con 3 creyentes simultáneos te vuelves Tigre. Pulsa [ESPACIO] para rugir y activar Gongs."),
            ("4. ACTO FINAL (EL EMPERADOR):", "Sin aldeanos ni ilusión de tigre, usa tu Garrazo [CLIC] y Maullido [ESPACIO] para reclamar el Trono.")
        ]
        for i, (head, desc) in enumerate(rules):
            y_pos = 276 + i * 58
            h_surf = self.font_hud.render(head, True, COL_VERMILION if i in (1, 3) else COL_INK_BLACK)
            d_surf = self.font_small.render(desc, True, COL_INK_BLACK)
            surf.blit(h_surf, (panel.x + 24, y_pos))
            surf.blit(d_surf, (panel.x + 24, y_pos + 22))

        sel_lbl = self.font_small.render("SELECCIÓN DIRECTA DE ACTO (Teclas 1-9, 0 y B para Acto XI Final):", True, COL_INK_GRAY)
        surf.blit(sel_lbl, (WIDTH // 2 - sel_lbl.get_width() // 2, 542))

        mx, my = pygame.mouse.get_pos()
        for i in range(self.TOTAL_LEVELS):
            bx = WIDTH // 2 - 375 + i * 69
            by = 572
            r_act = pygame.Rect(bx, by, 60, 42)
            hov = r_act.collidepoint(mx, my)
            is_final = (i == 10)
            base_c = COL_GOLD if is_final else (225, 210, 178)
            pygame.draw.rect(surf, COL_VERMILION if hov else base_c, r_act, border_radius=6)
            pygame.draw.rect(surf, COL_INK_BLACK, r_act, 2, border_radius=6)
            lbl_txt = "XI" if is_final else f"{i + 1}"
            lbl = self.font_hud.render(lbl_txt, True, (250, 245, 235) if hov else COL_INK_BLACK)
            surf.blit(lbl, (r_act.centerx - lbl.get_width() // 2, r_act.centery - lbl.get_height() // 2))

        btn = pygame.Rect(WIDTH // 2 - 150, 645, 300, 56)
        hover = btn.collidepoint(mx, my)
        pygame.draw.rect(surf, COL_VERMILION if hover else COL_INK_BLACK, btn, border_radius=8)
        b_txt = self.font_hud.render("COMENZAR ACTO I", True, (250, 244, 230))
        surf.blit(b_txt, (btn.centerx - b_txt.get_width() // 2, btn.centery - b_txt.get_height() // 2))

    def draw_sanctuary_gate(self, surf):
        g = self.goal
        if self.is_boss_level:
            active = (self.boss is None or self.boss.hp <= 0)
        else:
            active = self.entity.is_tiger

        main_col = COL_VERMILION if active else COL_INK_LIGHT
        trim_col = COL_GOLD if active else COL_INK_GRAY

        s = pygame.Surface((g.width, g.height), pygame.SRCALPHA)
        pygame.draw.rect(s, (*trim_col, 65 if active else 35), (0, 0, g.width, g.height), border_radius=8)
        surf.blit(s, g.topleft)

        pygame.draw.rect(surf, main_col, (g.left + 8, g.top + 14, 10, g.height - 20))
        pygame.draw.rect(surf, COL_INK_BLACK, (g.left + 8, g.top + 14, 10, g.height - 20), 2)
        pygame.draw.rect(surf, main_col, (g.right - 18, g.top + 14, 10, g.height - 20))
        pygame.draw.rect(surf, COL_INK_BLACK, (g.right - 18, g.top + 14, 10, g.height - 20), 2)

        roof_pts = [
            (g.left - 4, g.top + 16),
            (g.left + 12, g.top + 4),
            (g.right - 12, g.top + 4),
            (g.right + 4, g.top + 16),
        ]
        pygame.draw.polygon(surf, COL_INK_BLACK, roof_pts)
        pygame.draw.polygon(surf, trim_col, roof_pts, 2)

        for lx in (g.left + 13, g.right - 13):
            ly = g.top + 24
            if active:
                glow = pygame.Surface((36, 36), pygame.SRCALPHA)
                pygame.draw.circle(glow, (*COL_GOLD, 95), (18, 18), 16)
                surf.blit(glow, (lx - 18, ly - 18))
            pygame.draw.circle(surf, COL_VERMILION if active else COL_INK_GRAY, (lx, ly), 5)
            pygame.draw.circle(surf, COL_INK_BLACK, (lx, ly), 5, 1)

        if self.is_boss_level:
            txt = "TRONO IMPERIAL" if active else "SELLADO"
        else:
            txt = "SANTUARIO" if active else "TIGRE"
        g_label = self.font_small.render(txt, True, COL_INK_BLACK)
        surf.blit(g_label, (g.centerx - g_label.get_width() // 2, g.centery - 2))

    def draw_minimap(self, surf):
        mm_w, mm_h = 220, 136
        mm_x = WIDTH - mm_w - 26
        mm_y = HEIGHT - HUD_BOTTOM - mm_h - 14
        sx = mm_w / WORLD_W
        sy = mm_h / WORLD_H

        panel = pygame.Surface((mm_w, mm_h), pygame.SRCALPHA)
        panel.fill((236, 224, 194, 218))
        surf.blit(panel, (mm_x, mm_y))
        pygame.draw.rect(surf, COL_INK_BLACK, (mm_x, mm_y, mm_w, mm_h), 2)

        for p in self.ponds:
            r = pygame.Rect(mm_x + p.rect.x * sx, mm_y + p.rect.y * sy, max(2, p.rect.w * sx), max(2, p.rect.h * sy))
            pygame.draw.rect(surf, COL_WATER_JADE, r)

        for bam in self.bamboo:
            r = pygame.Rect(mm_x + bam.rect.x * sx, mm_y + bam.rect.y * sy, max(2, bam.rect.w * sx), max(2, bam.rect.h * sy))
            pygame.draw.rect(surf, COL_BAMBOO_GREEN, r)

        for w in self.walls:
            r = pygame.Rect(mm_x + w.x * sx, mm_y + w.y * sy, max(2, w.w * sx), max(2, w.h * sy))
            pygame.draw.rect(surf, COL_WALL, r)

        for b in self.barricades:
            if not b["broken"]:
                r = pygame.Rect(mm_x + b["rect"].x * sx, mm_y + b["rect"].y * sy, max(2, b["rect"].w * sx), max(2, b["rect"].h * sy))
                pygame.draw.rect(surf, (165, 95, 45), r)

        gate_active = (self.boss is None) if self.is_boss_level else self.entity.is_tiger
        gr = pygame.Rect(mm_x + self.goal.x * sx, mm_y + self.goal.y * sy, max(4, self.goal.w * sx), max(4, self.goal.h * sy))
        pygame.draw.rect(surf, COL_GOLD if gate_active else COL_INK_GRAY, gr)

        for gong in self.gongs:
            pygame.draw.circle(surf, COL_GOLD, (int(mm_x + gong.pos.x * sx), int(mm_y + gong.pos.y * sy)), 3)

        for v in self.villagers:
            col = COL_VERMILION if v.state == 2 else (110, 102, 92)
            pygame.draw.circle(surf, col, (int(mm_x + v.pos.x * sx), int(mm_y + v.pos.y * sy)), 2)

        for g in self.guards:
            if g.alive and not g.scared:
                pygame.draw.circle(surf, COL_GUARD_BLUE, (int(mm_x + g.pos.x * sx), int(mm_y + g.pos.y * sy)), 3)

        if self.boss and self.boss.hp > 0:
            bx = int(mm_x + self.boss.pos.x * sx)
            by = int(mm_y + self.boss.pos.y * sy)
            pygame.draw.circle(surf, COL_GOLD, (bx, by), 5)
            pygame.draw.circle(surf, COL_VERMILION, (bx, by), 5, 1)

        px = int(mm_x + self.entity.pos.x * sx)
        py = int(mm_y + self.entity.pos.y * sy)
        pygame.draw.circle(surf, COL_VERMILION_GLOW if self.entity.is_tiger else COL_INK_BLACK, (px, py), 4)
        pygame.draw.circle(surf, (255, 250, 235), (px, py), 4, 1)

        cam_rect = pygame.Rect(
            mm_x + self.cam_x * sx,
            mm_y + self.cam_y * sy,
            WIDTH * sx,
            VIEW_H * sy
        )
        pygame.draw.rect(surf, COL_VERMILION, cam_rect, 1)

    def draw_gameplay(self, surf):
        self.world_surf.blit(self.world_parchment, (0, 0))

        for pond in self.ponds:
            pond.draw(self.world_surf)
        for br in self.braziers:
            br.draw(self.world_surf)
        for gong in self.gongs:
            gong.draw(self.world_surf)
        for bam in self.bamboo:
            bam.draw(self.world_surf)

        self.draw_sanctuary_gate(self.world_surf)

        for w in self.walls:
            pygame.draw.rect(self.world_surf, (195, 182, 152), (w.x + 4, w.y + 5, w.width, w.height))
        for w in self.walls:
            pygame.draw.rect(self.world_surf, COL_WALL, w)
            pygame.draw.rect(self.world_surf, COL_WALL_TOP, (w.x + 2, w.y + 2, max(1, w.width - 4), max(1, w.height - 5)))
            pygame.draw.rect(self.world_surf, COL_INK_BLACK, w, 2)

        for b in self.barricades:
            if not b["broken"]:
                r = b["rect"]
                pygame.draw.rect(self.world_surf, (145, 92, 48), r)
                pygame.draw.rect(self.world_surf, COL_INK_BLACK, r, 2)
                pygame.draw.line(self.world_surf, COL_INK_BLACK, r.topleft, r.bottomright, 2)
                pygame.draw.line(self.world_surf, COL_INK_BLACK, r.topright, r.bottomleft, 2)

        for lantern in self.lanterns:
            lantern.draw(self.world_surf)

        believers = [v for v in self.villagers if v.state == 2]
        if not self.is_boss_level:
            if len(believers) == 2:
                pygame.draw.line(self.world_surf, COL_VERMILION, believers[0].pos, believers[1].pos, 3)
            elif len(believers) >= 3:
                tri_pts = [(v.pos.x, v.pos.y) for v in believers[:3]]
                tri_surf = pygame.Surface((WORLD_W, WORLD_H), pygame.SRCALPHA)
                pygame.draw.polygon(tri_surf, (*COL_VERMILION, 45), tri_pts)
                self.world_surf.blit(tri_surf, (0, 0))
                pygame.draw.polygon(self.world_surf, COL_VERMILION_GLOW, tri_pts, 4)
                centroid = sum((v.pos for v in believers[:3]), pygame.Vector2()) / 3
                pygame.draw.line(self.world_surf, COL_VERMILION, centroid, self.entity.pos, 2)

        for w in self.waves:
            w.draw(self.world_surf)

        for mag in self.magistrates:
            mag.draw(self.world_surf, self.villagers)

        sight_walls = self.get_sight_walls()
        for v in self.villagers:
            v.draw(self.world_surf)
        for g in self.guards:
            g.draw(self.world_surf, sight_walls)

        if self.boss and self.boss.hp > 0:
            self.boss.draw(self.world_surf)

        self.entity.draw(self.world_surf)

        for sl in self.slashes:
            sl.draw(self.world_surf)
        for p in self.particles:
            p.draw(self.world_surf)
        for leaf in self.world_leaves:
            leaf.draw(self.world_surf)

        cam_area = pygame.Rect(int(self.cam_x), int(self.cam_y), WIDTH, VIEW_H)
        surf.blit(self.world_surf, (0, HUD_TOP), cam_area)

        self.draw_minimap(surf)

        # Barra superior HUD
        pygame.draw.rect(surf, (226, 212, 180), (0, 0, WIDTH, HUD_TOP))
        pygame.draw.line(surf, COL_INK_BLACK, (0, HUD_TOP), (WIDTH, HUD_TOP), 2)

        t_surf = self.font_hud.render(f"{self.lvl_title}  ({self.level_idx + 1}/{self.TOTAL_LEVELS})", True, COL_INK_BLACK)
        s_surf = self.font_small.render(self.lvl_subtitle, True, COL_INK_GRAY)
        surf.blit(t_surf, (28, 16))
        surf.blit(s_surf, (28, 44))

        if self.is_boss_level:
            if self.boss and self.boss.hp > 0:
                bar_x = WIDTH - 370
                bar_y = 32
                bar_w, bar_h = 220, 18
                emp_lbl = self.font_hud.render("EMPERADOR", True, COL_VERMILION)
                surf.blit(emp_lbl, (bar_x - 125, 30))
                pygame.draw.rect(surf, COL_INK_BLACK, (bar_x - 2, bar_y - 2, bar_w + 4, bar_h + 4), border_radius=4)
                pygame.draw.rect(surf, (80, 72, 64), (bar_x, bar_y, bar_w, bar_h))
                fill_w = int(bar_w * (self.boss.hp / self.boss.max_hp))
                pygame.draw.rect(surf, COL_GOLD, (bar_x, bar_y, fill_w, bar_h))
            else:
                done_lbl = self.font_hud.render("¡EL TRONO ES TUYO! ENTRA AL ALTAR", True, COL_VERMILION)
                surf.blit(done_lbl, (WIDTH - 480, 31))

            tm_txt = self.font_hud.render("SIN TIEMPO", True, COL_INK_GRAY)
            surf.blit(tm_txt, (WIDTH - 130, 31))
        else:
            count = len(believers)
            for i in range(3):
                cx = WIDTH // 2 + 250 + i * 38
                cy = 42
                active = i < count
                col = COL_VERMILION if active else COL_INK_LIGHT
                pygame.draw.ellipse(surf, (250, 245, 235), (cx - 14, cy - 9, 28, 18))
                pygame.draw.ellipse(surf, col, (cx - 14, cy - 9, 28, 18), 3)
                if active:
                    pygame.draw.ellipse(surf, COL_INK_BLACK, (cx - 3, cy - 7, 6, 14))

            w_txt = self.font_hud.render(f"Susurros: {self.whispers_left}/{self.whispers_max}", True, COL_VERMILION)
            surf.blit(w_txt, (WIDTH - 285, 31))
            if self.bonus_popup_timer > 0:
                b_pop = self.font_small.render("+1!", True, COL_GOLD)
                surf.blit(b_pop, (WIDTH - 140, 17))

            mins = int(self.global_time_left) // 60
            secs = int(self.global_time_left) % 60
            time_col = COL_VERMILION if self.global_time_left < 30 else COL_INK_BLACK
            tm_txt = self.font_hud.render(f"{mins:02d}:{secs:02d}", True, time_col)
            surf.blit(tm_txt, (WIDTH - 95, 31))

        # Barra inferior HUD
        pygame.draw.rect(surf, (226, 212, 180), (0, HEIGHT - HUD_BOTTOM, WIDTH, HUD_BOTTOM))
        pygame.draw.line(surf, COL_INK_BLACK, (0, HEIGHT - HUD_BOTTOM), (WIDTH, HEIGHT - HUD_BOTTOM), 2)

        if self.is_boss_level:
            claw_st = "LISTO [CLIC]" if self.entity.claw_cooldown <= 0 else "..."
            meow_st = "LISTO [ESPACIO]" if self.entity.meow_cooldown <= 0 else f"{self.entity.meow_cooldown:.1f}s"
            state_msg = f"SOLO UN GATO REAL — Garrazo: {claw_st}  |  Maullido confusor: {meow_st}"
            st_col = COL_VERMILION
        elif self.entity.is_tiger:
            roar_status = "LISTO [ESPACIO]" if self.entity.roar_cooldown <= 0 else f"Recargando ({self.entity.roar_cooldown:.1f}s)"
            state_msg = f"TIGRE REAL — Rugido: {roar_status}"
            st_col = COL_VERMILION
        elif self.entity.is_hidden:
            state_msg = "GATO OCULTO EN EL BAMBÚ — Invisible para los guardias"
            st_col = COL_BAMBOO_GREEN
        else:
            state_msg = "GATO VULNERABLE — ¡Evita los conos azules o escóndete en el bambú!"
            st_col = COL_GUARD_BLUE

        st_surf = self.font_small.render(state_msg, True, st_col)
        surf.blit(st_surf, (28, HEIGHT - 30))

        rst_surf = self.font_small.render("[1-9, 0, B] Elegir Acto   |   [R] Reiniciar   |   [M] Música", True, COL_INK_GRAY)
        surf.blit(rst_surf, (WIDTH - 415, HEIGHT - 30))

        if self.flash_alpha > 0:
            fl = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            fl.fill((*COL_VERMILION, int(self.flash_alpha)))
            surf.blit(fl, (0, 0))

    def draw_end_screen(self, surf):
        surf.blit(self.menu_parchment, (0, 0))
        for leaf in self.menu_leaves:
            leaf.draw(surf)
        won = self.state == "VICTORY"

        seal_col = COL_GOLD if won else COL_GUARD_BLUE
        seal = pygame.Rect(WIDTH // 2 - 45, 120, 90, 90)
        pygame.draw.rect(surf, seal_col, seal, border_radius=10)
        pygame.draw.rect(surf, COL_INK_BLACK, seal, 3, border_radius=10)
        sym = self.font_title.render("勝" if won else "敗", True, (250, 245, 235))
        surf.blit(sym, (seal.centerx - sym.get_width() // 2, seal.centery - sym.get_height() // 2))

        title_txt = "UN SIMPLE GATO CONQUISTÓ EL TRONO" if won else f"DERROTA EN {self.lvl_title.upper()}"
        title = self.font_title.render(title_txt, True, COL_INK_BLACK)
        surf.blit(title, (WIDTH // 2 - title.get_width() // 2, 240))

        desc_txt = (
            "Sin el engaño del tigre, tus garras y tu ingenio bastaron para derrocar al Emperador."
            if won else
            self.defeat_reason
        )
        desc = self.font_sub.render(desc_txt, True, COL_VERMILION if not won else COL_INK_GRAY)
        surf.blit(desc, (WIDTH // 2 - desc.get_width() // 2, 315))

        elapsed = TOTAL_GAME_TIME - self.global_time_left
        stats = self.font_hud.render(f"Tiempo empleado en los 10 actos previos: {int(elapsed) // 60:02d}:{int(elapsed) % 60:02d} / 05:40", True, COL_INK_BLACK)
        surf.blit(stats, (WIDTH // 2 - stats.get_width() // 2, 385))

        btn = pygame.Rect(WIDTH // 2 - 150, 560, 300, 56)
        mx, my = pygame.mouse.get_pos()
        hover = btn.collidepoint(mx, my)
        pygame.draw.rect(surf, COL_VERMILION if hover else COL_INK_BLACK, btn, border_radius=8)
        b_label = "JUGAR DE NUEVO" if won else "REINTENTAR ESTE ACTO"
        b_txt = self.font_hud.render(b_label, True, (250, 244, 230))
        surf.blit(b_txt, (btn.centerx - b_txt.get_width() // 2, btn.centery - b_txt.get_height() // 2))

    def run(self):
        while True:
            dt = min(0.05, self.clock.tick(FPS) / 1000.0)
            self.handle_events()
            self.update(dt)
            self.draw()

if __name__ == "__main__":
    game = ThreeMakeATigerGame()
    game.run()
