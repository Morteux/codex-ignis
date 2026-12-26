# Pruebas manuales

Escribe el resultado después de cada `RESPUESTA:` («OK», o qué falla o qué quieres cambiar). También puedes darme la
lista directamente en el chat. Al empezar la sesión, Claude convierte lo que no está OK en tareas y borra lo procesado.

Las pruebas de las tareas archivadas en `tasks-archive.md` se dan por entregadas (dueño, 2026-12-10): aquí solo entran
las de las tareas que se cierren desde ahora.

**Cómo empezar de cero:** borra los datos del sitio en el navegador o abre el sitio en una ventana privada.

## Testellaris

- **T5201** *preguntas de combate (parte con datos de 4.6.0)*: abre Testellaris en el despliegue de pruebas, elige la
  versión 4.6.0 y juega un par de partidas; deberían salir preguntas de combate (armas contra escudos o blindaje,
  ordenadores de combate, cascos, rasgos de comandante, tradiciones, fauna espacial…) en las cuatro categorías.
  Comprueba que se entienden en es/en/jp y que la respuesta correcta te parece correcta.
  - RESPUESTA:
- **T5202** *preguntas de combate de la wiki 4.6*: en Testellaris, versión 4.6.0, juega hasta que salga una pregunta
  de combate de la wiki (retirada de emergencia, doctrinas de guerra, ejércitos de asalto, ciudadelas del espacio
  profundo, guardianes…). Al responder, la fuente debería decir «wiki de Stellaris (4.6)»; las preguntas de la wiki
  antiguas siguen diciendo «(4.5.2)». Comprueba que se entienden en es/en/jp.
  - RESPUESTA:
- **T5203** *más preguntas de la wiki 4.6*: en Testellaris, versión 4.6.0, juega un par de partidas; deberían salir
  preguntas nuevas de la wiki (4.6) sobre armas y componentes de nave, fauna espacial, diplomacia y Comunidad
  Galáctica, megaestructuras, situaciones, enclaves, crisis, paragones, reliquias…, todas con la fuente «wiki de
  Stellaris (4.6)». Comprueba que se entienden en es/en/jp y que la respuesta correcta te parece correcta.
  - RESPUESTA:
- **T6202** *banco de 4.6.2*: abre Testellaris en el despliegue de pruebas sin haber elegido versión antes (o en una
  ventana privada): «Versión del juego» debería mostrar «Stellaris 4.6.2 (la más reciente)», con 4.6.0 y 4.5.4 debajo.
  Juega una partida: las fuentes de las preguntas sacadas del juego dicen «Stellaris 4.6.2», y la tabla de récords
  de 4.6.2 empieza vacía (las de 4.6.0 y 4.5.4 siguen en su versión).
  - RESPUESTA:
- **T6203** *preguntas revisadas de 4.6.2*: en Testellaris con la versión 4.6.2, juega partidas de nivel alto hasta
  ver preguntas de ambiciones (Defensor de la galaxia, Cosmogénesis…) y del consejo. «¿Qué clase de líder puede ocupar
  el cargo Oficial jefe de hibernación?» debería tener como correcta «Oficial o científico», y la del coste del Salón
  galáctico debería decir «(sin naves biológicas)». Comprueba que se entienden en es/en/jp.
  - RESPUESTA:

## Bingo

- **T5401** *casillas guardadas*: abre el bingo en el despliegue de pruebas, marca unas casillas en dos bingos
  distintos y recarga la página (o ciérrala y vuelve a abrirla); las casillas marcadas de cada bingo deberían seguir
  marcadas. Pulsa «Borrar» en uno de ellos: se desmarcan todas sus casillas, pero el otro bingo conserva las suyas.
  En la página de privacidad, «Datos guardados en tu navegador» menciona ahora las casillas del bingo (es/en/jp).
  - RESPUESTA:
- **T5909** *principios separados*: abre el bingo de principios: «Pescadores» y «Máquinas marinas», «Operaciones de
  arrastre» y «Robótica marítima», «Balnearios mutagénicos» y «Cisternas de lubricación», «Lujo mutagénico» y «Tinas
  de lubricación de lujo», «Soberano galáctico» y «Soberanía corporativa», «Cultura guerrera» y «Visón del/de la gran
  kan» (así lo escribe el juego) son casillas distintas, y «Cuenca de hiperlubricación» ya no lleva otro nombre. En
  Architect, pestaña Imperio, salen también por separado; con una corporación, la Clínica corporativa de la pestaña
  Sucursales acepta «Tinas de lubricación de lujo» igual que «Lujo mutagénico».
  - RESPUESTA:
- **T5912** *imágenes del bingo de DLC*: abre el bingo de DLC: los iconos se ven más pequeños (80 px como mucho),
  centrados en su casilla y menos pixelados; los 6 paquetes de retratos siguen con el icono del juego. Descarga el PNG:
  los iconos también salen más pequeños.
  - RESPUESTA:

## Árbol de tecnologías

- **T5501** *elegir tus DLC*: abre `tech-tree.html` en el despliegue de pruebas y pulsa el botón bajo «DLC» (dice
  «Todos»). Se abre una lista con una casilla por DLC, todas marcadas, los botones «Todos» y «Ninguno» y la nota de que
  el juego base siempre está incluido. Pulsa «Ninguno»: el árbol atenúa las tecnologías de DLC y el botón dice
  «0 de 18». Marca dos DLC que tengas: sus tecnologías vuelven a verse y el botón dice «2 de 18». Recarga la página:
  la elección sigue igual. «Quitar filtros» no la cambia; «Todos» la deshace. Pruébalo también en el móvil.
  - RESPUESTA:
- **T6202** *versión 4.6.2*: abre `tech-tree.html` en una ventana privada: el selector de versión muestra
  «Stellaris PC 4.6.2 · actual» elegida, con 4.6.0 y 4.5.4 en la lista, y la línea de versión de datos dice 4.6.2.
  En «Comparar versiones» viene puesto de 4.6.0 a 4.6.2; al comparar, no hay tecnologías nuevas ni quitadas.
  - RESPUESTA:
- **T5701** *por qué es peligrosa*: abre `tech-tree.html#tech_synthetic_workers` (Trabajadores sintéticos). En la
  ficha, bajo «Por qué es peligrosa», hay un botón «Mostrar por qué es peligrosa (spoiler)», cerrado. Púlsalo (o llega
  con Tab y pulsa Intro): salen tres motivos (alzamiento de las máquinas, Contingencia y el encargo de un Imperio caído)
  con los archivos del juego que lo dicen. Cambia a inglés y a japonés: sigue abierto, con los nombres oficiales del
  juego. Abre `#tech_dark_matter_power_core`: sale cerrado y dice que los Imperios caídos te dan «Raza más joven
  entrometida». Con la versión 4.6.0 dice que solo la 4.6.2 lo explica. Pruébalo también en el móvil.
  - RESPUESTA:
- **T5914** *Ciudadela de la Ideología*: abre el árbol en español y busca la tecnología que desbloquea el edificio de
  Willpower «Citadel of Ideology»: el desbloqueo dice «Ciudadela de la Ideología» (antes «Ciudadela del Ideología»).
  - RESPUESTA:

## Wiki
- **T5305** *Flotas de fauna espacial*: abre la wiki, artículo «Diseño de flotas de fauna espacial»: ya no habla de flotas
  mecánicas, sino de fauna propia por etapa de partida. Lee las composiciones recomendadas y di cuáles no encajan con tu
  experiencia, sobre todo «Cutoloides y bueyes ballena» y «Contra quién usarlas».
  - RESPUESTA:
- **T5303** *título de flota biológica*: abre el artículo «Diseño de flotas biológicas», sección «Final de juego»: el
  subtítulo debe decir «Tejedores + Aguijones/Heraldos» (también en en y jp).
  - RESPUESTA:
- **T5911** *iconos en cada mención*: abre «Diseño de flotas mecánicas», «Flotas contra las crisis» y «Titanes y sus
  auras» en es/en/jp: cada vez que se nombra un tipo de arma, de nave, ranura, base estelar, cañón de iones, comida o
  aleaciones sale su icono, aunque se repita en la misma línea; los títulos, pies de imagen y los artículos de diseños
  de naves siguen sin iconos. Propuesta: la palabra «flota» no lleva icono en cada mención (sale en casi todas las
  líneas); solo donde ya lo tenía (simulación de combate). Dime si «flota» también debe llevarlo siempre.
  - RESPUESTA:

## Architect

- **T5601** *dominador y sucursales*: abre Architect, pestaña «Dominador y sucursales». Arriba, marca «Este imperio es
  súbdito de otro…», pon el límite de parcelas en 4 y elige cuatro parcelas distintas: las cuatro deben quedarse
  activas, y una ya elegida sale desactivada en las otras ranuras. Las que necesitan algo del dominador (p. ej.
  «Castillo noble» sin Élite aristocrática) salen desactivadas con el motivo. Abajo sigue la sucursal
  como antes. En el catálogo de edificios ya no está la categoría de parcelas del dominador. Mira también el móvil.
  - RESPUESTA:

- **T5602** *primero el imperio*: abre Architect en una ventana privada. En la pestaña Planeta debe salir el aviso
  «Primero configura el imperio…» con un botón que lleva a la pestaña Imperio. En el catálogo, cada categoría tiene
  un grupo cerrado «Necesitan otro imperio (n)»: sus edificios salen apagados y, al pasar el ratón o al tocarlos (en
  el móvil), dicen qué necesitan y «ponlo en la pestaña Imperio». Las designaciones que necesitan el imperio salen
  desactivadas con el mismo motivo. Al poner éticas y autoridad, el aviso desaparece y se desbloquea lo que cumple.
  - RESPUESTA:

- **T5604** *orígenes*: abre Architect, pestaña Imperio. En «Origen» salen todos los orígenes del juego 4.6.0 (57).
  Sin ética Espiritualista, «Credo cibernético» sale apagado con «Requiere uno de: …Espiritualista…»; al ponerla se
  puede elegir, y entonces en el catálogo de edificios se desbloquean sus edificios (p. ej. la Gran catedral del esfuerzo)
  y los Tecnofantes sustituyen a los Políticos. Elige «Subterráneo»: el mantenimiento de edificios y distritos sube
  un 10 % y el desglose lo atribuye a «Subterráneo». Quita el origen: todo vuelve como antes.
  - RESPUESTA:

- **T5609** *mecánicas de los orígenes*: abre Architect, pestaña Imperio. En «Origen» hay 64 orígenes: ahora también
  «Forjados en el vacío», «Máquinas subterráneas», «Purgadores planetarios», etc., con su nombre del juego. Arriba está
  la casilla «Imperio nómada»: sin marcar, «Surcavacíos» sale apagado («Requiere un imperio nómada»); al marcarla
  se puede elegir y «Subterráneo» se apaga («Requiere un imperio no nómada»). La tarjeta de «Subterráneo» dice +2
  distritos máximos y +2 de vivienda por distrito minero: elígelo y construye distritos mineros en un planeta normal; la
  vivienda de la cabecera sube 2 por distrito. Elige «Moradores del vacío» y en la pestaña Cuerpo celeste un hábitat: el
  tamaño fijo pasa de 6 a 8 y un «Distrito de reactor» da 1,5 técnicos en vez de 1. Guarda el imperio con «Imperio nómada»
  marcado y vuelve a cargarlo: sigue marcado.
  - RESPUESTA:
- **T5610** *mundos anillo*: abre Architect y en la pestaña Cuerpo celeste elige «Mundo anillo». En el catálogo de
  edificios, «Plantas de Purificación Mineral» ya no se puede construir (el juego no la permite en un mundo anillo); en
  un mundo continental sí.
  - RESPUESTA:
- **T5611** *yacimientos del origen*: abre Architect, pestaña Cuerpo celeste, en un mundo continental. Bajo «Barreras»
  sale el apartado «Yacimientos del origen» con «Árbol de la vida», «Árbol joven de la vida», «Cráter enorme», «Región
  tocada por el Velo» y «Máquina armatoste», cada uno con sus efectos y el origen que piden. Marca «Árbol de la vida»: sin
  ese origen dice «Sin efecto». En la pestaña Imperio elige el origen Árbol de la vida: la vivienda de la cabecera sube
  (+10 en el desglose), la comida baja 4 y se pueden construir 4 distritos agrícolas más. Con el origen Forjado por el
  Velo y la «Región tocada por el Velo» marcada, el planeta da +2 de Zro y la «Torre de observación del Velo» se puede
  construir; sin la región, no.
  - RESPUESTA:
- **T5612** *imperio nómada en el planeta*: abre Architect, pestaña Imperio, y marca «Imperio nómada». En el catálogo
  de edificios, al pasar el ratón por un edificio con precio nómada (p. ej. «Silos de recursos») el coste dice motas
  volátiles y entre paréntesis el precio «asentados»; sin la casilla, al revés. «Generador de escudos planetarios» sale
  apagado («Requiere un imperio no nómada»). En la pestaña Planeta, una especialización «Industria Pesada» da el doble de
  metalúrgicos con la casilla marcada (el juego suma otra fila de empleos a los nómadas). Con el principio Pescadores,
  «Acuicultura» se puede elegir también en un mundo árido si el imperio es nómada.
  - RESPUESTA:
- **T5613** *designaciones nómadas*: abre Architect con un imperio normal (no gestalt) y mira el desplegable de
  designaciones de la pestaña Planeta: salen «Mundo minero», «Mundo agrícola», «Mundo de investigación»… y ninguna arca.
  Marca «Imperio nómada» en la pestaña Imperio: esas desaparecen y sale el grupo «Arcas» («Arca urbana», «Arca granja»,
  «Arca de investigación»…); «Arca colmena» y «Arca nexo» salen apagadas (piden mente colmena o inteligencia de máquinas).
  Elige «Arca de investigación»: los investigadores producen un 15 % más. En un hábitat también salen las arcas, junto a
  las estaciones. Desmarca la casilla: la designación de arca se quita sola.
  - RESPUESTA:
- **T5804** *nombres Architect y Shipyard*: en la cabecera de cualquier página salen «Architect» y «Shipyard» (también en
  inglés, japonés y, en Architect, en los otros siete idiomas). Abre Architect: la pestaña del navegador dice
  «Architect · Codex Ignis» y la dirección es `/architect`. En la página de inicio el resumen dice «Architect». En el
  despliegue de prueba, abre la dirección antigua `/planet-sim` y `/ship-designer`: te lleva a `/architect` y
  `/shipyard`, y los planetas e imperios guardados siguen en la biblioteca.
  - RESPUESTA:
- **T5614** *tradiciones y tecnologías*: en Architect, pestaña Imperio, elige tres éticas y una autoridad. Debajo de
  «Principios» sale «Tradiciones» con una casilla por árbol y «Árboles completados: 0 / 7». «Logística» sale apagada
  (es para imperios gestalt) con el motivo. Ve a la pestaña Edictos: «Subsidios de investigación» sale apagado. Vuelve,
  marca «Descubrimiento»: el contador dice 1 / 7 y el edicto ya se puede activar. Marca «Sintéticos»: los otros árboles
  de ascensión salen apagados («solo una senda de ascensión»). Con 7 marcados, el resto sale apagado. En la pestaña
  Planeta, con «Descubrimiento» marcado, los físicos dan +2 de comodidades en su tarjeta. Guarda el imperio y recarga:
  las casillas siguen marcadas. Cambia a Consciencia gestalt: «Sintéticos» se desmarca con un aviso.
  - RESPUESTA:
- **T5903** *Tiempo de construcción en paralelo*: abre Architect, pestaña Planeta, y despliega el tiempo de construcción
  del resumen: la nota dice que el planeta construye 1 edificio o distrito a la vez. Elige el principio «Arquitectos de
  megaciudades» (Willpower): la nota dice 2 a la vez, el total baja y la nota da el tiempo uno detrás de otro. Con el
  origen Natura dice 6 a la vez. Las arcas de Nomads que construyen más de uno a la vez aún no se cuentan (T5919).
  - RESPUESTA:
- **T5615** *Importar partida: imperio*: abre Architect, pestaña Imperio, apartado «Importar partida guardada», pulsa
  «Cargar partida (.sav)» y elige `Documentos/Paradox Interactive/Stellaris/save games/imperiodedeviluke_521517152/2200.01.01.sav`.
  Deberían verse las éticas Xenófilo, Militarista y Materialista, autoridad Imperial, origen Sembrado de vida, los
  principios Rey filósofo y Buscadores de placer, nivel de vida Estilo de vida decadente y el nombre «Imperio de Deviluke» en el
  campo del nombre (sin guardar). Debajo sale la lista de lo que no se ha leído (rasgos de la especie, las políticas
  que Architect no tiene y las tecnologías). Prueba también la de Cthulhu (mente colmena) y una partida 4.4.6: esta se
  rechaza diciendo las dos versiones.
  - RESPUESTA:
- **T5616** *Importar partida: planeta*: tras cargar la partida de Deviluke (T5615), en el mismo apartado elige
  «Deviluke — Mundo Gaia (es la capital)» y pulsa «Cargar planeta». En la pestaña Planeta debería verse un Mundo Gaia de
  tamaño 30 llamado Deviluke con 3 distritos urbanos (especializaciones Archivos e Industria Mixta), 2 generadores, 2
  mineros y 3 agrícolas; Bastión, Holocines y Zonas comerciales en las ranuras base; Laboratorios de investigación y
  dos Industrias civiles en sus especializaciones, y 13,2 civiles. Compara los trabajos ocupados con los
  del juego. Debajo del botón dice que la designación de capital no está en Architect y que los yacimientos no se importan.
  Prueba también R'lyeh de la partida de Cthulhu (mente colmena).
  - RESPUESTA:

## Sitio
- **T5901** *Privacidad: responsable y base legal*: abre `privacy.html` en es/en/jp: tras «Estado actual» sale «Responsable del tratamiento y base legal» con Ignis (Ignis Stellaris) y el consentimiento; al final, los contactos son correo, YouTube, Twitch y Discord; la fecha dice 24 de diciembre de 2026. Revisa el texto (borrador, no asesoramiento legal)
  - RESPUESTA:
- **T5910** *Menú de la cabecera*: abre el inicio y estrecha poco a poco la ventana del navegador (o usa el modo
  responsive de las herramientas de desarrollo): mientras caben, los cinco enlaces van en una línea; cuando no caben
  (por ejemplo a 800 px y en el móvil) van en dos líneas centradas, tres arriba y dos abajo, nunca uno solo en una línea.
  Prueba también en japonés.
  - RESPUESTA:

## Documentación
- **T6002** *README en inglés*: abre `README.md`: está en inglés, es corto y solo trae estructura de archivos, cómo abrir y probar el sitio, pruebas, variables de entorno y claves de `localStorage`; revisa que no falte ninguna clave que uses
  - RESPUESTA:
- **T6003** *CREDITS.md*: abre `CREDITS.md`: revisa autor, fuente y licencia de cada recurso (Orbitron, iconos de Stellaris, marcas, proyectos de inspiración del árbol)
  - RESPUESTA:
- **T5803** *tasks-archive.md en español*: abre `tasks-archive.md`: los títulos y descripciones de las tareas están en español, las tareas ya no llevan el alias `(P<sección>.<paso>)` y los nombres de archivos, claves y textos citados de la interfaz siguen igual.
  - RESPUESTA:

## Lo comprueba Claude (no lo pruebas tú)

| Fecha | Qué | Resultado |
| --- | --- | --- |
| 2026-12-16 | T5201: 473 preguntas `combat` en el banco 4.6.0, de 20 a 24 por categoría y nivel; banco válido, equilibrado, sin duplicados ni ambigüedades; sus datos comprobados otra vez contra los del extractor (`tests/testellaris/test_q_combat.py`) y el extractor nuevo (`tests/extract/test_combat.py`) | OK |
| 2026-12-17 | T5202: 70 preguntas `combat` de la copia 4.6 de la wiki en el banco 4.6.0, en las cuatro categorías y los cinco niveles; válidas contra esa copia, sin duplicados, ambigüedades ni texto copiado; sus cifras comprobadas con los datos de 4.6.0 (`tests/testellaris/test_wiki_46.py`); la fuente dice «(4.6)» en es/en/jp (`tests/smoke/testellaris_page.py`) | OK |
| 2026-12-18 | T5401: las casillas de cada bingo se guardan en `localStorage` (una clave por bingo), sobreviven a una recarga, «Borrar» vacía solo el bingo visible y un valor guardado roto carga el bingo vacío (`tests/smoke/bingo.py`) | OK |
| 2026-12-23 | T5501: filtro de DLC del árbol con casillas: «Ninguno» deja solo el juego base, dos DLC marcados añaden sus tecnologías (no las que además necesitan uno desmarcado), la elección se guarda en `localStorage` y vuelve en la siguiente visita, «Quitar filtros» no la toca, «Todos» la borra, Escape y un clic fuera lo cierran (`tests/smoke/tech_tree.py`) | OK |
| 2026-12-23 | T5601: parcelas del dominador en su propia parte de la pestaña: el término «Límite de parcelas» abre hasta 4 ranuras y actúan 4 parcelas distintas; las reglas del dominador (principio, autoridad) bloquean; bajar el límite las deja inactivas; se guardan con el planeta; un planeta guardado antes mueve sus parcelas de las ranuras de edificio; el dominador puede ser un imperio guardado (`tests/smoke/sim_branches_swaps.py`, `sim_coverage.py`) | OK |
| 2026-12-23 | T5602: sin imperio sale el aviso y con imperio no; un edificio que necesita el imperio sale apagado con el motivo y «pestaña Imperio» al pasar el ratón y al tocarlo, y se desbloquea al cumplirlo; las designaciones dicen lo mismo (`tests/smoke/sim_coverage.py`) | OK |
| 2026-12-24 | T5604: 57 orígenes con sus requisitos de ética, autoridad y principios (también los principios que excluyen un origen); las condiciones `has_origin` de edificios y cambios de trabajo son reglas reales (Credo cibernético, Buscadores de tormentas); Subterráneo suma +10 % al mantenimiento de edificios y distritos; los datos generados están al día (`tests/smoke/sim_wilderness.py`, `sim_branches_swaps.py`, `sim_coverage.py`) | OK |
| 2026-12-24 | T5609: 64 orígenes (los 7 sin clave propia con su nombre oficial); un origen nómada pide imperio nómada y uno asentado lo prohíbe, y desmarcarlo quita el origen nómada; Subterráneo +2 de vivienda por distrito minero; Moradores del vacío: hábitat de 8 distritos y ×1,5 los trabajos de sus distritos; Purgadores planetarios −90 % al mantenimiento de trabajos, edificios y población (`tests/smoke/sim_wilderness.py`, `sim_coverage.py`, `localisation.py`) | OK |
| 2026-12-24 | T5610: las reglas de edificios, trabajos, designaciones y zonas solo nombran tipos de cuerpo de Architect (`ringworld`, `shatteredRingworld`, `savannah`), así que las de mundo anillo ya se cumplen (`tests/smoke/sim_bodies.py`) | OK |
| 2026-12-24 | T5611: yacimientos del origen: el Árbol de la vida no hace nada sin su origen y con él da vivienda, −4 de comida y +4 distritos agrícolas máximos; Cráter enorme +6 mineros y −6 agrícolas; Región tocada por el Velo +2 de Zro y es la condición real de los observatorios del Velo (`has_deposit`); apartado propio en la pestaña con nombre oficial y requisito (`tests/smoke/sim_wilderness.py`, `sim_coverage.py`, `localisation.py`) | OK |
| 2026-12-24 | T5612: con «Imperio nómada» las reglas `is_nomadic` cuentan (el centro de expediciones solo nómada, el generador de escudo solo asentado), el coste muestra el precio nómada y el asentado entre paréntesis, y una zona de Industria pesada suma su fila nómada de metalúrgicos (`tests/smoke/sim_wilderness.py`) | OK |
| 2026-12-24 | T5613: con «Imperio nómada» las 13 designaciones con `is_nomadic = no` dejan de ofrecerse y se ofrecen las 15 arcas (también en hábitats), con sus requisitos de autoridad y principios; marcar o desmarcar la casilla quita la designación que ya no vale; Arca de investigación +15 % a los investigadores; nombres oficiales en los 10 idiomas (`tests/smoke/sim_wilderness.py`, `localisation.py`, `i18n.py`) | OK |
| 2026-12-24 | T5804: `architect.html` y `shipyard.html` sustituyen a las páginas antiguas, `vercel.json` redirige de forma permanente `/planet-sim(.html)` y `/ship-designer(.html)`, y la cabecera de todas las páginas enlaza Architect (`tests/smoke/site.py`, `localisation.py`, `legal.py`) | OK |
| 2026-12-24 | T6201: datos de 4.6.2 (v4.6.2, 9281) extraídos en `data/generated/stellaris-pc-4.6.2/` con los 9 conjuntos de combate; diferencias con 4.6.0 en `reports/stellaris-pc-4.6.2/versions.md` (`tests/extract/test_compare_versions.py`, `test_combat.py`, `test_extract_all.py`, área `extractor`) | OK |
| 2026-12-24 | T6203: las 121 preguntas de 4.6.0 que `carried()` no copia están todas en la lista revisada (119 iguales, 2 reescritas, ninguna quitada) y en el banco 4.6.2 tal como dice la lista; banco válido, al día, sin duplicados ni ambigüedades y equilibrado (`tests/testellaris/test_bank_462.py`) | OK |
| 2026-12-24 | T5614: árboles de tradiciones de 4.6.2 (sin el de prueba): como mucho 7, uno solo de ascensión, con las condiciones del juego (Armonía no gestalt, Logística gestalt, Modularidad y Nanotecnología se excluyen); un árbol que deja de valer se desmarca con aviso; las condiciones de tradición de trabajos y edificios son reglas reales (físicos +2 comodidades con Descubrimiento) y los edictos que piden una tradición solo con su árbol; las tecnologías de evento y repetibles no cuentan como investigadas; se guardan con el imperio (`tests/smoke/sim_traditions.py`, `sim_edicts.py`, `i18n.py`, `localisation.py`) | OK |
| 2026-12-25 | T5615: el lector de 4.6.2 lee de las dos partidas del dueño el imperio del jugador (éticas, autoridad, principios, origen, tipo de especie, políticas, nivel de vida) y, de una copia reducida con tradiciones y edictos añadidos, marca un árbol completo y no uno a medias, conserva el edicto que pide ese árbol y avisa de lo que Architect no tiene; una partida de otra versión o un archivo que no es zip se rechazan sin tocar nada; el borrador se guarda como imperio (`tests/smoke/save_import.py`, `i18n.py`, `localisation.py`) | OK |
| 2026-12-25 | T5616: de la copia reducida de la partida de Deviluke se lista su colonia y, al cargarla, Architect pone Mundo Gaia de tamaño 30, los niveles de los distritos, las dos especializaciones urbanas, los edificios en sus ranuras, el nivel del capital, los civiles y los trabajos ocupados; la designación de capital y lo desconocido (distritos, edificios, trabajos) salen en la lista sin inventarse; un distrito de recursos con zona coloca su especialización y su edificio (`tests/smoke/save_import.py`, `i18n.py`, `localisation.py`) | OK |
| 2026-12-25 | T5908: las 17 preguntas `DROPPED` de la wiki salen también del banco 4.5.4 (3517 preguntas); el banco 4.6.0 sigue al día y toda pregunta de la wiki del 4.5.4 tiene veredicto (`tests/testellaris/test_bank_460.py`, `test_bank_462.py`) | OK |

## Pendiente de entrega

_Vacío._
