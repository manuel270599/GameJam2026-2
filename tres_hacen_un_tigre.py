import pygame
import math
import random
import array
import sys
import os

# ==============================================================================
# CONFIGURACIÓN GLOBAL Y PALETA DE COLORES (ESTÉTICA SUMI-E / PERGAMINO)
# ==============================================================================
WIDTH, HEIGHT = 1360, 820
FPS = 60
TOTAL_GAME_TIME = 295.0  # 4 minutos y 55 segundos (< 5 min reglamentarios)

COL_PARCHMENT_BASE = (242, 232, 207)
COL_PARCHMENT_DARK = (224, 210, 178)
COL_TILE_LINE = (212, 196, 162)
COL_INK_BLACK = (24, 22, 20)
COL_INK_GRAY = (85, 80, 75)
COL_INK_LIGHT = (160, 150, 135)
COL_VERMILION = (205, 42, 35)      # Rojo sello chino (Subjetivo / Rumor)
COL_VERMILION_GLOW = (255, 85, 65)
COL_GOLD = (212, 160, 45)          # Santuario / Gong de resonancia
COL_GUARD_BLUE = (45, 85, 115)     # Guardia / Escepticismo
COL_GUARD_DARK = (26, 48, 68)
COL_ALERT_ORANGE = (230, 115, 25)  # Alerta de persecución
COL_HUNTER_PURPLE = (95, 35, 115)  # Magistrado (Contra-proverbio)
COL_INCENSE_TEAL = (42, 135, 125)  # Pebetero de incienso (mantiene creencia)
COL_BAMBOO_GREEN = (68, 125, 72)   # Escondite de bambú (sigilo para el gato)
COL_WATER_JADE = (118, 168, 162)   # Estanques imperiales
COL_WATER_DEEP = (86, 138, 134)
COL_WALL = (58, 52, 46)
COL_WALL_TOP = (84, 76, 68)

# ==============================================================================
# MOTOR DE AUDIO HÍBRIDO (MP3 EXTERNO + SINTETIZADOR PROCEDURAL)
# ==============================================================================
class SoundEngine:
    def __init__(self):
        self.enabled = False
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

            # Cargar rugidoLeon.mp3 desde la carpeta del proyecto (con respaldo procedural)
            base_dir = os.path.dirname(os.path.abspath(__file__))
            roar_path = os.path.join(base_dir, "rugidoLeon.mp3")
            if os.path.exists(roar_path):
                self.snd_roar = pygame.mixer.Sound(roar_path)
                self.snd_roar.set_volume(0.85)
            else:
                self.snd_roar = self._make_tiger_roar()
        except Exception:
            self.enabled = False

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
            if name == "roar":
                snd.stop()
            snd.play()

# ==============================================================================
# UTILIDADES GRÁFICAS, RAYCASTING Y PARTÍCULAS
# ==============================================================================
def generate_parchment_surface(w, h):
    surf = pygame.Surface((w, h))
    surf.fill(COL_PARCHMENT_BASE)

    tile_size = 64
    for gx in range(40, w - 40, tile_size):
        pygame.draw.line(surf, COL_TILE_LINE, (gx, 90), (gx, h - 55), 1)
    for gy in range(90, h - 55, tile_size):
        pygame.draw.line(surf, COL_TILE_LINE, (40, gy), (w - 40, gy), 1)

    for _ in range(5200):
        x = random.randint(0, w - 1)
        y = random.randint(0, h - 1)
        r = random.randint(1, 3)
        col = COL_PARCHMENT_DARK if random.random() > 0.3 else (250, 244, 228)
        pygame.draw.circle(surf, col, (x, y), r)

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
    def __init__(self):
        self.reset(random_x=True)

    def reset(self, random_x=False):
        self.x = random.uniform(40, WIDTH - 40) if random_x else random.uniform(-60, 40)
        self.y = random.uniform(90, HEIGHT - 60)
        self.vx = random.uniform(18, 42)
        self.vy = random.uniform(-8, 14)
        self.phase = random.uniform(0, math.pi * 2)
        self.size = random.uniform(3, 6)
        self.is_red = random.random() < 0.25

    def update(self, dt):
        self.phase += dt * 2.5
        self.x += (self.vx + math.sin(self.phase) * 8) * dt
        self.y += (self.vy + math.cos(self.phase) * 10) * dt
        if self.x > WIDTH - 30 or self.y < 85 or self.y > HEIGHT - 45:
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
    def __init__(self, x, y, color=COL_VERMILION, max_r=145):
        self.x = x
        self.y = y
        self.color = color
        self.r = 12.0
        self.max_r = max_r
        self.alive = True

    def update(self, dt):
        self.r += 145.0 * dt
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

# ==============================================================================
# ELEMENTOS ARQUITECTÓNICOS Y DE ESCENARIO
# ==============================================================================
class KoiPond:
    """Estanque imperial: bloquea el paso físico pero permite ver al otro lado."""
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
        # Borde de piedra tallada
        border = self.rect.inflate(8, 8)
        pygame.draw.rect(surf, (135, 126, 112), border, border_radius=12)
        pygame.draw.rect(surf, COL_INK_BLACK, border, 2, border_radius=12)

        # Agua jade
        pygame.draw.rect(surf, COL_WATER_JADE, self.rect, border_radius=9)
        inner = self.rect.inflate(-10, -10)
        if inner.width > 6 and inner.height > 6:
            pygame.draw.rect(surf, COL_WATER_DEEP, inner, border_radius=7)

        # Pez Koi nadando en órbita suave
        cx = self.rect.centerx + math.cos(self.phase) * max(4, (self.rect.width - 36) * 0.35)
        cy = self.rect.centery + math.sin(self.phase * 1.3) * max(4, (self.rect.height - 36) * 0.35)
        pygame.draw.ellipse(surf, COL_VERMILION_GLOW, (cx - 7, cy - 3, 14, 6))
        pygame.draw.circle(surf, (255, 245, 235), (int(cx + 3), int(cy)), 2)

        # Nenúfares
        for px, py, pr in self.pads:
            pygame.draw.circle(surf, (62, 118, 68), (px, py), pr)
            pygame.draw.circle(surf, COL_INK_BLACK, (px, py), pr, 1)


class PalaceLantern:
    """Farol rojo ornamental que ilumina puntos clave del patio."""
    def __init__(self, x, y):
        self.pos = pygame.Vector2(x, y)
        self.phase = random.uniform(0, math.pi * 2)

    def update(self, dt):
        self.phase += dt * 3.5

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
        self.stalks = [
            (random.randint(x + 10, x + w - 10), random.randint(y + 10, y + h - 10), random.randint(4, 6))
            for _ in range(max(7, (w * h) // 850))
        ]

    def draw(self, surf):
        s = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
        pygame.draw.rect(s, (*COL_BAMBOO_GREEN, 52), (0, 0, self.rect.width, self.rect.height), border_radius=14)
        pygame.draw.rect(s, (*COL_BAMBOO_GREEN, 130), (0, 0, self.rect.width, self.rect.height), 2, border_radius=14)
        surf.blit(s, self.rect.topleft)
        for sx, sy, sr in self.stalks:
            pygame.draw.line(surf, (46, 98, 52), (sx - sr - 3, sy - 2), (sx + sr + 3, sy + 2), 2)
            pygame.draw.line(surf, (46, 98, 52), (sx - 2, sy - sr - 3), (sx + 2, sy + sr + 3), 2)
            pygame.draw.circle(surf, COL_BAMBOO_GREEN, (sx, sy), sr)
            pygame.draw.circle(surf, COL_INK_BLACK, (sx, sy), sr, 1)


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
        waves.append(SoundWave(self.pos.x, self.pos.y, COL_GOLD, 260))
        for v in villagers:
            if v.state == 0 and v.immunity_timer <= 0 and self.pos.distance_to(v.pos) < 260:
                v.set_believer(13.5)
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
                if v.state == 2 and self.pos.distance_to(v.pos) < 34:
                    self.trigger(villagers, waves, particles, sound)
                    break

    def draw(self, surf):
        x, y = int(self.pos.x), int(self.pos.y)
        s = pygame.Surface((520, 520), pygame.SRCALPHA)
        pygame.draw.circle(s, (*COL_GOLD, 16), (260, 260), 255)
        pygame.draw.circle(s, (*COL_GOLD, 50), (260, 260), 255, 1)
        surf.blit(s, (x - 260, y - 260))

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
            if v.state == 2 and self.pos.distance_to(v.pos) < 115:
                v.belief_timer = min(v.max_belief, v.belief_timer + dt * 1.15)

    def draw(self, surf):
        x, y = int(self.pos.x), int(self.pos.y)
        r = 115 + int(math.sin(self.phase) * 4)
        s = pygame.Surface((250, 250), pygame.SRCALPHA)
        pygame.draw.circle(s, (*COL_INCENSE_TEAL, 26), (125, 125), r)
        pygame.draw.circle(s, (*COL_INCENSE_TEAL, 75), (125, 125), r, 1)
        surf.blit(s, (x - 125, y - 125))

        pygame.draw.circle(surf, COL_INK_BLACK, (x - 8, y + 8), 3)
        pygame.draw.circle(surf, COL_INK_BLACK, (x + 8, y + 8), 3)
        pygame.draw.circle(surf, COL_INK_BLACK, (x, y - 9), 3)
        pygame.draw.circle(surf, COL_INK_BLACK, (x, y), 12)
        pygame.draw.circle(surf, COL_INCENSE_TEAL, (x, y), 8)
        pygame.draw.circle(surf, (180, 245, 235), (x, y), 3)

# ==============================================================================
# ENTIDADES DEL JUEGO CON ARTE PROCEDURAL DETALLADO
# ==============================================================================
class Villager:
    def __init__(self, x, y, waypoints=None, speed=60):
        self.pos = pygame.Vector2(x, y)
        self.waypoints = [pygame.Vector2(wx, wy) for wx, wy in (waypoints or [(x, y)])]
        self.wp_idx = 0
        self.speed = speed
        self.facing = pygame.Vector2(1, 0)
        self.state = 0
        self.belief_timer = 0.0
        self.max_belief = 13.5
        self.wave_cooldown = 0.0
        self.bob_phase = random.uniform(0, math.pi * 2)
        self.immunity_timer = 0.0

    def set_believer(self, duration=13.5):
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
    def __init__(self, x, y, waypoints, speed=95, vision_dist=175, vision_angle=54):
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
            self.pos += self.scared_dir * 285 * dt
            if self.pos.x < -50 or self.pos.x > WIDTH + 50 or self.pos.y < -50 or self.pos.y > HEIGHT + 50:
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
            cone_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            half_a = self.vision_angle * 0.5
            pts = [(x, y)]
            steps = 22
            for i in range(steps + 1):
                ray_a = ang - half_a + (self.vision_angle * i / steps)
                pts.append(cast_ray(self.pos, ray_a, self.vision_dist, sight_walls))
            cone_col = (*COL_ALERT_ORANGE, 68) if self.alert_timer > 0 else (*COL_GUARD_BLUE, 42)
            pygame.draw.polygon(cone_surf, cone_col, pts)
            surf.blit(cone_surf, (0, 0))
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
    def __init__(self, x, y, waypoints, speed=54):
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

        calm_near = [v for v in villagers if v.state == 0 and self.pos.distance_to(v.pos) < 150]
        if len(calm_near) >= 3 and not is_tiger:
            self.counter_charge = min(1.0, self.counter_charge + dt * 0.13)
        else:
            self.counter_charge = max(0.0, self.counter_charge - dt * 0.14)

    def draw(self, surf, villagers):
        x, y = int(self.pos.x), int(self.pos.y)
        ang = math.atan2(self.facing.y, self.facing.x)

        aura = pygame.Surface((300, 300), pygame.SRCALPHA)
        pygame.draw.circle(aura, (*COL_HUNTER_PURPLE, 24), (150, 150), 145)
        pygame.draw.circle(aura, (*COL_HUNTER_PURPLE, 75), (150, 150), 145, 1)
        surf.blit(aura, (x - 150, y - 150))

        calm_near = [v for v in villagers if v.state == 0 and self.pos.distance_to(v.pos) < 150]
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


class CatTigerEntity:
    def __init__(self, x, y):
        self.pos = pygame.Vector2(x, y)
        self.facing = pygame.Vector2(1, 0)
        self.is_tiger = False
        self.is_hidden = False
        self.transform_anim = 0.0
        self.speed_cat = 185.0
        self.speed_tiger = 255.0
        self.trail = []
        self.step_phase = 0.0
        self.roar_cooldown = 0.0

    def set_tiger_state(self, active):
        self.is_tiger = active

    def roar_ability(self, villagers, guards, gongs, waves, particles, sound):
        if not self.is_tiger or self.roar_cooldown > 0:
            return False
        self.roar_cooldown = 3.5
        sound.play("roar")
        waves.append(SoundWave(self.pos.x, self.pos.y, COL_VERMILION_GLOW, 235))
        for g in guards:
            if g.alive and not g.scared and self.pos.distance_to(g.pos) < 235:
                g.stun_timer = 3.8
                g.alert_timer = 0.0
        for v in villagers:
            if v.state == 2 and self.pos.distance_to(v.pos) < 250:
                v.belief_timer = min(v.max_belief, v.belief_timer + 4.0)
        for gong in gongs:
            if self.pos.distance_to(gong.pos) < 235:
                gong.trigger(villagers, waves, particles, sound)
        for _ in range(30):
            particles.append(InkParticle(self.pos.x, self.pos.y, COL_VERMILION_GLOW, (60, 210), (3, 7), 0.7))
        return True

    def update(self, dt, keys, solid_rects, barricades, guards, bamboo_zones, particles, sound):
        bonus_whispers = 0
        if self.roar_cooldown > 0:
            self.roar_cooldown -= dt

        self.is_hidden = (not self.is_tiger) and any(b.rect.collidepoint(self.pos.x, self.pos.y) for b in bamboo_zones)

        target_anim = 1.0 if self.is_tiger else 0.0
        self.transform_anim += (target_anim - self.transform_anim) * min(1.0, dt * 10.0)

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
            radius = 22 if self.is_tiger else 11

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
# DISEÑO COMPLEJO Y VARIADO DE LOS 10 ACTOS (LIENZO 1360x820)
# ==============================================================================
def get_outer_walls():
    return [
        pygame.Rect(40, 90, 1280, 16),
        pygame.Rect(40, 760, 1280, 16),
        pygame.Rect(40, 90, 16, 686),
        pygame.Rect(1304, 90, 16, 686),
    ]

def load_level(idx):
    base_walls = get_outer_walls()

    if idx == 0:
        # ACTO I: El Mercado de los Puestos (Puestos en L, estanque central y doble corredor)
        return {
            "title": "Acto I: El Mercado de los Puestos",
            "subtitle": "Rodea los puestos y el estanque. Convence a 3 mercaderes para romper la barricada del este.",
            "player_start": (115, 430),
            "goal": pygame.Rect(1185, 380, 95, 105),
            "whispers_max": 6,
            "walls": base_walls + [
                # Puestos en L oeste
                pygame.Rect(240, 210, 150, 20),
                pygame.Rect(240, 210, 20, 125),
                pygame.Rect(240, 635, 150, 20),
                pygame.Rect(240, 530, 20, 125),
                # Muralla divisoria este
                pygame.Rect(830, 106, 22, 245),
                pygame.Rect(830, 515, 22, 245),
            ],
            "ponds": [
                KoiPond(520, 365, 140, 135),
            ],
            "barricades": [
                {"rect": pygame.Rect(830, 351, 22, 164), "broken": False}
            ],
            "villagers": [
                Villager(340, 155, [(200, 155), (470, 155)], 52),
                Villager(340, 705, [(200, 705), (470, 705)], 52),
                Villager(735, 260, [(735, 210), (735, 390)], 50),
                Villager(735, 600, [(735, 470), (735, 650)], 50),
                Villager(1020, 250, [(940, 250), (1120, 250)], 54),
            ],
            "guards": [
                Guard(440, 290, [(440, 240), (700, 240)], 82, 165, 52),
                Guard(700, 580, [(700, 620), (440, 620)], 82, 165, 52),
                Guard(1020, 540, [(920, 540), (1140, 540)], 86, 165, 52),
            ],
            "magistrates": [],
            "gongs": [],
            "braziers": [],
            "bamboo": [
                BambooCover(300, 385, 95, 95),
            ],
            "lanterns": [
                PalaceLantern(240, 210), PalaceLantern(240, 655),
                PalaceLantern(830, 345), PalaceLantern(830, 520),
            ]
        }

    elif idx == 1:
        # ACTO II: Los Puentes de Bambú (Tres islas divididas por grandes estanques de Koi)
        return {
            "title": "Acto II: Los Puentes de Bambú",
            "subtitle": "Cruza los puentes entre los estanques de Koi usando los bambúes para ocultar tu paso.",
            "player_start": (115, 430),
            "goal": pygame.Rect(1190, 380, 90, 105),
            "whispers_max": 7,
            "walls": base_walls + [
                pygame.Rect(420, 265, 22, 105),
                pygame.Rect(420, 495, 22, 105),
                pygame.Rect(890, 265, 22, 105),
                pygame.Rect(890, 495, 22, 105),
            ],
            "ponds": [
                KoiPond(375, 115, 115, 140),
                KoiPond(375, 610, 115, 140),
                KoiPond(845, 115, 115, 140),
                KoiPond(845, 610, 115, 140),
            ],
            "barricades": [
                {"rect": pygame.Rect(890, 370, 22, 125), "broken": False}
            ],
            "villagers": [
                Villager(230, 210, [(120, 210), (310, 210)], 54),
                Villager(230, 650, [(120, 650), (310, 650)], 54),
                Villager(660, 210, [(540, 210), (780, 210)], 58),
                Villager(660, 650, [(540, 650), (780, 650)], 58),
                Villager(660, 430, [(580, 430), (740, 430)], 52),
                Villager(1075, 240, [(1000, 240), (1180, 240)], 56),
            ],
            "guards": [
                Guard(280, 430, [(170, 430), (370, 430)], 90, 175, 55),
                Guard(550, 310, [(550, 280), (780, 280), (780, 580), (550, 580)], 96, 175, 55),
                Guard(1075, 560, [(990, 560), (1180, 560)], 94, 170, 54),
            ],
            "magistrates": [],
            "gongs": [],
            "braziers": [],
            "bamboo": [
                BambooCover(190, 375, 95, 110),
                BambooCover(615, 310, 95, 80),
                BambooCover(615, 470, 95, 80),
            ],
            "lanterns": [
                PalaceLantern(420, 370), PalaceLantern(420, 495),
                PalaceLantern(890, 370), PalaceLantern(890, 495),
            ]
        }

    elif idx == 2:
        # ACTO III: La Ronda en Espiral (Arquitectura envolvente y doble barricada)
        return {
            "title": "Acto III: La Ronda en Espiral",
            "subtitle": "Un claustro en espiral. Rompe barricadas y espanta guardias como Tigre para ganar +1 Susurro.",
            "player_start": (120, 175),
            "goal": pygame.Rect(630, 390, 100, 90),
            "whispers_max": 7,
            "walls": base_walls + [
                # Anillo exterior en espiral
                pygame.Rect(220, 250, 880, 22),
                pygame.Rect(1078, 250, 22, 385),
                pygame.Rect(220, 613, 720, 22),
                pygame.Rect(220, 375, 22, 260),
                # Anillo interior del santuario
                pygame.Rect(380, 375, 540, 20),
                pygame.Rect(380, 375, 20, 135),
                pygame.Rect(900, 375, 20, 135),
            ],
            "ponds": [],
            "barricades": [
                {"rect": pygame.Rect(940, 613, 138, 22), "broken": False},
                {"rect": pygame.Rect(400, 490, 500, 20), "broken": False},
            ],
            "villagers": [
                Villager(520, 175, [(320, 175), (860, 175)], 60),
                Villager(1020, 175, [(880, 175), (1200, 175)], 58),
                Villager(1200, 450, [(1200, 300), (1200, 640)], 60),
                Villager(620, 695, [(320, 695), (960, 695)], 60),
                Villager(135, 500, [(135, 320), (135, 660)], 56),
                Villager(640, 325, [(440, 325), (860, 325)], 56),
            ],
            "guards": [
                Guard(660, 175, [(260, 175), (1140, 175)], 102, 175, 55),
                Guard(1200, 520, [(1200, 240), (1200, 690)], 102, 175, 55),
                Guard(550, 555, [(280, 555), (1010, 555)], 100, 170, 54),
            ],
            "magistrates": [],
            "gongs": [],
            "braziers": [],
            "bamboo": [
                BambooCover(270, 290, 95, 75),
                BambooCover(955, 290, 95, 75),
            ],
            "lanterns": [
                PalaceLantern(220, 250), PalaceLantern(1100, 250),
                PalaceLantern(220, 635), PalaceLantern(380, 375), PalaceLantern(920, 375),
            ]
        }

    elif idx == 3:
        # ACTO IV: El Anfiteatro de los Tambores (Sala octogonal/cruzada con Gong central y 4 alcobas)
        return {
            "title": "Acto IV: El Anfiteatro de los Tambores",
            "subtitle": "El Gong central resuena en las cuatro alcobas. Úsalo para encadenar el pánico.",
            "player_start": (125, 675),
            "goal": pygame.Rect(1185, 135, 95, 95),
            "whispers_max": 7,
            "walls": base_walls + [
                # Cuatro pilares en L formando la cámara acústica central
                pygame.Rect(420, 235, 160, 22),
                pygame.Rect(420, 235, 22, 110),
                pygame.Rect(780, 235, 160, 22),
                pygame.Rect(918, 235, 22, 110),
                pygame.Rect(420, 605, 160, 22),
                pygame.Rect(420, 515, 22, 110),
                pygame.Rect(780, 605, 160, 22),
                pygame.Rect(918, 515, 22, 110),
                # Muro final hacia el santuario
                pygame.Rect(1060, 106, 22, 220),
            ],
            "ponds": [
                KoiPond(155, 180, 135, 120),
                KoiPond(1060, 560, 145, 120),
            ],
            "barricades": [
                {"rect": pygame.Rect(1082, 304, 222, 22), "broken": False},
            ],
            "villagers": [
                Villager(240, 480, [(140, 480), (340, 480)], 58),
                Villager(530, 320, [(480, 320), (610, 320)], 56),
                Villager(830, 320, [(750, 320), (880, 320)], 56),
                Villager(530, 540, [(480, 540), (610, 540)], 56),
                Villager(830, 540, [(750, 540), (880, 540)], 56),
                Villager(680, 165, [(520, 165), (840, 165)], 60),
                Villager(1160, 430, [(1020, 430), (1240, 430)], 58),
            ],
            "guards": [
                Guard(680, 290, [(490, 290), (870, 290)], 102, 175, 56),
                Guard(680, 570, [(870, 570), (490, 570)], 102, 175, 56),
                Guard(345, 430, [(345, 230), (345, 630)], 98, 175, 55),
                Guard(1000, 430, [(1000, 230), (1000, 630)], 102, 175, 55),
            ],
            "magistrates": [],
            "gongs": [
                ResonanceGong(680, 430)
            ],
            "braziers": [],
            "bamboo": [
                BambooCover(165, 550, 110, 85),
            ],
            "lanterns": [
                PalaceLantern(420, 235), PalaceLantern(940, 235),
                PalaceLantern(420, 627), PalaceLantern(940, 627),
            ]
        }

    elif idx == 4:
        # ACTO V: La Sala de Audiencias del Magistrado (Nave central + 2 alas de flanqueo)
        return {
            "title": "Acto V: La Sala de Audiencias",
            "subtitle": "Flanquea por las galerías laterales o irrumpe por el centro antes de que el Magistrado invoque al Cazador.",
            "player_start": (680, 690),
            "goal": pygame.Rect(630, 115, 100, 78),
            "whispers_max": 8,
            "walls": base_walls + [
                # Columnatas internas que dividen el salón en 3 naves
                pygame.Rect(330, 210, 22, 165),
                pygame.Rect(330, 475, 22, 165),
                pygame.Rect(1008, 210, 22, 165),
                pygame.Rect(1008, 475, 22, 165),
                # Muros de la tribuna norte
                pygame.Rect(330, 210, 240, 22),
                pygame.Rect(790, 210, 240, 22),
            ],
            "ponds": [
                KoiPond(135, 370, 115, 120),
                KoiPond(1110, 370, 115, 120),
            ],
            "barricades": [
                {"rect": pygame.Rect(570, 210, 220, 22), "broken": False},
                {"rect": pygame.Rect(330, 375, 22, 100), "broken": False},
                {"rect": pygame.Rect(1008, 375, 22, 100), "broken": False},
            ],
            "villagers": [
                Villager(200, 230, [(110, 230), (275, 230)], 60),
                Villager(200, 630, [(110, 630), (275, 630)], 60),
                Villager(1160, 230, [(1085, 230), (1250, 230)], 60),
                Villager(1160, 630, [(1085, 630), (1250, 630)], 60),
                Villager(530, 340, [(430, 340), (630, 340)], 58),
                Villager(830, 340, [(730, 340), (930, 340)], 58),
                Villager(680, 480, [(480, 480), (880, 480)], 58),
            ],
            "guards": [
                Guard(680, 580, [(410, 580), (950, 580)], 108, 175, 56),
                Guard(680, 280, [(410, 280), (950, 280)], 108, 175, 56),
                Guard(285, 430, [(285, 160), (285, 690)], 102, 170, 55),
                Guard(1075, 430, [(1075, 690), (1075, 160)], 102, 170, 55),
            ],
            "magistrates": [
                SkepticMagistrate(680, 395, [(500, 395), (860, 395)], 54)
            ],
            "gongs": [],
            "braziers": [],
            "bamboo": [
                BambooCover(440, 630, 95, 80),
                BambooCover(825, 630, 95, 80),
            ],
            "lanterns": [
                PalaceLantern(330, 210), PalaceLantern(1030, 210),
                PalaceLantern(570, 210), PalaceLantern(790, 210),
            ]
        }

    elif idx == 5:
        # ACTO VI: El Laberinto de Incienso (Terrazas serpentinas con pebeteros de memoria eterna)
        return {
            "title": "Acto VI: El Laberinto de Incienso",
            "subtitle": "Los pebeteros turquesa congelan el miedo en cada terraza, incluso a través de los muros.",
            "player_start": (120, 165),
            "goal": pygame.Rect(1190, 635, 90, 95),
            "whispers_max": 9,
            "walls": base_walls + [
                # Tabiques alternos tipo biombo chino
                pygame.Rect(290, 106, 22, 460),
                pygame.Rect(560, 290, 22, 470),
                pygame.Rect(830, 106, 22, 460),
                pygame.Rect(1080, 290, 22, 310),
            ],
            "ponds": [
                KoiPond(370, 145, 130, 105),
                KoiPond(640, 615, 130, 105),
            ],
            "barricades": [
                {"rect": pygame.Rect(290, 566, 22, 194), "broken": False},
                {"rect": pygame.Rect(830, 566, 22, 194), "broken": False},
                {"rect": pygame.Rect(1080, 600, 22, 160), "broken": False},
            ],
            "villagers": [
                Villager(175, 360, [(115, 360), (235, 360)], 52),
                Villager(175, 630, [(115, 630), (235, 630)], 56),
                Villager(425, 370, [(355, 370), (505, 370)], 56),
                Villager(425, 630, [(355, 630), (505, 630)], 58),
                Villager(695, 220, [(625, 220), (775, 220)], 56),
                Villager(695, 470, [(625, 470), (775, 470)], 58),
                Villager(955, 240, [(890, 240), (1025, 240)], 58),
                Villager(1190, 240, [(1140, 240), (1255, 240)], 60),
            ],
            "guards": [
                Guard(425, 500, [(345, 500), (515, 500)], 105, 170, 56),
                Guard(695, 345, [(615, 345), (785, 345)], 108, 170, 56),
                Guard(955, 460, [(885, 460), (1035, 460)], 110, 175, 56),
                Guard(1190, 440, [(1135, 440), (1260, 440)], 110, 175, 56),
            ],
            "magistrates": [
                SkepticMagistrate(955, 640, [(885, 640), (1035, 640)], 52)
            ],
            "gongs": [],
            "braziers": [
                IncenseBrazier(175, 360),
                IncenseBrazier(425, 370),
                IncenseBrazier(695, 220),
                IncenseBrazier(955, 240),
            ],
            "bamboo": [
                BambooCover(125, 460, 100, 90),
            ],
            "lanterns": [
                PalaceLantern(290, 560), PalaceLantern(560, 290),
                PalaceLantern(830, 560), PalaceLantern(1080, 290),
            ]
        }

    elif idx == 6:
        # ACTO VII: La Encrucijada de los Cuatro Patios (Diseño en cruz + Pabellón central)
        return {
            "title": "Acto VII: La Encrucijada de los Cuatro Patios",
            "subtitle": "Cuatro patios conectados por el pabellón central. Activa los dos Gongs sincronizados.",
            "player_start": (120, 430),
            "goal": pygame.Rect(1190, 380, 88, 100),
            "whispers_max": 9,
            "walls": base_walls + [
                # Brazos de la cruz que dividen los 4 patios
                pygame.Rect(460, 106, 22, 230),
                pygame.Rect(460, 525, 22, 235),
                pygame.Rect(880, 106, 22, 230),
                pygame.Rect(880, 525, 22, 235),
                # Pabellón central con 4 entradas
                pygame.Rect(590, 345, 180, 20),
                pygame.Rect(590, 495, 180, 20),
            ],
            "ponds": [
                KoiPond(190, 160, 140, 110),
                KoiPond(190, 590, 140, 110),
                KoiPond(1030, 160, 140, 110),
                KoiPond(1030, 590, 140, 110),
            ],
            "barricades": [
                {"rect": pygame.Rect(880, 336, 22, 189), "broken": False},
            ],
            "villagers": [
                Villager(380, 210, [(355, 150), (355, 310)], 60),
                Villager(380, 650, [(355, 550), (355, 710)], 60),
                Villager(680, 185, [(530, 185), (830, 185)], 62),
                Villager(680, 675, [(530, 675), (830, 675)], 62),
                Villager(680, 430, [(610, 430), (750, 430)], 56),
                Villager(965, 230, [(935, 160), (935, 310)], 60),
                Villager(965, 630, [(935, 550), (935, 700)], 60),
            ],
            "guards": [
                Guard(280, 430, [(140, 430), (420, 430)], 108, 180, 58),
                Guard(535, 280, [(535, 260), (825, 260), (825, 595), (535, 595)], 114, 180, 58),
                Guard(825, 595, [(825, 595), (535, 595), (535, 260), (825, 260)], 114, 180, 58),
            ],
            "magistrates": [],
            "gongs": [
                ResonanceGong(680, 185),
                ResonanceGong(680, 675),
            ],
            "braziers": [],
            "bamboo": [
                BambooCover(210, 375, 100, 110),
                BambooCover(630, 385, 100, 90),
            ],
            "lanterns": [
                PalaceLantern(460, 336), PalaceLantern(460, 525),
                PalaceLantern(880, 336), PalaceLantern(880, 525),
                PalaceLantern(590, 345), PalaceLantern(770, 345),
                PalaceLantern(590, 515), PalaceLantern(770, 515),
            ]
        }

    elif idx == 7:
        # ACTO VIII: El Cuartel de los Lanceros (Armerías laterales, patio de armas y 4 lanceros)
        return {
            "title": "Acto VIII: El Cuartel de los Lanceros",
            "subtitle": "Patio de armas fuertemente custodiado. Usa el Rugido [ESPACIO] para aturdir escuadrones.",
            "player_start": (680, 695),
            "goal": pygame.Rect(630, 115, 100, 76),
            "whispers_max": 10,
            "walls": base_walls + [
                # Barracones oeste y este con doble acceso
                pygame.Rect(330, 195, 22, 180),
                pygame.Rect(330, 485, 22, 180),
                pygame.Rect(1008, 195, 22, 180),
                pygame.Rect(1008, 485, 22, 180),
                # Muralla del patio de armas
                pygame.Rect(490, 315, 380, 22),
                pygame.Rect(490, 535, 130, 22),
                pygame.Rect(740, 535, 130, 22),
            ],
            "ponds": [
                KoiPond(130, 380, 120, 100),
                KoiPond(1110, 380, 120, 100),
            ],
            "barricades": [
                {"rect": pygame.Rect(352, 315, 138, 22), "broken": False},
                {"rect": pygame.Rect(870, 315, 138, 22), "broken": False},
                {"rect": pygame.Rect(620, 535, 120, 22), "broken": False},
            ],
            "villagers": [
                Villager(200, 230, [(110, 230), (280, 230)], 62),
                Villager(200, 620, [(110, 620), (280, 620)], 62),
                Villager(1160, 230, [(1080, 230), (1250, 230)], 62),
                Villager(1160, 620, [(1080, 620), (1250, 620)], 62),
                Villager(530, 425, [(400, 425), (650, 425)], 60),
                Villager(830, 425, [(710, 425), (960, 425)], 60),
                Villager(680, 235, [(430, 235), (930, 235)], 62),
            ],
            "guards": [
                Guard(275, 430, [(275, 170), (275, 680)], 112, 175, 58),
                Guard(1085, 430, [(1085, 680), (1085, 170)], 112, 175, 58),
                Guard(440, 615, [(390, 615), (970, 615)], 116, 180, 58),
                Guard(920, 210, [(970, 210), (390, 210)], 118, 180, 58),
            ],
            "magistrates": [
                SkepticMagistrate(680, 425, [(460, 425), (900, 425)], 54)
            ],
            "gongs": [
                ResonanceGong(415, 425),
                ResonanceGong(945, 425),
            ],
            "braziers": [],
            "bamboo": [
                BambooCover(480, 645, 95, 75),
                BambooCover(785, 645, 95, 75),
            ],
            "lanterns": [
                PalaceLantern(490, 315), PalaceLantern(870, 315),
                PalaceLantern(620, 535), PalaceLantern(740, 535),
            ]
        }

    elif idx == 8:
        # ACTO IX: La Fortaleza Concéntrica (Anillo exterior, foso interior y doble Magistrado)
        return {
            "title": "Acto IX: La Fortaleza Concéntrica",
            "subtitle": "Supera los tres anillos amurallados y neutraliza a los dos Magistrados de la ciudadela.",
            "player_start": (115, 430),
            "goal": pygame.Rect(1195, 380, 88, 100),
            "whispers_max": 11,
            "walls": base_walls + [
                # Primera muralla (Oeste)
                pygame.Rect(340, 106, 22, 240),
                pygame.Rect(340, 520, 22, 240),
                # Ciudadela central (anillo con pasillos norte/sur)
                pygame.Rect(530, 230, 340, 22),
                pygame.Rect(530, 608, 340, 22),
                pygame.Rect(530, 230, 22, 130),
                pygame.Rect(530, 500, 22, 130),
                pygame.Rect(848, 230, 22, 130),
                pygame.Rect(848, 500, 22, 130),
                # Muralla final (Este)
                pygame.Rect(1050, 106, 22, 240),
                pygame.Rect(1050, 520, 22, 240),
            ],
            "ponds": [
                KoiPond(635, 380, 130, 100),
            ],
            "barricades": [
                {"rect": pygame.Rect(340, 346, 22, 174), "broken": False},
                {"rect": pygame.Rect(530, 360, 22, 140), "broken": False},
                {"rect": pygame.Rect(1050, 346, 22, 174), "broken": False},
            ],
            "villagers": [
                Villager(200, 220, [(115, 220), (285, 220)], 62),
                Villager(200, 640, [(115, 640), (285, 640)], 62),
                Villager(445, 220, [(395, 220), (495, 220)], 62),
                Villager(445, 640, [(395, 640), (495, 640)], 62),
                Villager(700, 165, [(540, 165), (860, 165)], 64),
                Villager(700, 695, [(540, 695), (860, 695)], 64),
                Villager(955, 260, [(905, 260), (1005, 260)], 62),
                Villager(955, 600, [(905, 600), (1005, 600)], 62),
                Villager(1180, 210, [(1110, 210), (1260, 210)], 64),
            ],
            "guards": [
                Guard(445, 430, [(445, 170), (445, 690)], 116, 175, 58),
                Guard(700, 300, [(580, 300), (820, 300)], 118, 175, 58),
                Guard(700, 560, [(820, 560), (580, 560)], 118, 175, 58),
                Guard(955, 430, [(955, 690), (955, 170)], 120, 180, 58),
            ],
            "magistrates": [
                SkepticMagistrate(700, 165, [(560, 165), (840, 165)], 55),
                SkepticMagistrate(700, 695, [(840, 695), (560, 695)], 55),
            ],
            "gongs": [
                ResonanceGong(445, 640),
                ResonanceGong(955, 260),
            ],
            "braziers": [
                IncenseBrazier(200, 220),
                IncenseBrazier(700, 300),
            ],
            "bamboo": [
                BambooCover(185, 380, 95, 100),
            ],
            "lanterns": [
                PalaceLantern(340, 346), PalaceLantern(340, 520),
                PalaceLantern(530, 230), PalaceLantern(870, 230),
                PalaceLantern(530, 630), PalaceLantern(870, 630),
                PalaceLantern(1050, 346), PalaceLantern(1050, 520),
            ]
        }

    else:
        # ACTO X: El Palacio del Trono Imperial (Gran complejo de 3 niveles, estanques dragón y salón real)
        return {
            "title": "Acto X: El Palacio del Trono Imperial",
            "subtitle": "El Salón Supremo del Emperador. Asciende por las tres terrazas imperiales y conquista el Trono.",
            "player_start": (680, 705),
            "goal": pygame.Rect(615, 112, 130, 76),
            "whispers_max": 13,
            "walls": base_walls + [
                # Terraza 1 (Atrio Sur)
                pygame.Rect(210, 600, 350, 22),
                pygame.Rect(800, 600, 350, 22),
                # Terraza 2 (Patio de los Dragones)
                pygame.Rect(210, 415, 210, 22),
                pygame.Rect(520, 415, 320, 22),
                pygame.Rect(940, 415, 210, 22),
                # Terraza 3 (Antecámara del Trono)
                pygame.Rect(270, 235, 300, 22),
                pygame.Rect(790, 235, 300, 22),
            ],
            "ponds": [
                KoiPond(115, 465, 120, 95),
                KoiPond(1125, 465, 120, 95),
                KoiPond(115, 280, 120, 95),
                KoiPond(1125, 280, 120, 95),
            ],
            "barricades": [
                {"rect": pygame.Rect(560, 600, 240, 22), "broken": False},
                {"rect": pygame.Rect(420, 415, 100, 22), "broken": False},
                {"rect": pygame.Rect(840, 415, 100, 22), "broken": False},
                {"rect": pygame.Rect(570, 235, 220, 22), "broken": False},
            ],
            "villagers": [
                Villager(165, 680, [(100, 680), (410, 680)], 66),
                Villager(1195, 680, [(1260, 680), (950, 680)], 66),
                Villager(420, 510, [(270, 510), (570, 510)], 66),
                Villager(940, 510, [(790, 510), (1090, 510)], 66),
                Villager(680, 510, [(580, 510), (780, 510)], 62),
                Villager(420, 325, [(270, 325), (570, 325)], 66),
                Villager(940, 325, [(790, 325), (1090, 325)], 66),
                Villager(420, 165, [(260, 165), (560, 165)], 68),
                Villager(940, 165, [(800, 165), (1100, 165)], 68),
            ],
            "guards": [
                Guard(680, 655, [(360, 655), (1000, 655)], 120, 180, 58),
                Guard(680, 510, [(320, 510), (1040, 510)], 122, 180, 58),
                Guard(680, 325, [(320, 325), (1040, 325)], 125, 185, 60),
                Guard(680, 175, [(360, 175), (1000, 175)], 128, 185, 60),
            ],
            "magistrates": [
                SkepticMagistrate(420, 510, [(280, 510), (560, 510)], 56),
                SkepticMagistrate(940, 325, [(800, 325), (1080, 325)], 56),
            ],
            "gongs": [
                ResonanceGong(680, 510),
                ResonanceGong(680, 325),
            ],
            "braziers": [
                IncenseBrazier(420, 325),
                IncenseBrazier(940, 510),
            ],
            "bamboo": [
                BambooCover(465, 650, 95, 75),
                BambooCover(800, 650, 95, 75),
            ],
            "lanterns": [
                PalaceLantern(560, 600), PalaceLantern(800, 600),
                PalaceLantern(420, 415), PalaceLantern(520, 415),
                PalaceLantern(840, 415), PalaceLantern(940, 415),
                PalaceLantern(570, 235), PalaceLantern(790, 235),
            ]
        }

# ==============================================================================
# MOTOR PRINCIPAL DEL JUEGO
# ==============================================================================
class ThreeMakeATigerGame:
    TOTAL_LEVELS = 10

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.SCALED)
        pygame.display.set_caption("Tres Hacen un Tigre — Edición Imperial (10 Actos)")
        self.clock = pygame.time.Clock()
        self.sound = SoundEngine()

        self.font_title = pygame.font.SysFont("georgia", 46, bold=True)
        self.font_sub = pygame.font.SysFont("georgia", 19, italic=True)
        self.font_hud = pygame.font.SysFont("georgia", 17, bold=True)
        self.font_small = pygame.font.SysFont("georgia", 14)

        self.parchment = generate_parchment_surface(WIDTH, HEIGHT)
        self.leaves = [AmbientLeaf() for _ in range(28)]

        self.state = "INTRO"
        self.intro_timer = 0.0
        self.intro_roar_played = False

        self.global_time_left = TOTAL_GAME_TIME
        self.level_idx = 0
        self.shake_timer = 0.0
        self.flash_alpha = 0.0
        self.was_tiger = False
        self.defeat_reason = ""
        self.bonus_popup_timer = 0.0

        self.particles = []
        self.waves = []
        self.setup_level(0)

    def setup_level(self, idx):
        self.level_idx = max(0, min(self.TOTAL_LEVELS - 1, idx))
        data = load_level(self.level_idx)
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
        self.particles.clear()
        self.waves.clear()
        self.was_tiger = False

    def get_solid_rects(self):
        """Muros y estanques bloquean el movimiento físico."""
        return self.walls + [p.rect for p in self.ponds]

    def get_sight_walls(self):
        """Muros y barricadas intactas bloquean la línea de visión; los estanques son transparentes."""
        active_barricades = [b["rect"] for b in self.barricades if not b["broken"]]
        return self.walls + active_barricades

    def trigger_defeat(self, reason):
        self.defeat_reason = reason
        self.state = "DEFEAT"
        self.shake_timer = 0.5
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

                chosen = None
                if pygame.K_1 <= event.key <= pygame.K_9:
                    chosen = event.key - pygame.K_1
                elif event.key == pygame.K_0:
                    chosen = 9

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
                        bx = WIDTH // 2 - 340 + i * 69
                        by = 572
                        if pygame.Rect(bx, by, 60, 42).collidepoint(mx, my):
                            self.start_new_game(i)
                elif self.state in ("VICTORY", "DEFEAT"):
                    btn = pygame.Rect(WIDTH // 2 - 150, 560, 300, 56)
                    if btn.collidepoint(mx, my):
                        self.start_new_game(self.level_idx if self.state == "DEFEAT" else 0)
                elif self.state == "PLAYING":
                    self.try_whisper_at(mx, my)

    def try_whisper_at(self, mx, my):
        if self.whispers_left <= 0:
            return
        click_pos = pygame.Vector2(mx, my)
        for v in self.villagers:
            if v.pos.distance_to(click_pos) <= 36 and v.state != 2:
                guarded = any(g.alive and not g.scared and g.stun_timer <= 0 and g.pos.distance_to(v.pos) < 46 for g in self.guards)
                if guarded or v.immunity_timer > 0:
                    self.sound.play("dispel")
                    for _ in range(12):
                        self.particles.append(InkParticle(v.pos.x, v.pos.y, COL_GUARD_BLUE, (20, 80), (2, 5), 0.5))
                    return

                v.set_believer(13.5)
                self.whispers_left -= 1
                self.sound.play("whisper")
                self.waves.append(SoundWave(v.pos.x, v.pos.y, COL_VERMILION, 145))
                for _ in range(18):
                    self.particles.append(InkParticle(v.pos.x, v.pos.y, COL_VERMILION, (25, 110), (2, 6), 0.65))
                break

    def update(self, dt):
        for leaf in self.leaves:
            leaf.update(dt)

        if self.state == "INTRO":
            self.intro_timer += dt
            if self.intro_timer >= 2.8 and not self.intro_roar_played:
                self.intro_roar_played = True
                self.sound.play("roar")
                self.shake_timer = 0.45
            if self.intro_timer >= 4.5:
                self.state = "MENU"
            return

        if self.state != "PLAYING":
            return

        self.global_time_left -= dt
        if self.global_time_left <= 0:
            self.global_time_left = 0
            self.trigger_defeat("El reloj de arena se vació antes de conquistar el Trono.")
            return

        if self.shake_timer > 0:
            self.shake_timer -= dt
        if self.flash_alpha > 0:
            self.flash_alpha = max(0.0, self.flash_alpha - 280 * dt)
        if self.bonus_popup_timer > 0:
            self.bonus_popup_timer -= dt

        solid_rects = self.get_solid_rects()
        sight_walls = self.get_sight_walls()

        for pond in self.ponds:
            pond.update(dt)
        for lantern in self.lanterns:
            lantern.update(dt)
        for br in self.braziers:
            br.update(dt, self.villagers, self.particles)
        for gong in self.gongs:
            gong.update(dt, self.villagers, self.waves, self.particles, self.sound)

        for v in self.villagers:
            v.update(dt, solid_rects)
            if v.state == 2 and v.wave_cooldown <= 0:
                v.wave_cooldown = 2.6
                self.waves.append(SoundWave(v.pos.x, v.pos.y, COL_VERMILION, 125))
                for other in self.villagers:
                    if other is not v and other.state == 0 and other.immunity_timer <= 0 and v.pos.distance_to(other.pos) < 125:
                        other.set_believer(12.5)
                        self.sound.play("link")
                        for _ in range(12):
                            self.particles.append(InkParticle(other.pos.x, other.pos.y, COL_VERMILION, (20, 90), (2, 5), 0.5))

        for g in self.guards:
            g.update(dt, self.entity, solid_rects, sight_walls, self.bamboo, self.sound)
            if g.alive and not g.scared and g.stun_timer <= 0:
                for v in self.villagers:
                    if v.state == 2 and g.pos.distance_to(v.pos) < 46:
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
        if self.shake_timer > 0:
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
        surf.blit(self.parchment, (0, 0))
        for leaf in self.leaves:
            leaf.draw(surf)

        seal = pygame.Rect(WIDTH // 2 - 44, 52, 88, 88)
        pygame.draw.rect(surf, COL_VERMILION, seal, border_radius=8)
        pygame.draw.rect(surf, COL_INK_BLACK, seal, 3, border_radius=8)
        kanji = self.font_title.render("虎", True, (250, 242, 225))
        surf.blit(kanji, (seal.centerx - kanji.get_width() // 2, seal.centery - kanji.get_height() // 2))

        title = self.font_title.render("TRES HACEN UN TIGRE", True, COL_INK_BLACK)
        surf.blit(title, (WIDTH // 2 - title.get_width() // 2, 155))

        sub = self.font_sub.render("«10 Actos de Sigilo, Engaño y Transformación — De una broma en el mercado al Trono Imperial»", True, COL_INK_GRAY)
        surf.blit(sub, (WIDTH // 2 - sub.get_width() // 2, 212))

        panel = pygame.Rect(WIDTH // 2 - 440, 255, 880, 265)
        pygame.draw.rect(surf, (233, 221, 192), panel, border_radius=10)
        pygame.draw.rect(surf, COL_INK_BLACK, panel, 2, border_radius=10)

        rules = [
            ("1. SIGILO Y ESCONDITES:", "Muévete con WASD/Flechas. Evita los conos azules o camúflate en los arbustos de bambú verde."),
            ("2. SEMBRAR Y RECARGAR:", "Haz CLIC en aldeanos para susurrar. Espantar guardias o romper muros recarga +1 susurro."),
            ("3. PODER DEL TIGRE:", "Con 3 creyentes simultáneos te vuelves Tigre. Pulsa [ESPACIO] para rugir y activar Gongs."),
            ("4. ELEMENTOS DE ESCENARIO:", "Estanques bloquean el paso; Gongs propagan el rumor; Pebeteros congelan el miedo; Magistrados invocan cazadores.")
        ]
        for i, (head, desc) in enumerate(rules):
            y_pos = 276 + i * 58
            h_surf = self.font_hud.render(head, True, COL_VERMILION if i in (1, 2) else COL_INK_BLACK)
            d_surf = self.font_small.render(desc, True, COL_INK_BLACK)
            surf.blit(h_surf, (panel.x + 24, y_pos))
            surf.blit(d_surf, (panel.x + 24, y_pos + 22))

        sel_lbl = self.font_small.render("SELECCIÓN DIRECTA DE ACTO (O pulsa teclas 1-9, 0):", True, COL_INK_GRAY)
        surf.blit(sel_lbl, (WIDTH // 2 - sel_lbl.get_width() // 2, 542))

        mx, my = pygame.mouse.get_pos()
        for i in range(self.TOTAL_LEVELS):
            bx = WIDTH // 2 - 340 + i * 69
            by = 572
            r_act = pygame.Rect(bx, by, 60, 42)
            hov = r_act.collidepoint(mx, my)
            pygame.draw.rect(surf, COL_VERMILION if hov else (225, 210, 178), r_act, border_radius=6)
            pygame.draw.rect(surf, COL_INK_BLACK, r_act, 2, border_radius=6)
            lbl = self.font_hud.render(f"{i + 1}", True, (250, 245, 235) if hov else COL_INK_BLACK)
            surf.blit(lbl, (r_act.centerx - lbl.get_width() // 2, r_act.centery - lbl.get_height() // 2))

        btn = pygame.Rect(WIDTH // 2 - 150, 645, 300, 56)
        hover = btn.collidepoint(mx, my)
        pygame.draw.rect(surf, COL_VERMILION if hover else COL_INK_BLACK, btn, border_radius=8)
        b_txt = self.font_hud.render("COMENZAR ACTO I", True, (250, 244, 230))
        surf.blit(b_txt, (btn.centerx - b_txt.get_width() // 2, btn.centery - b_txt.get_height() // 2))

    def draw_sanctuary_gate(self, surf):
        g = self.goal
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

        g_label = self.font_small.render("SANTUARIO" if active else "TIGRE", True, COL_INK_BLACK)
        surf.blit(g_label, (g.centerx - g_label.get_width() // 2, g.centery - 2))

    def draw_gameplay(self, surf):
        surf.blit(self.parchment, (0, 0))

        # Barra superior HUD
        pygame.draw.rect(surf, (226, 212, 180), (22, 22, WIDTH - 44, 58))
        pygame.draw.line(surf, COL_INK_BLACK, (22, 80), (WIDTH - 22, 80), 2)

        t_surf = self.font_hud.render(f"{self.lvl_title}  ({self.level_idx + 1}/{self.TOTAL_LEVELS})", True, COL_INK_BLACK)
        s_surf = self.font_small.render(self.lvl_subtitle, True, COL_INK_GRAY)
        surf.blit(t_surf, (38, 28))
        surf.blit(s_surf, (38, 52))

        believers = [v for v in self.villagers if v.state == 2]
        count = len(believers)
        for i in range(3):
            cx = WIDTH // 2 + 240 + i * 38
            cy = 50
            active = i < count
            col = COL_VERMILION if active else COL_INK_LIGHT
            pygame.draw.ellipse(surf, (250, 245, 235), (cx - 14, cy - 9, 28, 18))
            pygame.draw.ellipse(surf, col, (cx - 14, cy - 9, 28, 18), 3)
            if active:
                pygame.draw.ellipse(surf, COL_INK_BLACK, (cx - 3, cy - 7, 6, 14))

        w_txt = self.font_hud.render(f"Susurros: {self.whispers_left}/{self.whispers_max}", True, COL_VERMILION)
        surf.blit(w_txt, (WIDTH - 295, 39))
        if self.bonus_popup_timer > 0:
            b_pop = self.font_small.render("+1!", True, COL_GOLD)
            surf.blit(b_pop, (WIDTH - 150, 25))

        mins = int(self.global_time_left) // 60
        secs = int(self.global_time_left) % 60
        time_col = COL_VERMILION if self.global_time_left < 30 else COL_INK_BLACK
        tm_txt = self.font_hud.render(f"{mins:02d}:{secs:02d}", True, time_col)
        surf.blit(tm_txt, (WIDTH - 105, 39))

        # Estanques, pebeteros, gongs y bambúes
        for pond in self.ponds:
            pond.draw(surf)
        for br in self.braziers:
            br.draw(surf)
        for gong in self.gongs:
            gong.draw(surf)
        for bam in self.bamboo:
            bam.draw(surf)

        self.draw_sanctuary_gate(surf)

        # Muros con sombra proyectada y bisel superior de piedra
        for w in self.walls:
            pygame.draw.rect(surf, (195, 182, 152), (w.x + 4, w.y + 5, w.width, w.height))
        for w in self.walls:
            pygame.draw.rect(surf, COL_WALL, w)
            pygame.draw.rect(surf, COL_WALL_TOP, (w.x + 2, w.y + 2, max(1, w.width - 4), max(1, w.height - 5)))
            pygame.draw.rect(surf, COL_INK_BLACK, w, 2)

        for b in self.barricades:
            if not b["broken"]:
                r = b["rect"]
                pygame.draw.rect(surf, (145, 92, 48), r)
                pygame.draw.rect(surf, COL_INK_BLACK, r, 2)
                pygame.draw.line(surf, COL_INK_BLACK, r.topleft, r.bottomright, 2)
                pygame.draw.line(surf, COL_INK_BLACK, r.topright, r.bottomleft, 2)

        for lantern in self.lanterns:
            lantern.draw(surf)

        # Triángulo de creyentes
        if len(believers) == 2:
            pygame.draw.line(surf, COL_VERMILION, believers[0].pos, believers[1].pos, 3)
        elif len(believers) >= 3:
            tri_pts = [(v.pos.x, v.pos.y) for v in believers[:3]]
            tri_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            pygame.draw.polygon(tri_surf, (*COL_VERMILION, 45), tri_pts)
            surf.blit(tri_surf, (0, 0))
            pygame.draw.polygon(surf, COL_VERMILION_GLOW, tri_pts, 4)
            centroid = sum((v.pos for v in believers[:3]), pygame.Vector2()) / 3
            pygame.draw.line(surf, COL_VERMILION, centroid, self.entity.pos, 2)

        for w in self.waves:
            w.draw(surf)

        for mag in self.magistrates:
            mag.draw(surf, self.villagers)

        sight_walls = self.get_sight_walls()
        for v in self.villagers:
            v.draw(surf)
        for g in self.guards:
            g.draw(surf, sight_walls)
        self.entity.draw(surf)

        for p in self.particles:
            p.draw(surf)
        for leaf in self.leaves:
            leaf.draw(surf)

        if self.entity.is_tiger:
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
        surf.blit(st_surf, (38, HEIGHT - 36))

        rst_surf = self.font_small.render("[1-9, 0] Elegir Acto   |   [R] Reiniciar acto", True, COL_INK_GRAY)
        surf.blit(rst_surf, (WIDTH - 335, HEIGHT - 36))

        if self.flash_alpha > 0:
            fl = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            fl.fill((*COL_VERMILION, int(self.flash_alpha)))
            surf.blit(fl, (0, 0))

    def draw_end_screen(self, surf):
        surf.blit(self.parchment, (0, 0))
        for leaf in self.leaves:
            leaf.draw(surf)
        won = self.state == "VICTORY"

        seal_col = COL_GOLD if won else COL_GUARD_BLUE
        seal = pygame.Rect(WIDTH // 2 - 45, 120, 90, 90)
        pygame.draw.rect(surf, seal_col, seal, border_radius=10)
        pygame.draw.rect(surf, COL_INK_BLACK, seal, 3, border_radius=10)
        sym = self.font_title.render("勝" if won else "敗", True, (250, 245, 235))
        surf.blit(sym, (seal.centerx - sym.get_width() // 2, seal.centery - sym.get_height() // 2))

        title_txt = "LA MENTIRA CONQUISTÓ EL IMPERIO" if won else f"DERROTA EN {self.lvl_title.upper()}"
        title = self.font_title.render(title_txt, True, COL_INK_BLACK)
        surf.blit(title, (WIDTH // 2 - title.get_width() // 2, 240))

        desc_txt = (
            "Superaste los 10 actos: tres voces bastaron para doblegar al Emperador."
            if won else
            self.defeat_reason
        )
        desc = self.font_sub.render(desc_txt, True, COL_VERMILION if not won else COL_INK_GRAY)
        surf.blit(desc, (WIDTH // 2 - desc.get_width() // 2, 315))

        elapsed = TOTAL_GAME_TIME - self.global_time_left
        stats = self.font_hud.render(f"Tiempo empleado: {int(elapsed) // 60:02d}:{int(elapsed) % 60:02d} / 04:55", True, COL_INK_BLACK)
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