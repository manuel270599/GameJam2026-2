# QUINTA PRACTICA CALIFICADA - GAMEJAM
## FACULTAD DE CIENCIAS - COMPUTACIÓN GRÁFICA 

<img width="833" height="1015" alt="logo_uni" src="https://github.com/user-attachments/assets/89feab33-efb3-4b9d-86d5-05cf200d0b43" />

> **Integrantes:** Andrew Inga, Manuel Montalvo  
> **Tecnología:** Python 3 & Pygame  

---
#  Tres Hacen un Tigre (Three Make a Tiger)
##  Descripción del Juego

**Tres Hacen un Tigre** es un videojuego 2D de sigilo, estrategia y acción con estética de pergamino oriental y pintura en tinta (*Sumi-e*). Está inspirado en el antiguo proverbio chino *«Tres personas hacen un tigre»* (*三人成虎*), que ilustra cómo un rumor repetido por suficientes personas puede convertirse en una realidad aceptada por todos.

En el juego encarnas a un pequeño gato callejero que se infiltra en los dominios imperiales. Por sí solo, el gato es frágil e incapaz de enfrentar a los guardias o derribar barricadas; sin embargo, al **sembrar rumores** entre los aldeanos y lograr que **al menos 3 personas crean simultáneamente** que hay un tigre suelto, la percepción colectiva lo transforma en un temible **Tigre Real** capaz de rugir, espantar patrullas y abrirse paso hacia el santuario.

En el **Acto XI (Duelo Final)** la ilusión desaparece: al llegar al Salón del Trono sin aldeanos que alimenten el engaño, el protagonista descubre que nunca tuvo poderes sobrenaturales y debe derrotar al **Emperador** usando únicamente sus habilidades reales de gato.

---

##  ¿Cómo se Juega?

### Mecánica Principal (Actos I – X)
1. **Infiltración y Sigilo:** Desplázate como gato evitando los conos de visión azules de los guardias o escondiéndote dentro de los macizos de bambú.
2. **Propagación del Rumor:** Haz clic sobre un aldeano para susurrarle la existencia del tigre. Los aldeanos convencidos emitirán ondas de rumor que contagiarán automáticamente a otros aldeanos cercanos.
3. **La Transformación (Triada del Tigre):** Cuando **3 o más aldeanos** creen en el rumor al mismo tiempo, se forma un vínculo triangular bermellón y te transformas en **Tigre**.
4. **Acciones como Tigre:** En forma de tigre puedes destruir barricadas de madera, espantar guardias (recuperando `+1 Susurro` por cada obstáculo o guardia neutralizado), activar Gongs de Resonancia y cruzar el **Santuario** para avanzar al siguiente acto.
5. **Contraofensiva Enemiga:** Los guardias calmarán a los aldeanos asustados si se acercan a ellos, y los **Magistrados Escépticos** intentarán reunir a 3 aldeanos calmados para invocar al Cazador Imperial.

### Duelo Final contra el Emperador (Acto XI)
* **Sin límite de tiempo y sin transformación:** No hay aldeanos en el salón. El reloj se detiene (`SIN TIEMPO`) y permaneces en tu forma real de gato.
* **Estrategia de Combate:** Esquiva las estocadas de alabarda y las ondas expansivas doradas del Emperador, utiliza el **Maullido** para desorientarlo y atácalo con tu **Garrazo** (infligiendo daño crítico si lo golpeas por la espalda o mientras está confundido). Una vez derrotado, cruza el Trono Imperial para ganar el juego.

---

##  Controles

### Generales y Movimiento
| Tecla / Acción | Función |
| :--- | :--- |
| **`W` `A` `S` `D`** o **Flechas** | Mover al personaje por el mapa |
| **`R`** | Reiniciar el acto actual |
| **`1` – `9`**, **`0`** | Selección rápida de los Actos I al X |
| **`B`** | Acceso directo al Acto XI (Duelo Final contra el Emperador) |
| **`ESC`** | Salir del juego |

### Habilidades por Fase
| Acción | Actos I – X (Modo Rumor) | Acto XI (Duelo Final - Gato Real) |
| :--- | :--- | :--- |
| **Clic Izquierdo** | Susurrar rumor a un aldeano cercano | **Garrazo:** Ataque cuerpo a cuerpo direccional |
| **`ESPACIO`** | **Rugido del Tigre:** Aturde guardias cercanos, prolonga el miedo y activa Gongs | **Maullido:** Confunde y desorienta al Emperador temporalmente |

---

##  Estructura de Niveles (11 Actos)

El mundo de juego cuenta con un escenario expandido (`2200x1360 px`) con cámara dinámica y minimapa en tiempo real:

1. **Acto I — El Gran Mercado de los Puestos:** Introducción al sigilo, susurros y ruptura de barricadas.
2. **Acto II — Los Puentes de Bambú:** Uso de cobertura vegetal para cruzar canales vigilados.
3. **Acto III — El Claustro en Espiral:** Laberinto concéntrico donde derribar muros recarga susurros.
4. **Acto IV — El Anfiteatro de los Tambores:** Introducción de los **Gongs de Resonancia** para conversiones masivas.
5. **Acto V — La Gran Sala de Audiencias:** Aparición de los **Magistrados Escépticos**.
6. **Acto VI — El Laberinto de Incienso:** Uso de **Pebeteros de Incienso** que prolongan el estado de creencia.
7. **Acto VII — La Encrucijada de los Cuatro Patios:** Sincronización de gongs y patrullas perimetrales.
8. **Acto VIII — El Gran Cuartel de los Lanceros:** Patrullas de alta velocidad y uso táctico del rugido.
9. **Acto IX — La Ciudadela Concéntrica:** Triple muralla fortificada con magistrados, gongs y pebeteros.
10. **Acto X — Las Terrazas de la Guardia Real:** Último bastión fortificado antes del salón imperial.
11. **Acto XI — El Despertar en el Salón del Trono *(Final)*:** Combate directo sin tiempo ni transformación contra el Emperador.

---

##  Arquitectura y Código Principal

El proyecto está organizado bajo un enfoque **Orientado a Objetos (OOP)** en Python con `pygame`. A continuación se muestran los bloques clave del juego y qué ocurre en cada uno de forma general:

### 1. Textura procedural de pergamino (`generate_parchment_surface`)
```python
def generate_parchment_surface(w, h, with_frame=True):
    surf = pygame.Surface((w, h))
    surf.fill(PARCHMENT_BG)
    rng = random.Random(42)
    for x in range(0, w, 110):
        pygame.draw.line(surf, PARCHMENT_DARK, (x, 0), (x, h), 1)
    for y in range(0, h, 110):
        pygame.draw.line(surf, PARCHMENT_DARK, (0, y), (w, y), 1)
    for _ in range(180):
        px, py = rng.randint(40, w - 40), rng.randint(40, h - 40)
        rad = rng.randint(12, 45)
        spot = pygame.Surface((rad * 2, rad * 2), pygame.SRCALPHA)
        pygame.draw.circle(spot, (165, 145, 112, 18), (rad, rad), rad)
        surf.blit(spot, (px - rad, py - rad))
    if with_frame:
        pygame.draw.rect(surf, INK_BLACK, (14, 14, w - 28, h - 28), 4)
        pygame.draw.rect(surf, VERMILION, (22, 22, w - 44, h - 44), 2)
    return surf
```
**Qué sucede:** Construye el fondo tipo pergamino sobre una superficie en memoria añadiendo líneas de cuadrícula, manchas semitransparentes con `SRCALPHA` y bordes caligráficos para no tener que recalcularlos en cada cuadro.

### 2. Conos de visión con `raycasting` (`cast_ray`)
```python
def cast_ray(origin, angle, max_dist, walls):
    ox, oy = origin
    end_x = ox + math.cos(angle) * max_dist
    end_y = oy + math.sin(angle) * max_dist
    closest_pt = (end_x, end_y)
    best_dist = max_dist
    for rect in walls:
        clipped = rect.clipline((ox, oy), (end_x, end_y))
        if clipped:
            hx, hy = clipped[0]
            dist = math.hypot(hx - ox, hy - oy)
            if dist < best_dist:
                best_dist = dist
                closest_pt = (hx, hy)
    return closest_pt
```
**Qué sucede:** Se proyectan rayos desde la posición de un guardia hacia su campo de visión y se comprueba si chocan contra muros o barricadas. Si un rayo golpea un obstáculo, se recorta hasta ese punto para que la visión del guardia no traspase paredes.

### 3. Rotación de partes animadas (`rot_pt`)
```python
def rot_pt(cx, cy, dx, dy, angle):
    cos_a = math.cos(angle)
    sin_a = math.sin(angle)
    rx = cx + dx * cos_a - dy * sin_a
    ry = cy + dx * sin_a + dy * cos_a
    return (rx, ry)
```
**Qué sucede:** Toma un punto desplazado respecto a un centro y lo gira según un ángulo. Esto permite orientar armas, colas, extremidades o efectos de ataque según hacia dónde mira o se mueve cada personaje.

### 4. Sigilo, detección y propagación de rumores
```python
def can_see_player(self, player, walls):
    if self.stun_timer > 0 or self.scared_timer > 0 or player.hidden_in_bamboo:
        return False
    ...
    hit_pt = cast_ray((self.x, self.y), ang_to_player, dist, walls)
    return math.hypot(hit_pt[0] - self.x, hit_pt[1] - self.y) >= dist - 6
```
**Qué sucede:** El guardia ignora al jugador si está aturdido, asustado u oculto en el bambú, y verifica con un rayo que no haya muros entre ambos antes de detectar o reaccionar ante su forma de gato o tigre.

### 5. Cámara dinámica y minimapa (`update` y `draw_minimap`)
```python
target_x = self.player.x - SCREEN_W / 2
target_y = self.player.y - SCREEN_H / 2
self.cam_x += (target_x - self.cam_x) * min(1.0, 7.0 * dt)
self.cam_y += (target_y - self.cam_y) * min(1.0, 7.0 * dt)
self.cam_x = max(0.0, min(WORLD_W - SCREEN_W, self.cam_x))
self.cam_y = max(0.0, min(WORLD_H - SCREEN_H, self.cam_y))
```
**Qué sucede:** La cámara busca centrar al jugador en pantalla avanzando de forma gradual en lugar de saltar de golpe, se frena en los bordes del mapa y se refleja a escala junto con las entidades en el minimapa.

### 6. Transformación entre gato y tigre (Triada del Tigre)
```python
believers = sum(1 for v in self.villagers if v.believes_tiger)
self.is_tiger = believers >= 3 and current_act != 11
target_transform = 1.0 if self.is_tiger else 0.0
self.transform_anim += (target_transform - self.transform_anim) * min(1.0, 6.0 * dt)
```
**Qué sucede:** El juego cuenta cuántos aldeanos creen en el rumor del tigre. Si llegan a 3 o más (fuera del Acto XI), activa la forma de tigre y suaviza visualmente la transición entre el gato y el tigre.

### 7. Duelo final contra el Emperador (`EmperorBoss`)
```python
if self.confused_timer > 0:
    self.confused_timer -= dt
    return
self.wave_cooldown -= dt
if self.wave_cooldown <= 0:
    self.shockwaves.append([self.x, self.y, 24.0, 260.0])
    self.wave_cooldown = 2.8
```
**Qué sucede:** En el Acto XI el Emperador persigue al jugador y emite ondas expansivas doradas periódicas, pero queda desorientado si lo aturdes con el maullido, abriendo ventana para golpearlo con el garrazo.

### 8. Bucle principal del juego (`run`)
```python
while True:
    dt = self.clock.tick(FPS) / 1000.0
    self.handle_events()
    self.update(dt)
    self.render()
    pygame.display.flip()
```
**Qué sucede:** Mantiene el juego activo a 60 FPS, calcula el tiempo transcurrido entre cuadros (`dt`), procesa las acciones del jugador, actualiza el estado del mundo y redibuja la pantalla en cada ciclo.

### Clases y Módulos del Sistema
- **`generate_parchment_surface`:** Crea la textura de pergamino con estética *Sumi-e* para el escenario.
- **`SoundEngine`:** Genera efectos de sonido de forma procedural en memoria sin depender de archivos de audio externos.
- **`CatTigerEntity`:** Gestiona el movimiento, sigilo, transformación, habilidades y ataques del protagonista.
- **`Guard` & `SkepticMagistrate`:** Controlan las patrullas, detección, disipación de rumores y contraataques de los enemigos.
- **`EmperorBoss`:** Maneja los patrones de ataque y estados del jefe final en el Acto XI.
- **`ThreeMakeATigerGame`:** Coordina los estados del juego (`INTRO`, `MENU`, `PLAYING`, `VICTORY`, `DEFEAT`), los niveles y el bucle principal.


---

##  Instalación y Ejecución

1. Asegúrate de tener **Python 3.8+** instalado.
2. Instala la librería **Pygame**:
   ```bash
   pip install -r requirements.txt

3. Ejecutar:
   ```bash
   python tres_hacen_un_tigre.py
