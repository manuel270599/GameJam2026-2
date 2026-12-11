<h1 align="center">QUINTA PRACTICA CALIFICADA - GAMEJAM</h1>
<h2 align="center">FACULTAD DE CIENCIAS - COMPUTACIÓN GRÁFICA</h2>

<p align="center">
  <img
    width="300"
    alt="Logo UNI"
    src="https://github.com/user-attachments/assets/89feab33-efb3-4b9d-86d5-05cf200d0b43"
  />
</p>

> **Integrantes:** Andrew Inga, Manuel Montalvo  

---

#  TRES HACEN UN TIGRE - EDICIÓN IMPERIAL

**Tres Hacen un Tigre** (*三人成虎*) es un videojuego 2D de sigilo táctico, manipulación social y acción desarrollado íntegramente en **Python 3** y **Pygame**, concebido bajo una estética de pergaminos imperiales antiguos y pintura tradicional china en tinta (*Sumi-e*).

El proyecto toma como eje narrativo y mecánico el célebre proverbio chino de la época de los Reinos Combatientes (*«Si una persona dice que hay un tigre en el mercado, nadie le cree; si dos lo dicen, surge la duda; pero si tres personas lo afirman, todos dan por hecho que hay un tigre real»*). En el juego, esta premisa deja de ser una metáfora para convertirse en una **ley física del mundo**: el jugador encarna a un pequeño gato callejero que se infiltra en los dominios del Emperador y utiliza la histeria colectiva de los aldeanos para alterar su propia naturaleza y abrirse paso hasta el Salón del Trono.

---

<img width="1349" height="711" alt="image" src="https://github.com/user-attachments/assets/f9942681-499d-48e0-90a9-6d1316a00dc8" />


##  NARRATIVA, REGLAS Y MECÁNICAS EN PROFUNDIDAD 

El juego se divide en **dos grandes etapas jugables** con reglas claramente diferenciadas que obligan al jugador a dominar tanto el engaño como la habilidad pura:

### Etapa I: La Infiltración y el Poder del Rumor (Actos I – X)
Durante los primeros diez actos, tu objetivo es infiltrarte en distintas dependencias del palacio imperial, acumular suficiente miedo colectivo para adoptar la forma de tigre y cruzar el **Santuario** de salida antes de que se agote el tiempo.

* **Reloj Global Acumulado (`05:40` / `340.0 s`):** Todos los actos del I al X comparten un único reloj de arena global. El tiempo que ahorras en los primeros niveles te servirá de margen en las fortalezas finales. Si el contador llega a `00:00`, el rumor se desvanece y pierdes la partida.
* **Dualidad Gato / Tigre:**
  * **Forma Natural (Gato):** Eres pequeño, silencioso y puedes esconderte dentro de los **macizos de bambú**, volviéndote completamente invisible para los guardias (tu pelaje adopta un tono verde camuflaje y las hojas crujen al entrar o salir). Sin embargo, eres vulnerable: si un guardia te detecta en su cono de visión azul, entrará en estado de alerta (`3.0 s`), te perseguirá a mayor velocidad y te capturará al alcanzarte.
  * **Forma Ilusoria (Tigre Real):** Cuando **3 o más aldeanos** creen simultáneamente que hay un tigre merodeando, una red triangular bermellón los conecta contigo y te transformas en un **Tigre**. En este estado duplicas tu envergadura, aumentas tu velocidad (`215` $\rightarrow$ `290 px/s`), los guardias ya no pueden dañarte y adquiere sentido tu fuerza bruta.
* **Mecánica de Susurros y Contagio Social:**
  * Haz **Clic Izquierdo** sobre un aldeano cercano para susurrarle el rumor (siempre que no esté siendo vigilado a menos de `48 px` por un guardia ni posea inmunidad temporal).
  * Cada aldeano asustado entra en pánico durante `14.5 s` y emite **ondas de rumor** cada `2.6 s` que contagian automáticamente a otros aldeanos tranquilos dentro de un radio de `145 px`, generando reacciones en cadena por todo el mapa.
* **Economía de Susurros (Recarga Ofensiva):** Los susurros iniciales de cada acto son limitados, pero **puedes recargarlos jugando agresivamente como Tigre**: cada barricada de madera que destruyes o cada guardia que espantas te devuelve **`+1 Susurro`** (hasta el máximo permitido del acto).
* **Elementos Interactivos del Escenario:**
  * **Gongs de Resonancia:** Al golpearlos mediante un **Rugido (`ESPACIO`)** o al atraer hacia ellos a un aldeano asustado, emiten una onda expansiva dorada de `310 px` que convence instantáneamente a todos los aldeanos del área (con un enfriamiento de `5.0 s`).
  * **Pebeteros de Incienso:** Su humo turquesa (`radio 145 px`) regenera continuamente el temporizador de miedo de los aldeanos cercanos, evitando que el rumor se apague mientras exploras otras zonas.
* **Enemigos y Condiciones de Derrota:**
  * **Guardias Imperiales:** Patrullan rutas estratégicas con conos de visión calculados por *raycasting*. Si pasan cerca de un aldeano asustado, lo tranquilizan y le otorgan inmunidad temporal (`2.8 s`).
  * **Magistrados Escépticos:** Funcionarios vestidos de púrpura que buscan desmontar la superstición. Si logran reunir a **3 aldeanos calmados** dentro de su aura (`170 px`) mientras no estás transformado, cargan una barra de contra-invocación que llama al Cazador Imperial y provoca la derrota inmediata.
  * **Extinción del Rumor:** Si gastas todos tus susurros y el número de creyentes cae a `0`, pierdes automáticamente.

### Etapa II: El Despertar en el Salón del Trono (Acto XI — Duelo Final)
Al cruzar las terrazas de la Guardia Real e ingresar al Salón del Trono, la historia da un giro: **ya no quedan aldeanos ni testigos** que alimenten la ilusión.

* **Sin Ilusiones ni Límite de Tiempo:** El temporizador global se desactiva (`SIN TIEMPO`) y permaneces permanentemente en tu **forma real de gato** frente al **Emperador (`140 HP`)**.
* **Combate Táctico contra el Jefe Final:**
  * El Emperador alterna entre persecución directa, **embestidas veloces con alabarda** y **ondas expansivas doradas (`shockwaves`)** que cubren gran parte de la sala.
  * **Maullido Confusor (`ESPACIO`):** Emite una onda sonora turquesa (`radio 235 px`) que aturde y desorienta al Emperador durante `4.4 s`, dejándolo girando sin rumbo.
  * **Garrazo (`Clic Izquierdo`):** Ataque direccional hacia el cursor (`cooldown 0.42 s`). Inflige `14` de daño frontal, pero si golpeas al Emperador **por la espalda o mientras está confundido**, asestas un golpe crítico de **`22` de daño**.
  * Una vez derrotado el Emperador, el sello del **Trono Imperial** se abre para que reclames la victoria.

---

##  CONTROLES

### Navegación y Sistema
| Tecla / Acción | Función |
| :--- | :--- |
| **`W` `A` `S` `D`** o **Flechas** | Desplazar al personaje por el escenario |
| **`R`** | Reiniciar instantáneamente el acto actual |
| **`M`** | Activar o silenciar la música de fondo |
| **`1` – `9`**, **`0`** | Selección rápida de los Actos I al X |
| **`B`** | Acceso directo al Acto XI (Duelo Final contra el Emperador) |
| **`ESC`** | Salir del juego |

### Habilidades por Fase
| Acción | Actos I – X (Modo Rumor) | Acto XI (Duelo Final - Gato Real) |
| :--- | :--- | :--- |
| **Clic Izquierdo** | Susurrar rumor a un aldeano (`radio <= 42 px`) | **Garrazo:** Zarpazo direccional hacia el puntero (`cooldown 0.42 s`) |
| **`ESPACIO`** | **Rugido del Tigre:** Aturde guardias (`3.8 s`), prolonga el miedo (`+4.5 s`) y activa Gongs (`radio 275 px`) | **Maullido Confusor:** Aturde y desorienta al Emperador (`cooldown 3.2 s`) |

---

##  DESGLOSE DE LOS 11 ESCENARIOS

Cada escenario está construido sobre un mundo expandido de **`2200 x 1360 px`** visualizado a través de una ventana de **`1360 x 820 px`** con cámara suave y minimapa en tiempo real:

1. **Acto I — El Gran Mercado de los Puestos:** Escenario introductorio con plazas abiertas, estanques Koi y una barricada oriental que enseña la triada básica del rumor.
2. **Acto II — Los Puentes de Bambú:** Tres canales de agua jade conectados por puentes estrechos donde los macizos de bambú son esenciales para evadir patrullas.
3. **Acto III — El Claustro en Espiral:** Laberinto concéntrico con doble barricada; obliga a destruir muros como tigre para recuperar susurros y alcanzar el centro.
4. **Acto IV — El Anfiteatro de los Tambores:** Patio simétrico dominado por dos **Gongs de Resonancia** que permiten propagar el miedo a gran escala.
5. **Acto V — La Gran Sala de Audiencias:** Primera aparición de los **Magistrados Escépticos**; requiere flanquear por las galerías laterales para romper su formación.
6. **Acto VI — El Laberinto de Incienso:** Corredores compartimentados donde los **Pebeteros de Incienso** sostienen el rumor a través de los muros.
7. **Acto VII — La Encrucijada de los Cuatro Patios:** Cuatro patios conectados alrededor de un pabellón central con patrullas perimetrales y dos Gongs sincronizables.
8. **Acto VIII — El Gran Cuartel de los Lanceros:** Plaza militar de alta densidad de guardias rápidos; exige el uso táctico del **Rugido** para abrir brechas.
9. **Acto IX — La Ciudadela Concéntrica:** Triple muralla fortificada que combina barricadas múltiples, magistrados, gongs y pebeteros.
10. **Acto X — Las Terrazas de la Guardia Real:** Ascenso escalonado de cuatro niveles defensivos que constituye el último bastión antes del trono.
11. **Acto XI — El Despertar en el Salón del Trono *(Final)*:** Sala monumental con columnas imperiales y cobertura de bambú donde enfrentas al Emperador sin reloj ni transformaciones.

<img width="1356" height="842" alt="image" src="https://github.com/user-attachments/assets/6549e8c3-56fc-4173-9657-3337a166c239" />

### Inicio

<img width="1355" height="845" alt="image" src="https://github.com/user-attachments/assets/d48a4f1e-fb1a-4a32-bf42-4f7d4a47144d" />


### Final 

<img width="1356" height="844" alt="image" src="https://github.com/user-attachments/assets/f91398ea-8d56-4359-a06a-e1beef3f2fea" />

---


##  ARQUITECTURA TÉCNICA Y ASPECTOS RESALTANTES DEL CÓDIGO 

El código fuente (`tres_hacen_un_tigre.py`) está estructurado bajo programación **Orientada a Objetos (OOP)** y aplica fundamentos matemáticos y algorítmicos propios de la **Computación Gráfica 2D**:

* **1. Renderizado Procedural Estilo *Sumi-e* (`generate_parchment_surface`):**
  En lugar de depender de imágenes estáticas de fondo, el motor sintetiza en tiempo de carga la textura del pergamino imperial dibujando cuadrículas de tinta tenue (`tile_size = 72`), dispersión estocástica de miles de motas de pigmento claro/oscuro y marcos caligráficos.
  
* **2. Transformaciones Afines y Articulación 2D (`rot_pt`):**
  Todos los personajes y armas están compuestos por polígonos vectoriales articulados dinámicamente. Mediante la función `rot_pt(cx, cy, dx, dy, angle)`, cada vértice de las capas ondeantes, hombreras, lanzas, alabardas, colas y garras se transforma usando rotación trigonométrica 2D ($\cos\theta, \sin\theta$) alineada con el vector de dirección (`facing`) y modulada por fases sinusoidales de caminata (`walk_phase`, `step_phase`).
  
* **3. Raycasting 2D para Conos de Visión (`cast_ray` & `line_intersects_walls`):**
  La visibilidad de los guardias no es un simple triángulo estático: cada guardia proyecta **22 rayos** (`steps = 22`) a lo largo de su ángulo de apertura y calcula intersecciones exactas contra muros y barricadas intactas mediante `pygame.Rect.clipline`. Esto recorta en tiempo real la geometría del cono de visión contra las esquinas y permite al jugador ocultarse detrás de estructuras.

* **4. Sistema de Cámara Suavizada y Proyección de Minimapa (`update_camera`, `screen_to_world`, `draw_minimap`):**
  El renderizado se realiza en una superficie maestra (`world_surf` de `2200x1360`) y se proyecta hacia el *viewport* mediante interpolación lineal (`lerp`) centrada en el jugador. Asimismo, la función `screen_to_world` traduce las coordenadas del ratón para los clics y `draw_minimap` escala todas las entidades en tiempo real usando superficies con canal alfa (`pygame.SRCALPHA`).

* **5. Vegetación y Entorno Reactivo (`BambooCover`, `KoiPond`, `PalaceLantern`):**
  Los macizos de bambú renderizan cañas articuladas con nudos y hojas lanceoladas que se mecen continuamente con el viento, emiten partículas de hojas y vibran (`rustle_timer`) al detectar el ingreso o salida del jugador, iluminando su perímetro en verde esmeralda mientras el sigilo está activo. Los estanques Koi generan ondas concéntricas dinámicas y los faroles emiten chispas doradas ascendentes.

* **6. Motor de Audio Híbrido: Síntesis Procedural + Streaming (`SoundEngine`):**
  Combina efectos de sonido generados matemáticamente en memoria (`array.array('h')` $\rightarrow$ `pygame.mixer.Sound` a `44.1 kHz` mediante ondas sinusoidales, armónicos, envolventes exponenciales y ruido blanco para susurros, campanas, gongs, maullidos y garrazos) con la carga de archivos externos en formato MP3/OGG para la banda sonora en bucle y el rugido principal.

---
## CUMPLIMIENTO DE LA RÚBRICA DE EVALUACIÓN

| Requisito Solicitado | Implementación en *Tres Hacen un Tigre* | Evidencia Técnica en el Código |
| :--- | :--- | :--- |
| **Videojuego en PyGame** | Desarrollado íntegramente en Python 3 utilizando la librería `pygame` para renderizado 2D, gestión de eventos, colisiones y mezcla de audio. | `ThreeMakeATigerGame`, `SoundEngine` (`tres_hacen_un_tigre.py`). |
| **Duración máxima de 5 minutos** | Partida completa acotada estrictamente a **05:00 (`300.0 s`)** mediante un reloj de arena global acumulado que rige desde el Acto I hasta el duelo final. | `TOTAL_GAME_TIME = 300.0` y validación continua en `update()`. |
| **Condiciones de victoria, derrota y reglas** | **Victoria:** Derrotar al Emperador en el Acto XI y cruzar el Trono Imperial.<br>**Derrota:** Agotar los 5 minutos, ser capturado por un guardia o el Emperador, invocación del Cazador por Magistrados o quedarse sin susurros ni creyentes. | Estados `"VICTORY"` y `"DEFEAT"` gestionados vía `trigger_defeat(reason)` y pantalla de reglas en `"MENU"`. |
| **Claridad y facilidad de comprensión** | Secuencia introductoria animada que explica el proverbio en 3 pasos, pantalla inicial con reglas resumidas, HUD dinámico en tiempo real y minimapa táctico. | `draw_intro()`, `draw_menu()`, `draw_minimap()` y barra de estado inferior en `draw_gameplay()`. |
| **Género permitido (2D / Quest)** | Videojuego **2D** de sigilo táctico, estrategia y acción estructurado como una campaña progresiva (*quest*) de **11 actos**. | `load_level(idx)` con 10 actos de infiltración + 1 acto de jefe final. |
| **Línea gráfica definida** | Dirección de arte cohesiva inspirada en pergaminos imperiales antiguos y pintura tradicional china en tinta (**Sumi-e**), con paleta controlada (pergamino, tinta negra, bermellón, oro y jade). | `generate_parchment_surface()`, `rot_pt()`, partículas de tinta (`InkParticle`) y vegetación reactiva (`BambooCover`). |
| **Orientado a *"Tres personas hacen un tigre"*** | La frase es el núcleo jugable: cuando **3 aldeanos** creen simultáneamente en el rumor, se traza una tríada bermellón que transforma físicamente al gato en un **Tigre Real**. | `is_tiger_now = len(believers) >= 3` y metamorfosis visual/mecánica en `CatTigerEntity`. |

---
##  CREDITOS Y REFERENCIAS

* **Música de Fondo (`cancion.mp3`):** Tema ambiental oriental utilizado para la ambientación musical continua del juego (controlable con la tecla `M`), extraído de YouTube:  
   [https://youtu.be/SNE2oCZH_4k?si=B4nbUFx2xrEjBeWv](https://youtu.be/SNE2oCZH_4k?si=B4nbUFx2xrEjBeWv)
* **Efecto de Sonido — Rugido del Tigre (`rugidoLeon.mp3`):** Efecto sonoro externo integrado en `SoundEngine` para la transformación en tigre y la habilidad de rugido (`ESPACIO`), obtenido desde la librería de efectos de sonido de **Epidemic Sound** (con respaldo sintetizado proceduralmente en caso de no encontrarse el archivo local):  
   [https://www.epidemicsound.com/es/sound-effects/](https://www.epidemicsound.com/es/sound-effects/)

---

##  REQUISITOS Y EJECUCIÓN

1. Contar con **Python 3.8** o superior.
2. Instalar la biblioteca **Pygame**:
   ```bash
   pip install -r requirements.txt
3. Ejecución
   ```bash
   python tres_hacen_un_tigre.py

## LICENCIA

Proyecto educativo - Universidad

---

"Tres personas hacen un tigre"
