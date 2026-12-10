# QUINTA PRACTICA CALIFICADA - GAMEJAM
## COMPUTACIÓN GRÁFICA
## UNIVERSIDAD NACIONAL DE INGENIERÍA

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

##  Arquitectura y Explicación del Código

El proyecto está estructurado bajo un enfoque **Orientado a Objetos (OOP)** en Python utilizando `pygame`, integrando renderizado procedural 2D, trigonometría para visión y rotación, y síntesis de audio en tiempo real.

### 1. Técnicas de Computación Gráfica Aplicadas
* **`generate_parchment_surface(w, h, with_frame)`:** Genera proceduralmente la textura del mapa simulando papel pergamino antiguo mediante cuadrículas de tinta, ruido granular aleatorio y marcos caligráficos.
* **`cast_ray(origin, angle, max_dist, walls)` & `line_intersects_walls(...)`:** Implementan un sistema de **Raycasting 2D** mediante `Rect.clipline()` para calcular en tiempo real los polígonos de visión de los guardias, haciendo que sus conos de luz se recortan dinámicamente al chocar contra muros y barricadas.
* **`rot_pt(cx, cy, dx, dy, angle)`:** Aplica matrices de rotación 2D ($\cos\theta, \sin\theta$) para animar extremidades, colas, armas, capas y arcos de garrazo en función del vector de dirección (`facing`) de cada entidad.
* **Cámara Dinámica y Minimapa (`update_camera` y `draw_minimap`):** Interpola suavemente (`lerp`) el desplazamiento de la cámara sobre una superficie maestra (`world_surf` de `2200x1360`) y proyecta a escala las entidades y el viewport actual en una interfaz de minimapa con transparencia alfa (`SRCALPHA`).

### 2. Clases y Funciones Principales
* **`SoundEngine`:** Sintetizador procedural de audio que construye ondas sinusoidales, envolventes exponenciales y ruido blanco en memoria (`array('h')` + `pygame.mixer.Sound`) para generar susurros, campanas, gongs, maullidos, zarpazos y rugidos sin depender de archivos externos.
* **`CatTigerEntity`:** Controla al jugador y su interpolación morfológica (`transform_anim`) entre gato y tigre. Gestiona colisiones deslizantes (`resolve_overlap`), sigilo en bambú, ruptura de barricadas, el rugido (`roar_ability`) y los ataques finales (`cat_claw_attack`, `cat_meow_ability`).
* **`Guard` & `SkepticMagistrate`:** Implementan la inteligencia artificial de los enemigos: patrullaje por puntos de ruta (*waypoints*), persecución al detectar al jugador en su cono de visión, disipación de rumores en aldeanos y carga de contra-invocación.
* **`EmperorBoss`:** Controla al jefe final del Acto XI, alternando entre persecución, embestidas con alabarda (`dash_timer`), ondas expansivas radiales (`shockwaves`) y estados de aturdimiento por maullido (`confuse`).
* **`ThreeMakeATigerGame`:** Bucle principal del juego (`run`), máquina de estados (`INTRO`, `MENU`, `PLAYING`, `VICTORY`, `DEFEAT`), gestión de eventos de entrada (`handle_events`) y actualización física a `60 FPS` independientes de la tasa de cuadros (`dt`).

---

##  Instalación y Ejecución

1. Asegúrate de tener **Python 3.8+** instalado.
2. Instala la librería **Pygame**:
   ```bash
   pip install pygame
