# Codex Ignis — tareas pendientes

> Progreso: **237 / 282 tareas (84%)**

Leyenda: `[ ]` pendiente · `[x]` hecha · ❓ espera tu decisión. Reglas: `~/.claude/CLAUDE.md` §7. Diseño de cada herramienta: su GDD (`PLANET_SIM_GDD.md`, `TECH_TREE_GDD.md`, `TESTELLARIS_GDD.md`). Secciones terminadas: `tasks-archive.md`. Pruebas manuales: `manual-tests.md`. El orden de las secciones es una propuesta.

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
**Aplazada (dueño, 2026-12-03):** la herramienta no entra en la versión 1.0 del sitio; solo se hizo T5011 (página provisional); T5001–T5010 esperan a después de la 1.0.
- [ ] **T5001** Sección de Shipyard en el DDW (pestaña «DDW» del Google Doc): alcance (las dos partes, sin simulación de combate), página `shipyard.html` (nombre y archivo según T5804), datos por versión, qué incluyen las estadísticas (valores base del casco, las secciones y los componentes; los modificadores de tecnologías, imperio y líderes fuera o como unas pocas entradas opcionales: decidirlo y anotarlo), formato del enlace, idiomas (según `LOCALISATION_PLAN.md`) y, desde los archivos del juego: cómo se calculan el tiempo de construcción, el coste y el mantenimiento de una nave, cómo construyen en paralelo varios astilleros (¿una nave por astillero a la vez?), el límite de mando (`COMMAND_LIMIT_BASE = 50` en `common/defines/00_defines.txt`) y la capacidad naval, y la fórmula de potencia de flota de los defines (`MILITARY_POWER_*`: `power = ((effective_health × damage_per_day) ^ 0.65) × 0.25` con los pesos de casco, blindaje, escudo, daño, penetración, seguimiento, alcance, misiles y defensa de punto); lo que necesite al dueño, como tarea nueva con `❓ Bloqueada`
  - ❓ Bloqueada: aplazada hasta después de la versión 1.0 (dueño, 2026-12-03).
  - Respuesta: _pendiente_
  - Nota: prueba manual al cerrarla: abre la sección de Shipyard del DDW: explica las dos partes, dice que no hay simulación de combate, qué estadísticas se calculan y cuáles no, el formato del enlace y, con el archivo del juego de cada dato, el tiempo de construcción, los astilleros en paralelo, el límite de mando y la fórmula de la potencia de flota.
- [ ] **T5002** Extractor: lo que el diseñador necesita y `ship_components.json` / `ship_sizes.json` aún no tienen: las ranuras de cada plantilla de sección (tamaños de ranura de arma S/M/L/X/T/G/H/P, ranuras de utilidad y auxiliares, su posición), las ranuras de núcleo de cada tamaño de nave (reactor, propulsores, sensores, motor FTL, ordenador de combate), qué tamaños de nave puede diseñar el jugador, los campos de componentes y secciones que faltan (modificadores por tamaño de nave, `size_restriction`, mejoras de `component_set`) y los defines de T5001; extraído para 4.5.4 y 4.6.0 en `data/generated/`; pruebas con datos de muestra en `tests/fixtures/game-files/`; `GAME_FILES_EXTRACTOR.md`
  - ❓ Bloqueada: aplazada hasta después de la versión 1.0 (dueño, 2026-12-03).
  - Respuesta: _pendiente_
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
- [ ] **T5012** Imágenes de diseños de la wiki en el idioma del lector (feedback F3 de los revisores, dueño, 2026-12-05): las imágenes de diseños de los artículos de naves y flotas salen del diseñador (generadas por idioma, o el artículo incrusta el diseño) en vez de capturas fijas del juego, para que sigan el idioma de la página
  - ❓ Bloqueada: aplazada con el diseñador hasta después de la versión 1.0 (dueño, 2026-12-05).
  - Respuesta: _pendiente_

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
- [x] **T5202** Preguntas de la wiki 4.6, todas las categorías y niveles: lo nuevo de 4.6 y los artículos que la copia 4.5.2 no tenía, empezando por el combate (Space warfare, Land warfare, Warfare, Ship, Ship designer, Weapon / Utility / Core components, Starbase, Orbital stations, Deep space citadel, Guardians, Spaceborne aliens, Crisis) para completar T5201. Primero convertir las páginas con `parser wiki`, y que el banco, su validador (`WIKI_DIR` en `tools/testellaris/question_bank.py`) y la frase de origen de la página distingan la copia 4.6 de la 4.5.2; datos comprobados con los de 4.6.0
  - Páginas (2026-12-04): 95 guardadas en `Codex Ignis Wiki/v4-6` como `.mhtml`, todas con su artículo; el dueño puede añadir más, se usan las que haya. `parser wiki/wiki_to_md.py` solo lee `.html`: hacer que lea también `.mhtml` (tomar la parte `text/html`; probado a mano con las 57 primeras, se convierten bien).
  - Solo 40 están verificadas para 4.6 por la wiki (37 dicen 4.5, el resto son más antiguas o no lo dicen): lo que dice un artículo se comprueba con los archivos de 4.6.0, y se deja fuera si lo contradicen.
  - Nota (2026-12-17): hecha la parte de combate. `parser wiki` lee `.mhtml` (95 páginas en `Codex Ignis Wiki/markdown/v4-6`); las fuentes de la wiki llevan `version: "4.6"`, el validador busca el artículo en esa copia y la página dice «wiki de Stellaris (4.6)». 70 preguntas `combat` (`tools/testellaris/wiki_46.py`) de Space warfare, Land warfare, Warfare, Ship, Starbase, Crisis, Guardians, Deep space citadel y Orbital stations, en las cuatro categorías y los cinco niveles. Lo que contradicen los datos de 4.6.0 se dejó fuera (lista en el archivo). El resto de artículos sigue en T5203.
- [x] **T5203** Más preguntas de la wiki 4.6 (sigue T5202): los artículos de combate que faltan (Ship designer, Weapon / Utility / Core components, Spaceborne aliens) y los demás artículos nuevos de la copia 4.6 que la 4.5.2 no tenía (68 en total: Diplomacy, Federation, Galactic Community, Megastructures, Nomads, Situations, Enclaves, Paragons…), todas las categorías y niveles, con las mismas reglas (`wiki_46.py`, `version: "4.6"`, datos comprobados con los de 4.6.0)
  - Nota (2026-12-17): 131 preguntas más en `wiki_46.py` (201 en total) de 44 de los 68 artículos, en las cuatro categorías y los cinco niveles, cada una en su tema (`combat`, `government`, `megastructures`, `events`, `crises`, `leaders`…). Fuera: lo que contradicen los datos de 4.6.0 y los artículos sin nada que preguntar (tutoriales, índices, páginas de DLC y listas largas); la lista está en el archivo.

## 53 · Wiki: feedback de los revisores, segunda ronda (dueño, 2026-12-05)
Feedback de dos revisores sobre los artículos de la wiki de `js/content.js` (primero es; en/jp donde el artículo está traducido, como el resto de `content.js`).
- [ ] **T5301** «Diseño de naves mecánicas»: un botón «i» en cada diseño a partir de la fragata que abre una nota breve sobre cómo usar esa nave (estrategia, dónde y contra qué, casos típicos). Crear el bloque de nota «i» reutilizable de `content.js` (usable con teclado y en móvil, como los paneles «i» de Architect)
  - ❓ Bloqueada: el dueño escribe la nota en español de cada diseño (confirmado por el dueño, 2026-12-05; como T4701); el bloque se puede hacer antes con una nota de ejemplo.
  - Respuesta: _pendiente_
- [ ] **T5302** «Diseño de flota mecánica» → Mitad de juego → Solo cruceros habla de hangares, pero «Diseño de naves mecánicas» no tiene ningún crucero con hangar: añadir el diseño de crucero con hangar (componentes de los archivos del juego 4.6.0) o ajustar el texto a los diseños que hay
  - Modelo: sonnet
  - ❓ Bloqueada: el dueño elige: añadir el diseño (y su captura) o cambiar el texto.
  - Respuesta: _pendiente_
- [x] **T5303** «Diseño de flota biológica» → Final de juego: la combinación en el título, p. ej. «Tejedores + Aguijones/Heraldos», porque el título es lo primero que se lee
  - Modelo: sonnet
- [ ] **T5304** Mismo artículo: el porcentaje de cada unidad en cada flota (p. ej. 60 % Aguijones, 40 % Tejedores), junto a la composición
  - Modelo: sonnet
  - ❓ Bloqueada: el dueño da los porcentajes.
  - Respuesta: _pendiente_
- [ ] **T5305** Escribir el artículo «Diseño de flota de fauna espacial» (ahora es un TO DO con el contenido del artículo de flota mecánica)
  - Modelo: sonnet
  - ❓ Bloqueada: el dueño escribe el contenido (o da las flotas para escribirlo).
  - Respuesta: _pendiente_
- [ ] **T5306** «Flotas contra las crisis»: una imagen de cada diseño recomendado
  - Modelo: sonnet
  - ❓ Bloqueada: el dueño da las capturas (como T2210).
  - Respuesta: _pendiente_
- [ ] **T5307** Texto de la wiki a partir del feedback de Discord (dueño, 2026-12-05): (a) las corbetas con láseres también son buenas contra la fauna espacial cuando el imperio no tiene drones mineros; (b) las fragatas con autocañones y posquemadores son más fuertes que el diseño de fragata actual: cambiar el diseño y su texto (confirmado por el dueño); (c) el módulo Nemesis M en corbetas es una de sus opciones más fuertes. Cada punto en el artículo donde encaje, comprobado con los archivos de componentes de 4.6.0
  - Modelo: sonnet
  - Nota: la captura de la nueva fragata espera al dueño o al diseñador (T5012).
  - ❓ Bloqueada: no existe ningún componente «Nemesis M» en los archivos 4.6.0 (ni en component_templates ni en la localización; «Nemesis» solo es el DLC). ¿Cómo se llama en el juego el módulo del punto (c)? Y para (b): ¿qué autocañones y posquemadores exactos lleva la nueva fragata (los diseños son capturas)? Para (a) falta saber en qué artículo va (flotas mecánicas o de fauna espacial).
  - Respuesta: _pendiente_

## 54 · Bingo: progreso guardado (dueño, 2026-12-05)
- [x] **T5401** Guardar en el navegador las casillas marcadas de cada bingo (`localStorage`, una clave por id de bingo de `js/bingo-data.js`) y recuperarlas al abrir la página; un botón «borrar» vacía el bingo actual. Actualizar las páginas de cookies y privacidad (`cookies.html`, `privacy.html`) si enumeran lo que guarda el sitio
  - Nota: hecho y probado (código, privacidad del 18-12-2026, README, `tests/smoke/bingo.py`); `cookies.html` no enumera lo que se guarda y no cambia. Solo falta pasarlo al DDW.
  - Pregunta: falta pasar al DDW: el bingo guarda en `localStorage` las casillas marcadas de cada bingo (clave `codex-ignis-bingo-<id>`, lista de ids; se borra al quedar vacío) y el botón «Borrar» desmarca sin confirmación el bingo visible
  - Respuesta: pasado al DDW, sección «Bingo» (dueño, 2026-12-18)

## 55 · Árbol de tecnologías: selección de DLC (dueño, 2026-12-05)
- [x] **T5501** El filtro de DLC de `tech-tree.html` (T3203) permite marcar y desmarcar cualquier conjunto de DLC (hoy: un DLC o todos), para que un jugador vea las tecnologías exactamente de los DLC que tiene; el juego base siempre incluido; la elección se guarda en el hash de la URL o en `localStorage`
  - Nota: hecho (propuesta de Claude, 2026-12-23): desplegable con una casilla por DLC, «Todos» y «Ninguno»; una tecnología se ve si están marcados todos sus DLC; los desmarcados se guardan en `localStorage` (`techTreeDlcOff`; la privacidad ya cita «las preferencias del árbol de tecnologías») y «Quitar filtros» no los toca. Falta pasarlo al DDW.

## 56 · Architect: feedback de los revisores (dueño, 2026-12-05)
- [x] **T5601** Una pestaña para todo lo que otro imperio construye en la colonia (dueño, 2026-12-05): hoy las sucursales tienen la pestaña Sucursales y las posesiones del dominador son una categoría cerrada del catálogo de edificios. Rediseñar la pestaña Sucursales como una sola pestaña con dos partes, cada una con su dueño y sus restricciones de los archivos del juego 4.6.0: **posesiones del dominador**, construidas por el dominador (cualquier imperio que pueda tener súbditos; el imperio de la colonia es su súbdito), y **sucursales**, construidas por una megacorporación (solo imperios corporativos; legales o con Herencia criminal, como hoy). Cada parte tiene los ajustes de su dueño (principios, etc.), sus límites de ranuras y sus edificios permitidos; las posesiones salen del catálogo. Arregla también el fallo del revisor: solo se podían elegir 3 posesiones, y pulsar una una y otra vez la quitaba y dejaba elegir otras dos de forma confusa (límite de los archivos del juego, interruptor claro). Se guarda con el planeta; los planetas guardados antiguos siguen cargando; GDD §5.2 y pruebas actualizados
  - Nota: hecho (2026-12-23): pestaña «Dominador y sucursales»; en español el juego llama «parcelas» a las posesiones (Límite de parcelas). Falta pasarlo al DDW.
- [x] **T5602** Las opciones que necesitan el imperio (designaciones, edificios y todo lo que requiere un origen, ética, principio o autoridad) están desactivadas hasta que la pestaña Imperio cumple el requisito, con el motivo al pasar el ratón o al tocar («necesita …, ponlo en la pestaña Imperio»); hoy algunas se pueden elegir y son incompatibles. Dejar más claro desde el primer uso que primero se configura el imperio (pestaña Imperio)
  - Nota: hecho (2026-12-23): lo que solo falla por el imperio sale desactivado con el motivo (los edificios, en un grupo cerrado de su categoría) y la pestaña Planeta avisa de configurar primero el imperio. Una regla que prohíbe algo («no gestalt») se cumple mientras el imperio no lo tiene, también sin configurar: bloquearlo cambiaba todo el uso con el imperio vacío. Falta pasarlo al DDW.
- [ ] **T5603** Plantillas de planeta: planetas preparados para un objetivo (mundo de investigación, forja de aleaciones, comercio, comida, etc.) que el usuario carga en Architect y adapta, como guía visual para especializar mundos. Plantillas hechas en Architect con los datos de 4.6.0 y guardadas como la biblioteca de planetas (`js/planet-library.js`); sustituye la idea del «asesor» (D10)
  - ❓ Bloqueada: el dueño decide la lista de plantillas y comprueba que cada una es óptima antes de publicarla.
  - Respuesta: _pendiente_
- [x] **T5604** Orígenes que faltan en Architect (solo está modelado Naturaleza salvaje, GDD §10): listar los orígenes con efectos en el planeta de los archivos de 4.6.0 (orígenes de `common/governments/civics`, los edificios, distritos y modificadores que añaden) y modelarlos uno a uno; Nómadas también en la lista
  - Nota: hecho (2026-12-24): lista en el GDD §10.1. Los 57 orígenes con nombre oficial se eligen en el panel Origen con sus requisitos de ética, autoridad y principios (`js/origin-data.js`, generado por `tools/extract/build_origin_data.py`); las condiciones `has_origin` de edificios, trabajos, designaciones y zonas son reglas reales; el modificador de planeta que el simulador ya sabe aplicar cuenta (Subterráneo: +10 % de mantenimiento). Lo demás de cada origen va en T5609. Falta pasarlo al DDW.
- [x] **T5605** Estudio (GDD §10) de lo que haría falta para modelar dos cosas que Architect deja fuera y que cambian la producción del planeta (dueño, 2026-12-05: solo estas dos): las tecnologías con modificadores de eficiencia de empleo y de producción (hoy solo cuentan las de vivienda) y las tradiciones. Para cada una: los archivos del juego implicados, el tamaño del trabajo y cómo elegirlas en la pestaña Imperio. Resultado: una propuesta por punto para el dueño
  - Nota: hecho (2026-12-23): estudio en el GDD §10.2 con una propuesta por punto; las decisiones van en T5607. Falta pasarlo al DDW.
- [x] **T5606** Estudio: leer una partida guardada de Stellaris (`.sav`, un zip con `gamestate`) para rellenar el imperio y un planeta en Architect: qué se puede leer, cada cuánto cambia el formato entre versiones, cuánto cuesta mantenerlo y el tamaño de los archivos en el navegador. Resultado: un informe con una propuesta de sí o no para el dueño, sin código
  - Nota: hecho (2026-12-23): informe en el GDD §10.3 (leído sin tocar las partidas del dueño, todas de 4.4.6); propuesta: sí, en dos fases (primero el imperio, luego un planeta). La decisión va en T5608. Falta pasarlo al DDW.
- [x] **T5607** Decidir las propuestas del estudio T5605 (GDD §10.2) antes de modelar tecnologías y tradiciones
  - Pregunta: tecnologías: ¿A (todas investigadas, solo el nivel de las 3 repetibles; recomendada) o B (una casilla por tecnología)? Tradiciones: ¿árboles enteros (máx. 7; recomendada) o una casilla por tradición? Y al poder elegirlas, ¿los edictos y políticas que piden una tradición dejan de contar como cumplidos?
  - Respuesta: tecnologías: cuentan todas como investigadas, menos las que piden algo especial y las repetibles. Tradiciones: indicar qué árboles están completos y cuáles no, como mucho 7 por imperio, con sus límites y restricciones activos y comprobados (dueño, 2026-12-24). Por tanto, los edictos y políticas que piden una tradición solo cuentan si su árbol está marcado (lectura de Claude de «restricciones activas»).
- [x] **T5608** Decidir el informe T5606 (GDD §10.3): importar el imperio y un planeta desde una partida guardada
  - Pregunta: ¿en dos fases (primero el imperio, luego un planeta; recomendado)? ¿Solo partidas de la versión de datos actual (4.6.0) o también importar lo que coincida de versiones anteriores?
  - Respuesta: sí, en dos fases, y solo partidas de la versión de datos actual; para cada versión futura se añade un lector de partidas propio y los anteriores se guardan, no se borran (dueño, 2026-12-24).
- [x] **T5609** Mecánicas propias de los orígenes en Architect que T5604 deja fuera (GDD §10.1), de los archivos de 4.6.0: distritos máximos y vivienda de Subterráneo, distritos y empleos de hábitat de Moradores del vacío (y `origin_void_machines`), habitabilidad volcánica de Gigante roja, mantenimiento reducido de `origin_nomadic_purger`, los orígenes de 4.6.0 sin nombre oficial en `js/game-names/` (hoy no se ofrecen), yacimientos y niveles de vida que piden un origen, y que un origen nómada exija un imperio nómada; con pruebas
  - Nota: hecho (2026-12-24): `js/origin-data.js` trae los modificadores de distritos, vivienda y habitabilidad de cada origen (`planet`). Se ofrecen 64 orígenes: también los 7 sin clave propia que se pueden jugar o actúan en el planeta (4 versiones máquina, Separatistas, Liberada, Purgadores planetarios) con su nombre oficial (`gn:origins/…`); las variantes de Solo un gobierno que solo se alcanzan cambiando de origen no. Casilla «Imperio nómada» en la pestaña Imperio, guardada con el imperio: los orígenes nómadas la piden y los que piden `is_nomadic = no` la prohíben. Subterráneo: +200 de vivienda por distrito minero, Conducto de magma y zona minera de mundos colmena y máquina. Distritos máximos: el juego suma los del origen en los planetas no artificiales (`is_artificial_planet`); en los de tamaño editable el usuario ya introduce el número final (lo dice la ayuda del tamaño), así que solo cambian los de tamaño fijo (hábitat 6 → 8 con Moradores del vacío). Moradores del vacío: ×1,5 los trabajos de los distritos de hábitat; su −25 % de coste de distritos y los distritos menores (`habitat_districts_minor_add`) solo se muestran o no se modelan (Architect no suma costes de distritos). Gigante roja: +20 % de habitabilidad volcánica, solo en la tarjeta (la habitabilidad es un dato manual). Purgadores planetarios: −90 % al mantenimiento de trabajos, edificios y población. Niveles de vida: los que piden un origen son de otras ciudadanías (pasajeros de Crucero Eterno, tocados por el Velo, asimilados), fuera de lo que modela Architect (solo la especie fundadora): nada que añadir. Los yacimientos van en T5611 y la parte del imperio nómada que cambia el planeta en T5612. El juego instalado ya es 4.6.2: se regeneró todo con los nombres guardados de 4.6.0, sin leer la carpeta del juego. Falta pasarlo al DDW.
- [x] **T5610** Las reglas generadas de edificios y trabajos usan `ringWorld` / `shatteredRingWorld` como tipo de cuerpo (`notCelestial`), pero Architect los llama `ringworld` / `shatteredRingworld` (`js/celestial-data.js`): esas reglas nunca se cumplen ni se incumplen bien en los mundos anillo. Corregir la correspondencia en el extractor (`tools/extract/sim_ids.py` o `sim_conditions.py`), regenerar y añadir prueba
  - Nota: hecho (2026-12-24): el extractor usa los ids de `js/celestial-data.js` (`ringworld`, `shatteredRingworld`; también `savannah` en `has_climate = dry`); datos regenerados con los nombres guardados de 4.6.0. Falta pasarlo al DDW.
- [x] **T5611** Yacimientos que piden un origen (archivos de 4.6.0, `common/deposits`): Árbol de la vida y Árbol joven de la vida (vivienda, distritos agrícolas, investigación social), Cráter enorme de Nacimiento calamitoso (distritos máximos, mineros y agrícolas), Región tocada por el Velo (Zro) y los bloqueadores de origen (Máquina armatoste, Litoideos enterrados...) como elementos que el usuario pone en el planeta, con su requisito de origen y sus efectos; con pruebas
  - Nota: hecho (2026-12-24): apartado «Yacimientos del origen» bajo las barreras de la pestaña Cuerpo celeste (`BLOCKERS` con `group: "origin"`, se guardan en `blockerIds`): Árbol de la vida y Árbol joven de la vida (vivienda +1000 / +500, +10 % de investigación social de los empleos, +4 / +2 distritos agrícolas máximos, −4 / −2 de comida), Cráter enorme (+6 mineros, −6 agrícolas; sus +6 distritos máximos solo se muestran), Región tocada por el Velo (+2 de Zro; el extractor convierte `has_deposit` en una regla real: los observatorios del Velo la piden) y Máquina armatoste (−1 distrito máximo, solo se muestra; su requisito es `origin_unplugged`, que el juego pide para despejarla). Litoideos enterrados no se añade: no cambia nada en el planeta (su origen solo cambia lo que da despejarlo). El crecimiento y el +5 % de crimen de Forjado por el Velo no se calculan. Falta pasarlo al DDW.
- [x] **T5612** Imperio nómada en el planeta: con la casilla «Imperio nómada» (T5609), las condiciones `is_nomadic` de edificios, trabajos, zonas y niveles de vida (hoy el extractor las da siempre por no nómadas, `tools/extract/sim_conditions.py`) y los costes nómadas de los edificios (`when: nomadic`) pasan a contar; con pruebas
  - Nota: hecho (2026-12-24): el extractor traduce `is_nomadic` a las reglas `nomadic` / `notNomadic` (antes siempre «no nómada») en edificios, trabajos y sus efectos; la casilla «Imperio nómada» las decide y lo que solo falla por ella sale apagado con el motivo, como lo demás del imperio. El coste de un edificio muestra el precio del imperio elegido y el del otro entre paréntesis. Zonas: los nómadas suman otra fila de empleos por copia (`NOMADIC_ZONE_JOBS`, por variante de zona del cuerpo, sin el ×3 / ×5) y Acuicultura se permite en cualquier cuerpo a un imperio nómada (`zone_anglers`). Niveles de vida: ninguno de 4.6.0 pide `is_nomadic` (solo los de pasajeros de Crucero Eterno, fuera de Architect). No modelado: las zonas de arca (`zone_ark_*`, cuerpo que Architect no tiene) y el coste de las zonas (Architect no suma costes de zonas). Las designaciones nómadas van en T5613. Falta pasarlo al DDW.
- [x] **T5613** Designaciones de un imperio nómada (archivos de 4.6.0, `common/colony_types`): con «Imperio nómada» marcado, las designaciones normales que piden `is_nomadic = no` (minería, agricultura, forja, investigación...) dejan de ofrecerse y se ofrecen las nómadas (`col_nomad_city`, `col_nomad_farming`, `col_nomad_generator`...) con sus efectos; con pruebas
  - Nota: hecho (2026-12-24): las 13 designaciones con `is_nomadic = no` (urbana, nido, nexo, fortaleza, investigación, generador, minero, agrícola, forja, fábrica, industrial, unificación, eclesiástico) no se ofrecen a un imperio nómada, y las 15 arcas (grupo «Arcas», `js/designation-data.js`) solo a uno nómada; las arcas no piden tipo de cuerpo en el juego, así que salen en todos (también hábitats y mundos anillo). Sus requisitos de autoridad, ética y principios bloquean como los demás (Arca colmena: mente colmena). Efectos: la eficiencia de empleo base (+15 %; Industrial +10 % / +10 %; Fortaleza +10 % soldados); no se modelan, como en las demás designaciones, los bonos de tradición y resolución, la velocidad de ejércitos y los modificadores de naves de Arca fortaleza ni lo de los biotrofeos de Arca santuario. Fuera: las arcas capital (designaciones de capital) y el Arca de la Orden (`col_arkship_fortress_knights`, pide el cuerpo de arca, que Architect no tiene). Nombres oficiales con `game_name_overrides.json`, regenerados con los nombres guardados de 4.6.0. Falta pasarlo al DDW.
- [ ] **T5614** Architect: modelar tecnologías y tradiciones como decidió T5607 (GDD §10.2), con los datos de la última versión: todas las tecnologías investigadas salvo las que piden algo especial y las repetibles; casillas de árboles de tradiciones completados (máx. 7, con sus restricciones de ética, autoridad y exclusiones); los edictos, políticas y demás requisitos de tradición dependen de esas casillas; con pruebas
  - Nota: hacerla después de la sección 62 (datos de 4.6.2).
- [ ] **T5615** Architect, importar partida guardada, fase 1 (T5608, GDD §10.3): cargar un `.sav` de la versión de datos actual y rellenar la pestaña Imperio (éticas, autoridad, principios, origen, especie, tecnologías y tradiciones de T5614…); un lector por versión de datos (el de 4.6.2 primero) que se conserva al añadir versiones nuevas; lo que no se pueda leer se dice al usuario; con pruebas
  - Nota: hacerla después de T5614.
- [ ] **T5616** Architect, importar partida guardada, fase 2 (T5608): elegir un planeta del imperio importado y rellenar cuerpo celeste, tamaño, distritos, edificios, zonas, designación y población con el mismo lector de versión; con pruebas

## 57 · Árbol de tecnologías: por qué las tecnologías peligrosas son peligrosas (dueño, 2026-12-06)
- [ ] **T5701** En la ficha de cada tecnología peligrosa de `tech-tree.html` (T3201), un botón de spoiler (cerrado por defecto, usable con teclado y en móvil) que muestra por qué es peligrosa: qué puede desencadenar (p. ej. una crisis o una cadena de eventos) y en qué condiciones, sacado de los archivos del juego (eventos, desencadenantes de crisis, comprobaciones de `is_dangerous`) de cada versión de datos; textos en es/en/jp (`js/i18n-tech-tree.js`) y nombres oficiales del juego. Con prueba
  - Si los archivos del juego no dicen el porqué de alguna tecnología, añadir una tarea con `❓ Bloqueada` para el dueño en vez de inventarlo.
  - Nota (2026-12-24): lo extraído de 4.6.0 no basta. `events.json` solo guarda el `trigger` de cada evento (no `immediate` ni los efectos) y no hay `on_actions`: de las 52 tecnologías peligrosas solo salen 3 eventos (`fallen_empires_tasks.20` y `machine_age.3120` con Trabajadores sintéticos, `astral_rift.3060` que solo las ofrece) y los activadores de `scripted_triggers.json` (`is_valid_target_fe_stop_ai`, `just_researched_fe_tech`…); lo que desencadena las crisis (Invasores extradimensionales, Contingencia, levantamiento de las máquinas) está en bloques que el extractor no lee. Los datos de 4.5.4 no tienen eventos. El juego instalado ya es 4.6.2 (como en T5201), y los archivos crudos de 4.6.0 y 4.5.4 ya no están.
  - Pregunta: para explicar el peligro hay que leer de nuevo los archivos del juego (eventos completos y `common/on_actions`), y el juego instalado es 4.6.2. ¿Los leo de 4.6.2 y los muestro en las fichas de 4.6.0 y 4.5.4 diciendo que vienen de 4.6.2, los muestro solo en una futura versión de datos 4.6.2, o esperamos a tener los archivos de 4.6.0?
  - Respuesta: siempre los de la última versión disponible (dueño, 2026-12-24): leer 4.6.2 y mostrarlo en la versión de datos 4.6.2 (sección 62). Hacerla después de la sección 62.

## 58 · Flujo de trabajo unificado (dueño, 2026-12-10)
Aplica las reglas de idioma del flujo global (`~/.claude/CLAUDE.md` §2): los archivos que lee o edita el dueño, en español; los que solo usa Claude, en inglés. Al traducir no cambia el contenido ni la estructura: rutas, claves, ids, código, cifras y citas de los archivos del juego se quedan tal cual, y los nombres del juego van con su nombre oficial en español (de la localización que lee el extractor), con el inglés entre paréntesis la primera vez en cada sección. Los archivos grandes se leen y se escriben por partes.
- [x] **T5803** Traducir `tasks-archive.md` al español y quitar de sus tareas el alias antiguo `(P<sección>.<paso>)`
  - Modelo: sonnet
- [x] **T5804** Architect y Shipyard con nombres unificados: el simulador de planetas pasa a ser la herramienta «Architect», igual que el diseñador de naves y flotas es «Shipyard». Nombre en la cabecera de todas las páginas, título y metadatos de la página, resumen de la página de inicio, textos de los diez idiomas, `README.md`, `CLAUDE.md` y las menciones de `tasks.md`; página `planet-sim.html` → `architect.html` y `ship-designer.html` → `shipyard.html`, con redirección permanente de las URL antiguas en `vercel.json`. Los nombres internos de los módulos (`js/planet-sim-*.js`) y las claves de `localStorage` no cambian, para que los planetas e imperios guardados sigan cargando. Pruebas actualizadas
  - Nota: un solo nombre en todos los idiomas, sin traducir: «Architect» y «Shipyard» (dueño, 2026-12-10).

## 59 · Decisiones pendientes del dueño (dueño, 2026-12-10)
Pasadas de `DECISIONS_TO_REVIEW.md` al migrar al flujo global. Cuando el dueño responde, la respuesta va al GDD de la herramienta y se hace el cambio. Las menciones antiguas a `DECISIONS_TO_REVIEW.md` en el código y los documentos se refieren a su texto completo: `git show cea40c6:DECISIONS_TO_REVIEW.md`.
- [ ] **T5901** Página de privacidad (T4304): añadir el responsable del tratamiento y la base legal (el contacto ya está puesto)
  - Nota: sus textos son borradores, no asesoramiento legal.
  - ❓ Bloqueada: ¿quién es el responsable del tratamiento y cuál es la base legal?
  - Respuesta: _pendiente_
- [ ] **T5902** Filtro de palabras del salón de la fama (T4302): dejar definitiva la lista provisional de `api/_lib/blocked-words.js`
  - Modelo: sonnet
  - Nota: falso positivo conocido: los nombres que contienen «disputa».
  - ❓ Bloqueada: el dueño revisa la lista y dice qué palabras quitar o añadir.
  - Respuesta: _pendiente_
- [ ] **T5903** Architect, cola de construcción (T2601): mostrar el tiempo de construcción en paralelo según cuántos edificios y distritos construye un planeta a la vez
  - Nota: no está en los archivos del juego; sin ese dato, Architect solo da el total de construirlos uno tras otro.
  - ❓ Bloqueada: ¿cuántos edificios y distritos construye un planeta a la vez sin bonificaciones? (comprobar en el juego)
  - Respuesta: _pendiente_
- [ ] **T5904** Architect, mano de obra automatizada y velocidad de construcción (T5117): confirmar o corregir cómo las combina el motor
  - Nota: los archivos no lo dicen. Architect entiende que los empleos automatizados no reciben la eficiencia de empleo de los pops y que +15 % de velocidad de construcción divide el tiempo entre 1,15.
  - ❓ Bloqueada: ¿es lo que muestra el juego?
  - Respuesta: _pendiente_
- [ ] **T5905** Guía de crecimiento de naves biológicas (T2533): corregir el aura del Gigante y comprobar los costes totales de naves
  - Nota: la guía da +3 de crecimiento por el aura del Gigante; en los archivos de 4.6.0 el aura que pueden montar las naves biológicas da +2 (la de +3 es solo de las arcanaves). Los costes totales dependen de los diseños de las capturas.
  - ❓ Bloqueada: ¿se corrige la guía a +2? ¿Los costes de los diseños de las capturas son correctos?
  - Respuesta: _pendiente_
- [ ] **T5906** Orden del bingo de orígenes (T2402): ajustarlo al de la pantalla de creación de imperio si no coincide
  - Nota: ahora sigue el orden de los archivos del juego.
  - ❓ Bloqueada: ¿es el orden de la pantalla de creación de imperio? (comprobar en el juego)
  - Respuesta: _pendiente_
- [ ] **T5907** Testellaris, DLC de algunas preguntas (T4402, T4404–T4406): corregir las etiquetas de DLC equivocadas
  - Nota: las preguntas del Velo y psiónicas están marcadas como juego base, y el DLC de algunos modificadores, puestos del consejo y paragones se dedujo. Una etiqueta equivocada muestra la pregunta a jugadores sin ese DLC.
  - ❓ Bloqueada: el dueño comprueba en el juego el DLC de esas preguntas.
  - Respuesta: _pendiente_
- [ ] **T5908** Testellaris 4.5.4 (T4408): decidir si el banco 4.5.4 deja de hacer las 17 preguntas de la wiki que se quitaron del banco 4.6.0 (`DROPPED` en `tools/testellaris/wiki_checked_460.py`)
  - Nota: se quitaron porque los archivos ni las confirman ni las contradicen.
  - ❓ Bloqueada: ¿se quitan también del banco 4.5.4?
  - Respuesta: _pendiente_
- [ ] **T5909** Principios que comparten casilla (T1504): separar o no las 11 casillas que juntan varios nombres (Pescadores / Máquinas marinas…)
  - Nota: algunos son principios distintos en el juego. Cambia el bingo y la lista de principios de Architect.
  - ❓ Bloqueada: ¿se separan?
  - Respuesta: _pendiente_
- [ ] **T5910** Menú de la cabecera (T5011): con cinco enlaces ocupa dos líneas entre unos 700 y 900 px de ancho
  - ❓ Bloqueada: ¿se deja así o se cambia? Si se cambia, ¿cómo?
  - Respuesta: _pendiente_
- [ ] **T5911** Iconos de la wiki (T4803): regla «como mucho una vez por línea»
  - Nota: se entendió por concepto, así que una línea que nombra tres tipos de arma muestra tres iconos.
  - ❓ Bloqueada: ¿es por concepto (como ahora) o un solo icono por línea?
  - Respuesta: _pendiente_
- [ ] **T5912** Casilla provisional del bingo de DLC (T4602): elegir la imagen definitiva
  - Nota: el icono del juego solo mide 48 px y se ve borroso; el logotipo es nítido pero muy ancho.
  - ❓ Bloqueada: ¿icono, logotipo u otra imagen?
  - Respuesta: _pendiente_
- [ ] **T5913** Bingo de autoridades (T2406): casilla genérica «Alineamiento dictatorial» y nombre «Sin gobernante»
  - Nota: «Sin gobernante» es un nombre nuestro para la vacante (el juego no tiene texto para ella).
  - ❓ Bloqueada: ¿se mantiene la casilla genérica junto a sus cuatro versiones de gobernante? ¿Se queda el nombre «Sin gobernante»?
  - Respuesta: _pendiente_
- [ ] **T5914** Edificios ideológicos en español (T2531): arreglar «Ciudadela del Ideología», que viene así del texto del juego
  - Nota: arreglarlo necesita un nombre escrito a mano.
  - ❓ Bloqueada: ¿se arregla? Si es así, ¿con qué nombre?
  - Respuesta: _pendiente_
- [ ] **T5915** 21 imágenes sin usar (T2307): moverlas a `_to_delete/` si el dueño lo pide
  - Modelo: sonnet
  - Nota: en `img/`: `discord.png`, `twitch icon.png`, `youtube icon.png`, `Wallpaper banner.png`, `we want you.jpg`, `naves/Crucero portahangares con defensas de corto alcance.png`; en `img/ui/`: `blocker_frame_red`, `building_slot_bg`, `building_slot_used_bg`, `Colony_type_automated`, `Diplomacy_opinion`, `Diplomacy_restore_community`, `Faction_support`, `Focus_core`, `Focus_development`, `Job_clerk`, `Menu_icon_leaders`, `Menu_icon_technology`, `Menu_icon_traditions`, `No`, `Yes` (`.png`).
  - ❓ Bloqueada: ¿se borran?
  - Respuesta: _pendiente_
- [ ] **T5916** Artículos solo en español (T2207): traducción humana al inglés y al japonés de `diseño-flotas-fauna-espacial`, `flotas-contra-crisis` y el oculto `lista-de-deseos-ignis`
  - ❓ Bloqueada: el dueño da las traducciones humanas (o dice quién las hace).
  - Respuesta: _pendiente_
- [ ] **T5917** Revisión nativa de los borradores: textos de la interfaz en jp, pt, fr, de, ko, pl, ru y zh, preguntas de Testellaris en jp y textos del simulador en es
  - Nota: los nombres del juego ya son los oficiales.
  - ❓ Bloqueada: el dueño organiza la revisión nativa y da las correcciones.
  - Respuesta: _pendiente_

## 60 · Flujo global: DDW, README y créditos (dueño, 2026-12-10)
- [ ] **T6001** Convertir los GDD (`PLANET_SIM_GDD.md`, `TECH_TREE_GDD.md`, `TESTELLARIS_GDD.md`) al DDW, el Google Doc «Codex Ignis DDW», con los pasos de `~/.claude/CLAUDE.md` §6 («Turning any source into the design document»): primero el índice de cada pestaña y qué parte de cada GDD va en cada sección, para que el dueño lo apruebe; después escribirlo (diseño, en español → pestaña «DDW»; notas técnicas, en inglés → pestaña «Claude»), pedir la exportación `docs/DDW.md`, mover los GDD a `_to_delete/` y cambiar sus referencias (código, pruebas, `README.md`, `CLAUDE.md`, `tasks.md`)
  - Nota: sustituye a T5801 y T5802 (traducir los GDD) y al cambio de nombre de `PLANET_SIM_GDD.md` de T5804 (dueño, 2026-12-10).
  - Pregunta: faltaban las pestañas «Claude» y «ChatGPT» y sus ids.
  - Respuesta: el dueño cambió el DDW por un Google Doc nuevo con las pestañas de diseño, «CLAUDE» y «CHATGPT»; sus ids están en `CLAUDE.md` §1 (dueño, 2026-12-10).
  - ❓ Bloqueada: la tarea consiste en escribir el documento de diseño y el dueño tiene que aprobar antes el índice de cada pestaña, así que no puede hacerse en el bucle `auto-tasks` (`~/.claude/CLAUDE.md` §6). ¿Abres una sesión interactiva para proponerte el índice de las pestañas «DDW» y «CLAUDE» y qué parte de cada GDD va en cada sección?
  - Respuesta: _pendiente_
- [x] **T6002** Traducir `README.md` al inglés y quitar lo que repite el DDW: se queda como guía técnica (estructura de archivos, cómo abrir y probar el sitio, pruebas, variables de entorno, claves de `localStorage`)
  - Modelo: sonnet
- [x] **T6003** Crear `CREDITS.md` con autor, título, fuente y licencia de cada recurso de terceros: la fuente Orbitron de `fonts/`, los iconos del juego de StellarisAssets, el contenido y las marcas de Stellaris y los proyectos de inspiración del árbol de tecnologías (hoy en la sección «Créditos» de `README.md`); lo que no se sepa, como tarea con `❓ Bloqueada`
  - Modelo: sonnet
- [ ] **T6004** Completar `CREDITS.md`: licencia de los iconos de StellarisAssets, licencia o permiso de los dos proyectos de inspiración del árbol, y autor y licencia de las imágenes de `img/` y de las páginas de la wiki de Stellaris usadas como fuente
  - Modelo: sonnet
  - ❓ Bloqueada: no consta en el repositorio con qué licencia o permiso de Paradox se publican los iconos, ni de quién son las imágenes de `img/`. ¿Qué licencia o política de Paradox aplicas a los iconos y qué imágenes de `img/` no son tuyas (con autor y licencia)?
  - Respuesta: _pendiente_

## 61 · Encargos (dueño, 2026-12-23)
- [x] **T6101** Prueba de textos sin traducir (T1507): aceptar «Shipyard» (`navShipDesigner`), que se llama igual en todos los idiomas
- [x] **T6102** Regenerar `data/final/stellaris-pc-4.6.0/simulator-data.json`, que no estaba al día (T1405): solo cambian seis textos en inglés de la interfaz, ningún dato del juego

## 62 · Datos de Stellaris 4.6.2 en toda la web (dueño, 2026-12-24)
El dueño pide usar siempre los datos de la última versión disponible y revisar la web con los de la nueva versión. El juego instalado es 4.6.2; 4.6.0 y 4.5.4 se quedan como versiones anteriores.
- [x] **T6201** Extraer los datos de 4.6.2 del juego instalado (`data/generated/stellaris-pc-4.6.2/`, con todo lo que ya extrae 4.6.0, también `extract_combat.py`), comparar con 4.6.0 y anotar las diferencias; actualizar la versión de datos en `CLAUDE.md` §5
  - Nota: hecho con `extract_all.py` (Corona Borealis v4.6.2, 9281) y los informes de `report_differences.py` en `reports/stellaris-pc-4.6.2/`. Las diferencias con 4.6.0 están en `reports/stellaris-pc-4.6.2/versions.md` (script nuevo `compare_versions.py`). Resumen: los 9 conjuntos de combate son nuevos (no se extrajeron en 4.6.0); +1 edificio, distrito, zona, decisión, política y categoría económica; cambian 81 oficios, 50 edificios, 37 zonas, 25 eventos, 20 civismos, 17 rasgos de especie, 9 megaestructuras, 5 autoridades y otros pocos (sobre todo condiciones `potential`/`possible`/`allow` y modificadores); tecnologías: 683 en ambas, 1 cambiada
- [ ] **T6202** Revisar la web con los datos de 4.6.2: añadirla como versión de datos actual (por defecto) en el árbol de tecnologías, Architect y Testellaris (banco nuevo), regenerar los datos finales y nombres oficiales, y comprobar que los artículos de la wiki y los bingos siguen siendo correctos con 4.6.2 (lo que cambie, una tarea nueva por cambio); con pruebas
