# Codex Ignis — tareas pendientes

> Progreso: **259 / 295 tareas (87%)**

Leyenda: `[ ]` pendiente · `[x]` hecha · ❓ espera tu decisión. Reglas: `~/.claude/CLAUDE.md` §7. Diseño: el DDW (`docs/DDW.md`, `CLAUDE.md` §1). Secciones terminadas: `tasks-archive.md`. Pruebas manuales: `manual-tests.md`. El orden de las secciones es una propuesta.

## 22 · Revisión de todo el sitio
Cubre todo el sitio: wiki (`index.html`, `js/app.js`, `js/content.js`), bingo, Architect, árbol de tecnologías, páginas legales y 404. Cada fallo encontrado se arregla en su tarea (o entra como tarea nueva si es grande) y lleva su prueba.
- [ ] **T2210** Añadir las dos capturas de bases estelares que faltan en el artículo «Diseño de naves mecánicas» (`img/naves/Base estelar artillada.png`, `img/naves/Base estelar portahangares.png`) y quitarlas de `known_missing` en la prueba
  - ❓ Bloqueada: el dueño tiene que dar las dos capturas del juego (diseños de base estelar artillada y portahangares); no están en el repositorio.
  - Respuesta: _pendiente_

## 47 · Wiki: feedback de los revisores (dueño, 2026-12-03)
- [ ] **T4701** Contenido que piden los revisores, escrito por el dueño: un «por qué funciona» breve de los diseños de naves (qué aporta cada tecnología, arma y componente) y un bloque de principios por artículo; el ordenador de combate de cada diseño en su pie; las crisis explicadas (sus defensas y armas → por qué el diseño recomendado las contrarresta); el artículo «Diseño de flotas de fauna espacial», que en realidad es una guía de flotas convencionales por etapa de partida (renombrarlo o reescribirlo con flotas de fauna espacial domada); un artículo sobre el crecimiento de la fauna espacial como el de naves biológicas (4.6.0 tiene `space_fauna_growth_rate_mult`, pero `ship_sizes.json` no tiene cadenas de crecimiento de fauna: buscar en los eventos y modificadores); un artículo de diplomacia (opinión, confianza, enviados, alianzas a largo plazo, entrar en federaciones y hacerlas crecer, qué hacer con un vecino genocida que no hace diplomacia)
  - Modelo: sonnet
  - ❓ Bloqueada: el dueño escribe los textos en español; cuando lo pida, se traducen al inglés y al japonés (traducción humana, como el resto de `content.js`), con los iconos de la sección 48 donde encajen.
  - Respuesta: _pendiente_

## 50 · Shipyard, diseñador de naves y flotas (dueño, 2026-12-03)
Herramienta nueva del sitio, con selector de versión como el de Architect. Dos partes: un **diseñador de naves** (diseños compartidos por enlace) y un **diseñador de flotas** (cuántas naves de cada diseño caben en un límite de mando, cuánto cuestan y cuánto tardan en construirse). **No es un simulador de combate**: ni batallas ni resultados de flota contra flota (dueño).
**Aplazada (dueño, 2026-12-03):** la herramienta no entra en la versión 1.0 del sitio; solo se hizo T5011 (página provisional); T5001–T5010, T5012 y T5013 esperan a después de la 1.0.
- [ ] **T5001** Sección de Shipyard en el DDW (pestaña «DDW» del Google Doc): alcance (las dos partes, sin simulación de combate), página `shipyard.html` (nombre y archivo según T5804), datos por versión, qué incluyen las estadísticas (valores base del casco, las secciones y los componentes; los modificadores de tecnologías, imperio y líderes fuera o como unas pocas entradas opcionales: decidirlo y anotarlo), formato del enlace, idiomas (según `LOCALISATION_PLAN.md`) y, desde los archivos del juego: cómo se calculan el tiempo de construcción, el coste y el mantenimiento de una nave, cómo construyen en paralelo varios astilleros (¿una nave por astillero a la vez?), el límite de mando (`COMMAND_LIMIT_BASE = 50` en `common/defines/00_defines.txt`) y la capacidad naval, y la fórmula de potencia de flota de los defines (`MILITARY_POWER_*`: `power = ((effective_health × damage_per_day) ^ 0.65) × 0.25` con los pesos de casco, blindaje, escudo, daño, penetración, seguimiento, alcance, misiles y defensa de punto); lo que necesite al dueño, como tarea nueva con `❓ Bloqueada`
  - Pregunta: aplazada hasta después de la versión 1.0 (dueño, 2026-12-03).
  - Respuesta: un astillero construye una nave. Por ejemplo, una base estelar puede tener hasta 6 astilleros y luego hay muchas otras formas de conseguir astilleros (dueño, 2026-12-24).
  - ❓ Bloqueada: escribir en el DDW necesita una sesión interactiva con Claude (no la hace el bucle). ¿Cuándo la hacemos?
  - Respuesta: _pendiente_
  - Nota: prueba manual al cerrarla: abre la sección de Shipyard del DDW: explica las dos partes, dice que no hay simulación de combate, qué estadísticas se calculan y cuáles no, el formato del enlace y, con el archivo del juego de cada dato, el tiempo de construcción, los astilleros en paralelo, el límite de mando y la fórmula de la potencia de flota.
- [ ] **T5002** Extractor: lo que el diseñador necesita y `ship_components.json` / `ship_sizes.json` aún no tienen: las ranuras de cada plantilla de sección (tamaños de ranura de arma S/M/L/X/T/G/H/P, ranuras de utilidad y auxiliares, su posición), las ranuras de núcleo de cada tamaño de nave (reactor, propulsores, sensores, motor FTL, ordenador de combate), qué tamaños de nave puede diseñar el jugador, los campos de componentes y secciones que faltan (modificadores por tamaño de nave, `size_restriction`, mejoras de `component_set`) y los defines de T5001; extraído para 4.5.4 y 4.6.0 en `data/generated/`; pruebas con datos de muestra en `tests/fixtures/game-files/`; `GAME_FILES_EXTRACTOR.md`
  - Pregunta: aplazada hasta después de la versión 1.0 (dueño, 2026-12-03).
  - Respuesta: haz ya el extractor para esto y así se queda listo. Si en el futuro hacen falta más datos, se modifica el extractor (dueño, 2026-12-24).
  - Nota: solo para la última versión, 4.6.2, no para 4.5.4 ni 4.6.0 (dueño, 2026-12-24, T5908).
  - Nota: prueba manual al cerrarla: ejecuta `python tools/extract/extract_ship_sizes.py` sobre el juego instalado: en `data/generated/stellaris-pc-4.6.0/ship_sizes.json` cada sección del acorazado lista sus ranuras (p. ej. `BATTLESHIP_MID_L3` con 3 ranuras L) y el acorazado sus ranuras de núcleo; `python -m unittest discover -s tests/extract` pasa.
- [ ] **T5003** Archivos de datos de la página: `js/ship-data/<rulesetId>.js` para 4.5.4 y 4.6.0 (cascos, secciones, componentes con estadísticas, coste, mantenimiento, potencia, DLC e icono, defines), generados por un script desde `data/generated/` y registrados en `js/data-version.js` con su estado de verificación (como `js/tech-data/`); nombres oficiales del juego mediante `js/game-names/`
  - ❓ Bloqueada: aplazada hasta después de la versión 1.0 (dueño, 2026-12-03).
  - Respuesta: _pendiente_
  - Nota: prueba manual al cerrarla: ejecuta el script de T5003 dos veces: la segunda no cambia ningún archivo; `js/data-version.js` lista los datos del diseñador de las dos versiones con su estado de verificación.
- [ ] **T5004** Estructura de la página `shipyard.html` con el shell común (`js/page-shell.js`: cabecera, pie, idiomas), enlace en la cabecera de todas las páginas, metadatos (T2208) y selector de versión de datos como el de Architect (`planet-data-version-select`: versión actual por defecto, recordada, y al cambiarla se recargan los datos); interfaz en es/en/jp; `README.md`
  - ❓ Bloqueada: aplazada hasta después de la versión 1.0 (dueño, 2026-12-03).
  - Respuesta: _pendiente_
  - Nota: prueba manual al cerrarla: abre `shipyard.html` desde la cabecera de cualquier página: sale la página con el selector de versión en 4.6.0; elige 4.5.4, recarga y sigue en 4.5.4; pulsa EN y JP y los textos cambian.
- [ ] **T5005** Diseñador de naves: elegir el casco (tamaño de nave), una sección para cada posición, un componente para cada ranura (solo los que caben en el tamaño de la ranura y en el casco, con el DLC marcado) y los componentes de núcleo; iconos de componentes de StellarisAssets; panel de estadísticas como el del juego: tiempo de construcción, coste, mantenimiento, balance de potencia (aviso si es negativo), casco, blindaje, escudos, evasión, velocidad, daño por día por tipo, alcance, sensores, camuflaje y la potencia de flota de T5008; lo que no se modela, dicho; móvil, teclado y lectores de pantalla; es/en/jp y pruebas
  - ❓ Bloqueada: aplazada hasta después de la versión 1.0 (dueño, 2026-12-03).
  - Respuesta: _pendiente_
  - Nota: prueba manual al cerrarla: en `shipyard.html` elige Acorazado, la sección media de 3 ranuras L y artillería cinética en cada una: las ranuras solo ofrecen armas de su tamaño y el panel muestra el coste en aleaciones, el mantenimiento, la potencia (en rojo si falta reactor) y el daño por día.
- [ ] **T5013** Interfaz del diseñador de naves exactamente igual que la del juego en las partes de estadísticas y de componentes (dueño, 2026-12-26): misma disposición, ranuras, iconos, colores, textos y orden de los datos que el diseñador de naves de Stellaris; la imagen 3D de la nave no se reproduce: en su sitio va una imagen fija provisional que no cambia con el diseño
  - Nota: concreta el aspecto del panel de estadísticas y de los componentes de T5005.
  - Nota: la referencia es la interfaz del juego instalado (última versión): sus archivos de interfaz y capturas del diseñador; no inventar lo que no se vea ahí.
  - ❓ Bloqueada: aplazada con el diseñador hasta después de la versión 1.0 (dueño, 2026-12-03).
  - Respuesta: _pendiente_
  - Nota: prueba manual al cerrarla: abre el mismo diseño en `shipyard.html` y en el juego: las estadísticas y los componentes se ven igual y en el mismo orden; al cambiar de casco o de componentes, la imagen de la nave no cambia.
- [ ] **T5006** Compartir un diseño por enlace: el diseño (versión de datos, casco, secciones, componentes) codificado en el hash de la URL, lo bastante corto para pegarlo en Discord; botón «Copiar enlace»; al abrir el enlace se recupera el diseño en su versión, y los ids que ya no existen en esa versión salen como aviso, no se pierden en silencio; pruebas
  - ❓ Bloqueada: aplazada hasta después de la versión 1.0 (dueño, 2026-12-03).
  - Respuesta: _pendiente_
  - Nota: prueba manual al cerrarla: diseña un crucero en `shipyard.html`, pulsa «Copiar enlace» y ábrelo en otra pestaña: sale el mismo diseño en la misma versión; cambia a mano un componente del enlace por uno inexistente: sale un aviso con el hueco vacío.
- [ ] **T5007** Diseñador de flotas: el límite de mando de la flota (campo numérico, 50 por defecto) y filas «N naves del diseño X» (diseños hechos en el diseñador de naves o abiertos desde un enlace); límite de mando usado, con aviso si se supera; totales: coste por recurso, mantenimiento mensual, capacidad naval usada, tiempo de construcción con 1, 4, 8 y 12 astilleros (reglas de T5001), casco, blindaje y escudos totales, daño por día por tipo, velocidad de la nave más lenta y potencia de flota (T5008); la flota entera también se comparte con un enlace; es/en/jp y pruebas
  - ❓ Bloqueada: aplazada hasta después de la versión 1.0 (dueño, 2026-12-03).
  - Respuesta: _pendiente_
  - Nota: prueba manual al cerrarla: en el diseñador de flotas pon límite de mando 60, 10 corbetas de un diseño y 5 cruceros de otro: marca 10 + 20 = 30 de 60 y muestra el coste total, el mantenimiento y el tiempo de construcción con 1, 4, 8 y 12 astilleros (con 1 el más largo); con 20 cruceros sale el aviso de límite superado.
- [ ] **T5008** Estimación de la potencia de flota con la fórmula de los defines de T5001, por nave y por flota: implementarla, compararla con valores del juego (diseños con la potencia que muestra el juego, al menos uno por tipo de arma y de casco) y anotar la diferencia; si no se acerca lo suficiente, mostrarla como «estimada» con su fórmula en un panel «i», u ocultarla (decide el dueño)
  - ❓ Bloqueada: aplazada hasta después de la versión 1.0 (dueño, 2026-12-03).
  - ❓ Bloqueada (solo la comprobación): el dueño da valores de potencia de flota del juego de unos cuantos diseños (capturas del diseñador o de una flota con el mismo diseño).
  - Respuesta: _pendiente_
  - Nota: prueba manual al cerrarla: abre en `shipyard.html` el enlace de uno de los diseños de prueba: su potencia de flota coincide con la del juego (o con la diferencia anotada en la sección de Shipyard del DDW), y el panel «i» explica la fórmula.
- [ ] **T5009** Revisión del diseñador: área de pruebas `tests/smoke/shipyard.py` (las dos versiones, las dos partes, enlaces, idiomas, sin errores de consola), la página en la prueba de todas las páginas (T2204), presupuesto de carga (`tests/load-budget.mjs`), móvil a 320 px y accesibilidad como en T2206
  - ❓ Bloqueada: aplazada hasta después de la versión 1.0 (dueño, 2026-12-03).
  - Respuesta: _pendiente_
  - Nota: prueba manual al cerrarla: ejecuta `BLOCK_REMOTE=1 python tests/policies-smoke.py`: las líneas «shipyard: …» y «all pages (es/en/jp): shipyard.html» pasan; `node tests/load-budget.mjs .` lista la página y termina con «problems 0».
- [ ] **T5010** Integración: el resumen del diseñador en la página de inicio (`welcomeHtml`, borrador en T4902) y su enlace, `README.md` (tabla de estructura y sección propia) y, opcionalmente (dueño), los artículos de diseño de naves de la wiki enlazados al diseñador cuando el dueño tenga sus diseños como enlaces
  - ❓ Bloqueada: aplazada hasta después de la versión 1.0 (dueño, 2026-12-03).
  - Respuesta: _pendiente_
  - Nota: prueba manual al cerrarla: abre `index.html`: el resumen de Shipyard sale con los demás y su enlace abre `shipyard.html`.
- [ ] **T5012** Diseños de nave y de flota interactivos en los artículos de la wiki, solo de lectura (dueño, 2026-12-26): un artículo incrusta un diseño de nave o de flota hecho por el dueño y guardado en la propia web, y el lector lo ve con la interfaz del diseñador (T5013) y puede consultarlo, pero no cambiarlo. A futuro sustituye a las capturas del juego de los artículos de naves y flotas
  - Nota: también resuelve el feedback F3 de los revisores (dueño, 2026-12-05): los diseños salen en el idioma de la página, cosa que una captura fija no puede hacer.
  - Nota: por decidir al hacerla: cómo guarda el dueño un diseño en la web (p. ej. un archivo de datos con el código del enlace de T5006 y T5007) y cómo lo cita un artículo de `js/content.js`.
  - ❓ Bloqueada: aplazada con el diseñador hasta después de la versión 1.0 (dueño, 2026-12-05).
  - Respuesta: _pendiente_
  - Nota: prueba manual al cerrarla: abre un artículo con un diseño de nave y otro de flota incrustados: se ven como en el diseñador, se pueden consultar los datos de cada componente, no se puede cambiar nada, y con EN y JP cambian de idioma.

## 52 · Testellaris: preguntas nuevas de 4.6, con combate (dueño, 2026-12-04)
Preguntas nuevas para el banco 4.6.0 en las cuatro categorías (Ingeniería, Física, Sociedad, Unidad) y los cinco niveles. **El combate es la prioridad**: es uno de los temas principales del canal de YouTube del dueño y el banco casi no pregunta por él (258 preguntas de `ships`, casi todas datos de componentes: tipo de daño, mejora, tecnología, alcance; casi nada de cómo funciona una batalla o una guerra). Mismas reglas que la sección 44 (`TESTELLARIS_GDD.md` §5): es/en/jp con los nombres oficiales del juego, con palabras propias, fuente citada y categorías equilibradas.
- [ ] **T5201** Preguntas de combate de los archivos del juego 4.6.0: unas 400, al menos 20 por categoría y nivel, en un tema nuevo `combat` (validador, GDD §5; las preguntas de `ships` se quedan)
  - Temas: daño contra escudos, blindaje y casco, penetración y endurecimiento; precisión, seguimiento y evasión; alcance y ordenadores de combate; tamaños de nave, secciones y funciones; naves de ataque, misiles y defensa de punto; retirada, huida y FTL de emergencia; límite de mando de la flota y capacidad naval; bases estelares y plataformas de defensa; ejércitos, invasiones y bombardeo orbital; objetivos de guerra, casus belli y cansancio bélico; combate contra crisis, guardianes y fauna espacial.
  - **Diseño de flotas y cómo combatir cada crisis (dueño, 2026-12-04)**, una buena parte de las preguntas: qué armas, defensas, tamaños de nave y ordenadores de combate van juntos en una flota y para qué sirve cada uno; qué diseño contrarresta qué flota enemiga; qué llevar contra las amenazas de mitad de partida (Gran Kan, Tempestad Gris…) y las crisis de final de partida (Plaga Prethoryn, Invasores Extradimensionales, Contingencia, Reina Sintética…), y por qué. La respuesta correcta tiene que salir de los archivos (las armas y defensas de las naves de la crisis en `common/global_ship_designs` y sus componentes), para que solo una de las cuatro sea correcta; la explicación dice por qué funciona.
  - Más preguntas sobre cómo funciona el combate y qué elección contrarresta cuál que cifras sueltas. Por categoría: Ingeniería, las cifras; Física, la mecánica; Sociedad, ejércitos, comandantes y las éticas, principios y políticas de guerra; Unidad, tradiciones, ventajas de ascensión y los enemigos de la galaxia.
  - Fuentes: `data/generated/stellaris-pc-4.6.0/` (`ship_components.json`, `ship_sizes.json`, `technologies.json`, `leader_traits.json`…) y, para lo que el extractor aún no lee (`common/` `defines`, `section_templates`, `ship_behaviors`, `bombardment_stances`, `armies`, `war_goals`, `casus_belli`, `starbase_*`), ampliar el extractor o mirar el juego instalado a mano y citar archivo y clave. Los artículos de naves y flotas de `js/content.js` ayudan a elegir temas, pero no son fuente.
  - Nota (2026-12-16): hecho con los datos de 4.6.0 ya extraídos: 473 preguntas `combat` (de 20 a 24 por categoría y nivel; `tools/testellaris/q_combat.py`, GDD §5.5). Hecho también el extractor `tools/extract/extract_combat.py` (ejércitos, bombardeo, objetivos de guerra y casus belli, bases estelares, diseños de las naves de las crisis y rasgos de flota de los comandantes), pero sin sus datos. Falta: las preguntas de esos datos, entre ellas qué flota llevar contra cada crisis.
  - Pregunta: el juego instalado ya es la versión 4.6.2 (Steam lo actualizó), así que de él no salen datos de 4.6.0. ¿Extraigo ejércitos, guerra, bases estelares y diseños de las crisis de 4.6.2 y los uso en el banco 4.6.0 (diciendo que vienen de 4.6.2), o preparo una versión 4.6.2 completa (datos y banco nuevos), o lo dejo así?
  - Respuesta: siempre los datos de la última versión disponible (dueño, 2026-12-24, respuesta a T5701): las preguntas que faltan salen de 4.6.2, en el banco 4.6.2 de la sección 62. Hacerla después de la sección 62.

## 53 · Wiki: feedback de los revisores, segunda ronda (dueño, 2026-12-05)
Feedback de dos revisores sobre los artículos de la wiki de `js/content.js` (primero es; en/jp donde el artículo está traducido, como el resto de `content.js`).
- [ ] **T5301** «Diseño de naves mecánicas»: un botón «i» en cada diseño a partir de la fragata que abre una nota breve sobre cómo usar esa nave (estrategia, dónde y contra qué, casos típicos). Crear el bloque de nota «i» reutilizable de `content.js` (usable con teclado y en móvil, como los paneles «i» de Architect)
  - ❓ Bloqueada: el dueño escribe la nota en español de cada diseño (confirmado por el dueño, 2026-12-05; como T4701); el bloque se puede hacer antes con una nota de ejemplo.
  - Respuesta: _pendiente_
- [ ] **T5302** «Diseño de flota mecánica» → Mitad de juego → Solo cruceros habla de hangares, pero «Diseño de naves mecánicas» no tiene ningún crucero con hangar: añadir el diseño de crucero con hangar (componentes de los archivos del juego 4.6.0) o ajustar el texto a los diseños que hay
  - Modelo: sonnet
  - ❓ Bloqueada: el dueño elige: añadir el diseño (y su captura) o cambiar el texto.
  - Respuesta: _pendiente_
- [ ] **T5304** Mismo artículo: el porcentaje de cada unidad en cada flota (p. ej. 60 % Aguijones, 40 % Tejedores), junto a la composición
  - Modelo: sonnet
  - ❓ Bloqueada: el dueño da los porcentajes.
  - Respuesta: _pendiente_
- [x] **T5305** Escribir el artículo «Diseño de flota de fauna espacial» (ahora es un TO DO con el contenido del artículo de flota mecánica)
  - Modelo: sonnet
  - Hecho (2026-12-26): el dueño pidió a Claude que lo escribiera. Flotas de fauna propia por etapa de partida (amebas, cristales, cutoloides, gusanos, bueyes ballena), cómo conseguirla y potenciarla, contra quién usarla y defensas; cifras y nombres de los archivos 4.6.2. Solo en español (en/jp vacíos hasta la traducción). Las composiciones no están probadas en partida: las revisa el dueño.
- [ ] **T5306** «Flotas contra las crisis»: una imagen de cada diseño recomendado
  - Modelo: sonnet
  - ❓ Bloqueada: el dueño da las capturas (como T2210).
  - Respuesta: _pendiente_
- [ ] **T5307** Texto de la wiki a partir del feedback de Discord (dueño, 2026-12-05): (a) las corbetas con láseres también son buenas contra la fauna espacial cuando el imperio no tiene drones mineros; (b) las fragatas con autocañones y posquemadores son más fuertes que el diseño de fragata actual: cambiar el diseño y su texto (confirmado por el dueño); (c) el módulo Nemesis M en corbetas es una de sus opciones más fuertes. Cada punto en el artículo donde encaje, comprobado con los archivos de componentes de 4.6.0
  - Modelo: sonnet
  - Nota: la captura de la nueva fragata espera al dueño o al diseñador (T5012).
  - ❓ Bloqueada: no existe ningún componente «Nemesis M» en los archivos 4.6.0 (ni en component_templates ni en la localización; «Nemesis» solo es el DLC). ¿Cómo se llama en el juego el módulo del punto (c)? Y para (b): ¿qué autocañones y posquemadores exactos lleva la nueva fragata (los diseños son capturas)? Para (a) falta saber en qué artículo va (flotas mecánicas o de fauna espacial).
  - Respuesta: _pendiente_

## 56 · Architect: feedback de los revisores (dueño, 2026-12-05)
- [ ] **T5603** Plantillas de planeta: planetas preparados para un objetivo (mundo de investigación, forja de aleaciones, comercio, comida, etc.) que el usuario carga en Architect y adapta, como guía visual para especializar mundos. Plantillas hechas en Architect con los datos de 4.6.0 y guardadas como la biblioteca de planetas (`js/planet-library.js`); sustituye la idea del «asesor» (D10)
  - ❓ Bloqueada: el dueño decide la lista de plantillas y comprueba que cada una es óptima antes de publicarla.
  - Respuesta: _pendiente_
- [x] **T5614** Architect: modelar tecnologías y tradiciones como decidió T5607 (GDD §10.2), con los datos de la última versión: todas las tecnologías investigadas salvo las que piden algo especial y las repetibles; casillas de árboles de tradiciones completados (máx. 7, con sus restricciones de ética, autoridad y exclusiones); los edictos, políticas y demás requisitos de tradición dependen de esas casillas; con pruebas
  - Nota: hecho (2026-12-24): 30 árboles de 4.6.2 en `js/tradition-data.js` (`build_tradition_data.py`), reglas en `js/tradition-rules.js` (máx. 7 por `@max_tradition_trees`; una sola senda de ascensión porque cada ventaja de senda prohíbe las otras; las ventajas de ascensión no se modelan y no bloquean); `has_tradition` y `has_technology` son reglas en el extractor (las tecnologías de evento y repetibles no cuentan; las que tienen `potential` cuentan si se cumple). Falta pasarlo al DDW.
- [x] **T5615** Architect, importar partida guardada, fase 1 (T5608, GDD §10.3): cargar un `.sav` de la versión de datos actual y rellenar la pestaña Imperio (éticas, autoridad, principios, origen, especie, tecnologías y tradiciones de T5614…); un lector por versión de datos (el de 4.6.2 primero) que se conserva al añadir versiones nuevas; lo que no se pueda leer se dice al usuario; con pruebas
  - Nota: hacerla después de T5614.
  - Hecho (2026-12-25): apartado «Importar partida guardada» en la pestaña Imperio. `js/save-file.js` abre el `.sav` (zip) en el navegador; `js/save-readers/stellaris-pc-4.6.2.js` lee el imperio del primer jugador con las claves de `keys-stellaris-pc-4.6.2.js` (`build_save_keys.py`); `js/save-import.js` lista los lectores y solo acepta partidas 4.6.2. Se carga como borrador con el nombre de la partida; un árbol cuenta si está completo; las tecnologías no se importan (Architect cuenta todas). Nómada sale del origen. Las tradiciones y edictos solo se han probado con datos añadidos a la copia (las partidas del dueño son del 2200.01.01) con el formato de las partidas 4.4.6. Falta pasarlo al DDW.
  - Pregunta: para escribir y probar el lector de 4.6.2 hace falta una partida guardada de 4.6.2, y todas las del equipo son de versiones anteriores (la más nueva es 4.4.6, del 2026-09-09; ninguna 4.5 ni 4.6 en `Documentos/Paradox Interactive/Stellaris/save games`). ¿Puedes jugar unos meses en 4.6.2 y guardar una partida normal (mejor no ironman), con un imperio de varias tradiciones y planetas con distritos, edificios y designación, y decirme su nombre? Solo se lee, no se cambia.
  - Respuesta: el dueño guardó dos partidas de 4.6.2 (Corona Borealis v4.6.2, 2200.01.01) en `Documentos/Paradox Interactive/Stellaris/save games/`: `imperiodedeviluke_521517152/2200.01.01.sav` y `semillasestelaresdecthulhu2_888648999/2200.01.01.sav` (dueño, 2026-12-24). Leerlas sin modificarlas; para las pruebas, usar copias o extractos pequeños en `tests/fixtures/`.
- [x] **T5616** Architect, importar partida guardada, fase 2 (T5608): elegir un planeta del imperio importado y rellenar cuerpo celeste, tamaño, distritos, edificios, zonas, designación y población con el mismo lector de versión; con pruebas
  - Hecho (2026-12-25): tras importar el imperio, el apartado lista sus colonias; «Cargar planeta» elige el cuerpo celeste por la clase del planeta y `js/save-planet.js` pone tamaño, niveles de distritos (el que tiene zona de gobierno es el urbano), especializaciones, edificios por posición, nivel del capital, designación, civiles y trabajos ocupados; lo que no encaja se lista. Los yacimientos, bloqueadores y modificadores no se importan. Las designaciones de capital no están en Architect. Las partidas del dueño no tienen zonas en distritos de recursos: eso solo se ha probado con datos inventados en la prueba. Falta pasarlo al DDW.
  - Pregunta: igual que T5615: necesita una partida guardada de 4.6.2 (ver la pregunta de T5615; con la misma partida bastan las dos).
  - Respuesta: el dueño guardó dos partidas de 4.6.2 (Corona Borealis v4.6.2, 2200.01.01) en `Documentos/Paradox Interactive/Stellaris/save games/`: `imperiodedeviluke_521517152/2200.01.01.sav` y `semillasestelaresdecthulhu2_888648999/2200.01.01.sav` (dueño, 2026-12-24). Leerlas sin modificarlas; para las pruebas, usar copias o extractos pequeños en `tests/fixtures/`.

## 57 · Árbol de tecnologías: por qué las tecnologías peligrosas son peligrosas (dueño, 2026-12-06)
- [x] **T5701** En la ficha de cada tecnología peligrosa de `tech-tree.html` (T3201), un botón de spoiler (cerrado por defecto, usable con teclado y en móvil) que muestra por qué es peligrosa: qué puede desencadenar (p. ej. una crisis o una cadena de eventos) y en qué condiciones, sacado de los archivos del juego (eventos, desencadenantes de crisis, comprobaciones de `is_dangerous`) de cada versión de datos; textos en es/en/jp (`js/i18n-tech-tree.js`) y nombres oficiales del juego. Con prueba
  - Si los archivos del juego no dicen el porqué de alguna tecnología, añadir una tarea con `❓ Bloqueada` para el dueño en vez de inventarlo.
  - Nota (2026-12-24): lo extraído de 4.6.0 no basta. `events.json` solo guarda el `trigger` de cada evento (no `immediate` ni los efectos) y no hay `on_actions`: de las 52 tecnologías peligrosas solo salen 3 eventos (`fallen_empires_tasks.20` y `machine_age.3120` con Trabajadores sintéticos, `astral_rift.3060` que solo las ofrece) y los activadores de `scripted_triggers.json` (`is_valid_target_fe_stop_ai`, `just_researched_fe_tech`…); lo que desencadena las crisis (Invasores extradimensionales, Contingencia, levantamiento de las máquinas) está en bloques que el extractor no lee. Los datos de 4.5.4 no tienen eventos. El juego instalado ya es 4.6.2 (como en T5201), y los archivos crudos de 4.6.0 y 4.5.4 ya no están.
  - Pregunta: para explicar el peligro hay que leer de nuevo los archivos del juego (eventos completos y `common/on_actions`), y el juego instalado es 4.6.2. ¿Los leo de 4.6.2 y los muestro en las fichas de 4.6.0 y 4.5.4 diciendo que vienen de 4.6.2, los muestro solo en una futura versión de datos 4.6.2, o esperamos a tener los archivos de 4.6.0?
  - Respuesta: siempre los de la última versión disponible (dueño, 2026-12-24): leer 4.6.2 y mostrarlo en la versión de datos 4.6.2 (sección 62). Hacerla después de la sección 62.
  - Hecho (2026-12-24): `js/tech-danger-data.js` con 50 de las 52 tecnologías peligrosas de 4.6.2 (alzamiento de las máquinas, Contingencia, encargo y opinión de los Imperios caídos, inicio temprano de la crisis, Portales-L y tesis de Cosmogénesis), con los archivos del juego que lo dicen; 4.6.0 y 4.5.4 remiten a 4.6.2.
- [ ] **T5702** Explicar por qué son peligrosas Teoría omega (`tech_akx_worm_3`) y Campañas existenciales (`tech_existential_campaigns`) en el spoiler de T5701
  - ❓ Bloqueada: en los archivos de 4.6.2 solo tienen `is_dangerous = yes`: `tech_akx_worm_3` solo desbloquea un edificio y la automatización de la cadena del gusano, y `tech_existential_campaigns` el casus belli «Expulsión existencial»; no encontré ningún evento ni crisis que desencadenen. ¿Pongo eso como motivo, escribes tú el porqué, o se queda el aviso «los archivos del juego no dicen qué desencadena»?
  - Respuesta: _pendiente_

## 59 · Decisiones pendientes del dueño (dueño, 2026-12-10)
Pasadas de `DECISIONS_TO_REVIEW.md` al migrar al flujo global. Cuando el dueño responde, la respuesta va al GDD de la herramienta y se hace el cambio. Las menciones antiguas a `DECISIONS_TO_REVIEW.md` en el código y los documentos se refieren a su texto completo: `git show cea40c6:DECISIONS_TO_REVIEW.md`.
- [x] **T5901** Página de privacidad (T4304): añadir el responsable del tratamiento y la base legal (el contacto ya está puesto)
  - Nota: sus textos son borradores, no asesoramiento legal.
  - Pregunta: ¿quién es el responsable del tratamiento y cuál es la base legal?
  - Respuesta: no entiendo. Yo como creador de la web? El servicio de Vercel que usa? O quien? (dueño, 2026-12-24)
  - Pregunta: el responsable del tratamiento es quien decide para qué se guardan los datos: tú, como dueña de la web (nombre o alias y el contacto que ya está); Vercel y MongoDB solo son encargados que alojan los datos. Base legal propuesta: el consentimiento (quien envía su nombre al salón de la fama lo hace porque quiere). ¿Pongo tu nombre o un alias, y el consentimiento como base legal?
  - Respuesta: responsable: el alias «Ignis» (Ignis Stellaris), con su canal de YouTube (https://www.youtube.com/@IgnisStellaris) y demás enlaces del canal además del contacto; base legal: el consentimiento (dueño, 2026-12-24)
- [x] **T5902** Filtro de palabras del salón de la fama (T4302): dejar definitiva la lista provisional de `api/_lib/blocked-words.js`
  - Nota: falso positivo conocido: los nombres que contienen «disputa».
  - Pregunta: el dueño revisa la lista y dice qué palabras quitar o añadir.
  - Respuesta: ACEPTADO (dueño, 2026-12-24)
- [x] **T5903** Architect, cola de construcción (T2601): mostrar el tiempo de construcción en paralelo según cuántos edificios y distritos construye un planeta a la vez
  - Nota: no está en los archivos del juego; sin ese dato, Architect solo da el total de construirlos uno tras otro.
  - Pregunta: ¿cuántos edificios y distritos construye un planeta a la vez sin bonificaciones? (comprobar en el juego)
  - Respuesta: Se contruye de 1 en 1. Excepciones: Natura construye de 5 en 5. Hay algunas Arcas de Nomads que puede costruir de más de 1 en 1. Un nuevo principio del ultimo DLC Willpower amplia también a 2 edificios en paralelo. (dueño, 2026-12-24)
- [x] **T5904** Architect, mano de obra automatizada y velocidad de construcción (T5117): confirmar o corregir cómo las combina el motor
  - Nota: los archivos no lo dicen. Architect entiende que los empleos automatizados no reciben la eficiencia de empleo de los pops y que +15 % de velocidad de construcción divide el tiempo entre 1,15.
  - Pregunta: ¿es lo que muestra el juego?
  - Respuesta: Correcto. los empleos automatizados no reciben la eficiencia de empleo de los pops. +15 % de velocidad de construcción divide el tiempo entre 1,15 (dueño, 2026-12-24)
- [x] **T5905** Guía de crecimiento de naves biológicas (T2533): corregir el aura del Gigante y comprobar los costes totales de naves
  - Nota: la guía da +3 de crecimiento por el aura del Gigante; en los archivos de 4.6.0 el aura que pueden montar las naves biológicas da +2 (la de +3 es solo de las arcanaves). Los costes totales dependen de los diseños de las capturas.
  - Pregunta: ¿se corrige la guía a +2? ¿Los costes de los diseños de las capturas son correctos?
  - Respuesta: Se deja como está y lo corrijo yo a mano. Pero apunta lo de las arcanaves si no está mencionado. (dueño, 2026-12-24). Lectura de Claude: la guía no se toca; solo comprobar si menciona las arcanaves (Nomads) y, si no, añadir una tarea para que el dueño lo escriba.
- [ ] **T5907** Testellaris, DLC de algunas preguntas (T4402, T4404–T4406): corregir las etiquetas de DLC equivocadas
  - Nota: las preguntas del Velo y psiónicas están marcadas como juego base, y el DLC de algunos modificadores, puestos del consejo y paragones se dedujo. Una etiqueta equivocada muestra la pregunta a jugadores sin ese DLC.
  - ❓ Bloqueada: el dueño comprueba en el juego el DLC de esas preguntas.
  - Respuesta: _pendiente_
- [x] **T5908** Testellaris 4.5.4 (T4408): decidir si el banco 4.5.4 deja de hacer las 17 preguntas de la wiki que se quitaron del banco 4.6.0 (`DROPPED` en `tools/testellaris/wiki_checked_460.py`)
  - Nota: se quitaron porque los archivos ni las confirman ni las contradicen.
  - Pregunta: ¿se quitan también del banco 4.5.4?
  - Respuesta: Si, aunque de normal, no quiero que hagas mantenimiento ni tengas en cuenta preguntas o datos antiguos. Centrate siempre en la última versión disponible siempre que sea posible (dueño, 2026-12-24)
- [x] **T5909** Principios que comparten casilla (T1504): separar o no las 11 casillas que juntan varios nombres (Pescadores / Máquinas marinas…)
  - Nota: algunos son principios distintos en el juego. Cambia el bingo y la lista de principios de Architect.
  - Pregunta: ¿se separan?
  - Respuesta: Si es posible separalos por tipo. Según autoridad, especie, etc. Así quizás queda más claro incluso cuando tienen el mismo icono o nombre. (dueño, 2026-12-24)
- [x] **T5910** Menú de la cabecera (T5011): con cinco enlaces ocupa dos líneas entre unos 700 y 900 px de ancho
  - Pregunta: ¿se deja así o se cambia? Si se cambia, ¿cómo?
  - Respuesta: A partir de ese ancho, dividelo en las lineas que hagan falta pero repartiendo los enlaces entre sus lineas. Por ejemplo, ahora por debajo del ancho necesario, haces dos lineas con 3 enlaces centrados en cada linea (dueño, 2026-12-24)
- [x] **T5911** Iconos de la wiki (T4803): regla «como mucho una vez por línea»
  - Nota: se entendió por concepto, así que una línea que nombra tres tipos de arma muestra tres iconos.
  - Pregunta: ¿es por concepto (como ahora) o un solo icono por línea?
  - Respuesta: Puedes poner tantos iconos como se necesario sin límite siempre que tengan sentido. Si un arma siempre muestra su icono al ser nombrada, debe mostrarlo siempre en cualquier articulo de la wiki salvo excepciones explícitas. (dueño, 2026-12-24)
- [x] **T5912** Casilla provisional del bingo de DLC (T4602): elegir la imagen definitiva
  - Nota: el icono del juego solo mide 48 px y se ve borroso; el logotipo es nítido pero muy ancho.
  - Pregunta: ¿icono, logotipo u otra imagen?
  - Respuesta: No se como son los logotipos que dices. Muestrame uno a ver (dueño, 2026-12-24)
  - Pregunta: ejemplo enviado en el hilo (icono de 48 px y logotipo de Anniversary Portraits). Las casillas sin icono son 6 paquetes de retratos (Arachnoid, Horizon Signal, Anniversary Portraits, Rick the Cube, Stargazer, Vipra). ¿Icono del juego, logotipo u otra imagen?
  - Respuesta: dejar el icono del juego y mostrar las imágenes del bingo de DLC un poco más pequeñas para que no se vean tan pixeladas (dueño, 2026-12-24)
- [x] **T5913** Bingo de autoridades (T2406): casilla genérica «Alineamiento dictatorial» y nombre «Sin gobernante»
  - Nota: «Sin gobernante» es un nombre nuestro para la vacante (el juego no tiene texto para ella).
  - Pregunta: ¿se mantiene la casilla genérica junto a sus cuatro versiones de gobernante? ¿Se queda el nombre «Sin gobernante»?
  - Respuesta: No se cual dices. Pero ya que estamos, reorganizalos tambien por autoridad. Por ejemplo, en una linea sale democracia primero y luego sus autoridades avanzadas y así. Y de paso me indicas cuales son esas que dices que no las veo en el bingo (dueño, 2026-12-24)
  - Pregunta: la casilla es la autoridad cibernética «Alineamiento dictatorial» (dictatorial colectivista): hay una casilla genérica y cuatro según la clase del gobernante (funcionario, comandante, científico y vacante, que llamamos «Sin gobernante» porque el juego no le da nombre). ¿Se quedan las cinco o solo las cuatro? ¿Vale «Sin gobernante»? La reorganización por autoridad va en T5918.
  - Respuesta: se queda la casilla genérica y el nombre «Sin gobernante»; el dueño lo revisa luego en la web (dueño, 2026-12-24)
- [x] **T5914** Edificios ideológicos en español (T2531): arreglar «Ciudadela del Ideología», que viene así del texto del juego
  - Nota: arreglarlo necesita un nombre escrito a mano.
  - Pregunta: ¿se arregla? Si es así, ¿con qué nombre?
  - Respuesta: No se que edificio es, pasame más informacion para discernirlo. (dueño, 2026-12-24)
  - Pregunta: es la «Ciudadela de la Ideología» (Citadel of Ideology), edificio de gobierno del DLC Willpower (`25_forceofwill_buildings.txt`), del grupo de los edificios ideológicos (Instituto, Sanctum, Nexo…); el texto español del juego dice «Ciudadela del Ideología». ¿La llamamos «Ciudadela de la Ideología»?
  - Respuesta: sí, corregirlo a «Ciudadela de la Ideología» (dueño, 2026-12-24)
- [ ] **T5915** 21 imágenes sin usar (T2307): moverlas a `_to_delete/` si el dueño lo pide
  - Nota: en `img/`: `discord.png`, `twitch icon.png`, `youtube icon.png`, `Wallpaper banner.png`, `we want you.jpg`, `naves/Crucero portahangares con defensas de corto alcance.png`; en `img/ui/`: `blocker_frame_red`, `building_slot_bg`, `building_slot_used_bg`, `Colony_type_automated`, `Diplomacy_opinion`, `Diplomacy_restore_community`, `Faction_support`, `Focus_core`, `Focus_development`, `Job_clerk`, `Menu_icon_leaders`, `Menu_icon_technology`, `Menu_icon_traditions`, `No`, `Yes` (`.png`).
  - Pregunta: ¿se borran?
  - Respuesta: Dejalos en una carpeta que indique que no se usa pero que igual sirve más adelante. (dueño, 2026-12-24). Carpeta propuesta: `img/_unused/`, con un README de una línea que diga que no se usan.
- [ ] **T5916** Artículos solo en español (T2207): traducción humana al inglés y al japonés de `diseño-flotas-fauna-espacial`, `flotas-contra-crisis` y el oculto `lista-de-deseos-ignis`
  - Pregunta: el dueño da las traducciones humanas (o dice quién las hace).
  - Respuesta: Yo lo hago todo en español y tu en inglés y japonés cuando te diga (dueño, 2026-12-24)
  - Pregunta: esperando a que el dueño escriba los textos en español y pida la traducción al inglés y al japonés.
  - Respuesta: hacerlo ya: traducir al inglés y al japonés los tres artículos (con los nombres oficiales del juego) (dueño, 2026-12-24)
- [ ] **T5917** Revisión nativa de los borradores: textos de la interfaz en jp, pt, fr, de, ko, pl, ru y zh, preguntas de Testellaris en jp y textos del simulador en es
  - Nota: los nombres del juego ya son los oficiales.
  - Pregunta: el dueño organiza la revisión nativa y da las correcciones.
  - Respuesta: Usa los nombres oficiales del juego segun sus traducciones y eso lo doy por bueno porque no tengo revisores nativos para cada idioma. Pero las traducciones se tienen que hacer al final del lanzamiento cuando ya esté todo hecho y cerrado y decidido. (dueño, 2026-12-24)
  - Pregunta: aplazada al final del lanzamiento, cuando todo esté cerrado; entonces se usan los nombres oficiales del juego de cada idioma y se dan por buenos.
  - Respuesta: hacerlo ya: revisar los borradores de los ocho idiomas con los nombres oficiales del juego de cada idioma, que se dan por buenos (no hay revisores nativos) (dueño, 2026-12-24)
- [ ] **T5918** Bingo de autoridades: ordenar las casillas por autoridad base, una fila cada una (democrática y después sus autoridades avanzadas, oligárquica y las suyas…) (dueño, 2026-12-24, respuesta a T5913)
- [ ] **T5919** Architect, cola de construcción de los imperios nómadas: sumar la capacidad de la cola (`planet_building_capacity_add`) de los edificios y módulos de la nave arca (`00_arkship_colony_buildings.txt` +2/+3, `00_arkship_spinal_modules.txt` +4, `00_arkship_utility_modules.txt` +1) (encontrado en T5903)
- [ ] **T5920** Guía de crecimiento de naves biológicas (`js/content.js`, es/en/jp): mencionar que el aura de +3 de crecimiento (Feromonas de desarrollo) es solo de las arcanaves de Nomads y que la que montan las naves biológicas da +2 (archivos de 4.6.0) (encontrado en T5905)
- [ ] **T5921** Casillas con nombres alternativos de un mismo principio (encontrado en T5909): «Enjambre devorador / Terrávoro / Devorar natura», «Drones cordicépticos / Simbiontes cordicépticos», «Drones autónomos / Simbiontes autónomos» y «Sirviente descontrolado / Sirviente hospitalario»
  - Nota: T5909 separó los 7 grupos de principios distintos del juego (Pescadores / Máquinas marinas…). Estos 4 son un solo principio del juego que cambia de nombre según la especie u origen (litoide, Natura…), así que en Architect son uno.
  - ❓ Bloqueada: ¿se separan solo en el bingo (una casilla por nombre, con el mismo icono) o se quedan juntos?
  - Respuesta: _pendiente_
  - Nota: el dueño corrige la guía a mano (dueño, 2026-12-24); la guía no menciona las arcanaves.
  - ❓ Bloqueada: el dueño escribe el texto en español (después se traduce al inglés y al japonés).
  - Respuesta: _pendiente_

## 60 · Flujo global: DDW, README y créditos (dueño, 2026-12-10)
- [ ] **T6004** Completar `CREDITS.md`: licencia de los iconos de StellarisAssets, licencia o permiso de los dos proyectos de inspiración del árbol, y autor y licencia de las imágenes de `img/` y de las páginas de la wiki de Stellaris usadas como fuente
  - Modelo: sonnet
  - ❓ Bloqueada: no consta en el repositorio con qué licencia o permiso de Paradox se publican los iconos, ni de quién son las imágenes de `img/`. ¿Qué licencia o política de Paradox aplicas a los iconos y qué imágenes de `img/` no son tuyas (con autor y licencia)?
  - Respuesta: _pendiente_
- [ ] **T6005** Cambiar las referencias a los GDD (`PLANET_SIM_GDD.md`, `TECH_TREE_GDD.md`, `TESTELLARIS_GDD.md`, «GDD §…») de los comentarios del código, `styles.css`, `testellaris.html`, `README.md`, `GAME_FILES_EXTRACTOR.md` y `CREDITS.md` por el apartado del DDW que corresponda (`docs/DDW.md`); los GDD ya están en `_to_delete/` (T6001). `tasks-archive.md` y `reports/` se quedan como están
  - Modelo: sonnet

## 63 · Iconos de ranuras y papeles de nave (dueño, 2026-12-24)
El dueño ha puesto en StellarisAssets dos carpetas nuevas: `ship_slots/` (11 iconos de ranura: pequeña, mediana, grande, XL, titán, guiada, defensa de punto, hangar, auxiliar, común y WD) y `ship_role/` (9 iconos de papel de nave: artillería, brawler, buffer, carrier, debuffer, torpedos de energía, explosivo, gunship y screen). Pide usarlas en la web donde merezca la pena.
- [ ] **T6301** StellarisAssets: subir `ship_slots/` y `ship_role/` (hoy sin commit) con los nombres en minúsculas (`slot_small.png`, `ship_role_artillery.png`…), regenerar `StellarisAssetsFileTree.txt` y acreditarlas en `CREDITS.md`: buscar si salen de los archivos del juego (como el resto de iconos) o de la wiki; si no se sabe, preguntar al dueño con `❓ Bloqueada`
  - Modelo: sonnet
- [ ] **T6302** Wiki: poner el icono de su ranura (`ship_slots/`) junto a cada componente que se nombra en los artículos de diseño de naves y flotas (`js/content.js`, es/en/jp), según la ranura que ocupa en los archivos de 4.6.2; con pruebas en `tests/smoke/`
- [ ] **T6303** Wiki: en cada diseño de nave de los artículos, una imagen del papel de nave (`ship_role/`) en el que mejor encaja. El papel sale de los archivos de 4.6.2 si el juego lo define para ese diseño o sus secciones; si no, Claude lo propone y lo marca como propuesta en `manual-tests.md` para que el dueño lo confirme
- [ ] **T6304** Repasar el resto de la web (árbol de tecnologías, Testellaris, Architect, Shipyard provisional) y usar los iconos de ranuras y papeles donde aporten: por ejemplo en las fichas de tecnologías que desbloquean componentes o en las preguntas sobre componentes y papeles; lo que no merezca la pena, anotarlo en la tarea
