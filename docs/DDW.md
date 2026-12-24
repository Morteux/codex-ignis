# **Codex Ignis**

*DOCUMENTO DE DISEÑO DE WEB*

## *Versión 0.1 · Estado: Concepto de diseño / preproducción · Actualización: 25/10/2026*

# **Resumen ejecutivo**

# 

[Resumen ejecutivo	0](#heading=)

[**1\. Resumen	2**](#1.-resumen)

[**2\. Páginas y herramientas	2**](#2.-páginas-y-herramientas)

[2.1 Wiki	2](#2.1-wiki)

[2.2 Bingo	2](#2.2-bingo)

[2.3 Architect (simulador de la economía de un planeta)	3](#2.3-architect-\(simulador-de-la-economía-de-un-planeta\))

[2.4 Árbol de tecnologías	7](#2.4-árbol-de-tecnologías)

[2.5 Testellaris	8](#2.5-testellaris)

[2.6 Shipyard	9](#2.6-shipyard)

[**3\. Datos y fuentes	9**](#3.-datos-y-fuentes)

[**4\. Idiomas	10**](#4.-idiomas)

[**5\. Aspecto y temas	10**](#5.-aspecto-y-temas)

[**6\. Cuentas y privacidad	10**](#6.-cuentas-y-privacidad)

[**7\. Rendimiento y alojamiento	10**](#7.-rendimiento-y-alojamiento)

[**8\. Publicación y versiones	10**](#8.-publicación-y-versiones)

[**9\. Origen	11**](#9.-origen)

# 

# **1\. Resumen** {#1.-resumen}

Codex Ignis es una web de herramientas y guías para jugadores de Stellaris: la wiki (artículos), los bingos, Architect (simulador de la economía de un planeta), el árbol de tecnologías, Testellaris (juego de preguntas) y, más adelante, Shipyard (diseñador de naves y flotas). (Redacción de Claude para unir las partes, propuesta, 2026-12-24.)

Reglas comunes a todas las herramientas (dueño, 2026-12-04):

* Regla n.º 1: no inventar nunca reglas, cifras ni nombres. Si falta un dato de los archivos del juego, se pregunta al dueño. Toda simplificación se documenta.  
* Los datos van en archivos de datos con su versión, nunca dentro de la lógica de la página. Cada versión del juego tiene sus propios datos y las anteriores se conservan.  
* Honestidad: lo que no se modela se muestra como tal; nada se rellena a ojo.  
* Sin paso de compilación: módulos ES, el mismo aspecto de terminal y la misma estructura de página (cabecera, idioma, pie) en todo el sitio.  
* Cada cambio termina con comprobaciones en el navegador (pruebas de humo).  
* Todo lo escrito en este documento está aceptado por el dueño.

# **2\. Páginas y herramientas** {#2.-páginas-y-herramientas}

## **2.1 Wiki** {#2.1-wiki}

Artículos de guía sobre Stellaris en la portada (index.html): diseño de naves y flotas (mecánicas, biológicas, de fauna espacial y especiales de Ambición), titanes y auras, crecimiento de las naves biológicas, simulación de combate, flotas contra las crisis y enlaces útiles. (Redacción de Claude a partir de la web actual, aceptada por el dueño, 2026-12-24.)

Índice con buscador: busca en el título y en el texto de los artículos, sin distinguir acentos ni mayúsculas, y resalta lo encontrado. Cada artículo tiene su enlace directo (index.html\#/\<slug\>).

Idiomas: el dueño escribe en español y Claude traduce al inglés y al japonés cuando se lo pide; si falta una traducción se muestra el español.

Bloques de un artículo: párrafos, subtítulos de tres tamaños, listas, enlaces con descripción, imágenes que se abren en grande al pulsarlas, dos columnas (una debajo de otra en móvil), notas, citas con retrato y separadores. Dentro del texto se puede usar negrita y enlaces.

Algunas palabras (por ejemplo los tipos de nave) se colorean solas con el color que les da su lista.

Entradas ocultas (easter eggs): no salen en el índice y solo aparecen al buscar sus palabras secretas o al abrir su enlace directo.

Hay huecos para anuncios de AdSense, apagados hasta tener contenido suficiente, la aprobación de Google y el aviso de consentimiento.

## **2.2 Bingo** {#2.2-bingo}

Progreso guardado (dueño, 2026-12-05; T5401): el navegador guarda en localStorage las casillas marcadas de cada bingo (una clave por bingo, codex-ignis-bingo-\<id\>, con la lista de casillas marcadas; la clave se borra cuando el bingo queda vacío) y las recupera al abrir la página. El botón «Borrar» desmarca el bingo que se está viendo, sin pedir confirmación (propuesta de Claude, 2026-12-18). La página de privacidad lo incluye entre lo que guarda el sitio.

## **2.3 Architect (simulador de la economía de un planeta)** {#2.3-architect-(simulador-de-la-economía-de-un-planeta)}

Nombre: «Architect», igual en todos los idiomas y sin traducir (dueño, 2026-12-10); la página es architect.html y la dirección antigua planet-sim.html redirige a ella.

### **Objetivo**

Simulador en el navegador para calcular la economía de un solo planeta: distritos, edificios y contexto del imperio → producción, mantenimiento y saldo mensual de cada recurso. No es un simulador de galaxia ni de pops.

### **Principios**

* Los archivos del juego mandan sobre la wiki (dueño, 2026-12-04): lo que da, cuesta o necesita un empleo, edificio, civismo o cualquier otra cosa es lo que dicen los archivos extraídos; si la wiki dice otra cosa, ganan los archivos, sin preguntar.  
* Todos los empleos y todos los edificios del juego, sin excepción (dueño, 2026-12-04). Lo que un elemento hace fuera de la economía del planeta se indica en su tarjeta como no calculado; nunca es motivo para dejarlo fuera.  
* Plena ocupación: cada empleo creado está ocupado, un pop por empleo. El deslizador de cada empleo es solo un ajuste opcional. Los pops de más vienen solo del campo manual de civiles.  
* Inspeccionable y honesto: cada número explica de dónde sale; los valores manuales o estimados se marcan como tales; lo no modelado se lista, nunca se finge.  
* Determinista, sin servidor, solo localStorage.  
* Legalidad obligatoria: nunca se permiten combinaciones ilegales (no hay modo libre).  
* Los requisitos no modelados se muestran, nunca se esconden (dueño, 2026-11-19): un requisito que el simulador no modela no bloquea la opción, pero aparece junto a ella como «Requisito no modelado».  
* Tecnologías (dueño, 2026-12-24, T5607): cuentan todas como investigadas, menos las que piden algo especial y las repetibles. Tradiciones: se indica qué árboles están completos, como mucho 7 por imperio, con sus límites y restricciones activos; los edictos y políticas que piden una tradición solo cuentan si su árbol está marcado (lectura de Claude). Pendiente de hacer: T5614. Hasta entonces, ninguna tradición está desbloqueada salvo para las opciones de política y edictos que piden una, que están disponibles. Los requisitos de DLC se ignoran.  
* Datos: siempre los de la última versión del juego disponible (dueño, 2026-12-24).

### **Planeta**

* Casillas de edificio: 6 de base (la 1 es la capital) y \+3 por cada especialización de distrito, hasta 21\.  
* Capital: una línea de edificios de capital por imperio (normal, colmena, máquina, Wilderness), por cuerpo (hábitat, Synaptic Lathe) o por designación (Resort World, Thrall World), todas de los archivos del juego. Al cambiar de línea se mantiene el nivel, o el más cercano por debajo. «Capital del imperio» es una casilla aparte; el Palacio Imperial y sus variantes la implican.  
* Distritos: urbano (2 casillas de especialización, mínimo 1 copia) y generador, minería y agricultura (1 casilla cada uno). Cada tipo de cuerpo define sus propios distritos (ecumenópolis, mundos colmena y máquina, mundos anillo, hábitats, Synaptic Lathe, mundos volcánicos, Gaia, tumba y reliquia). Total de copias ≤ tamaño del planeta.  
* Tamaño: el campo es el número de casillas de distrito, libre (1–50), porque características, barreras, modificadores, tradiciones y civismos lo cambian; su ayuda da los rangos de la wiki (planetas 12–25, lunas 10–15, mundos natales 18–21). Megaestructuras y hábitats tienen tamaño fijo (Ring World 10, Shattered Ring World 25, Habitat 6).  
* Los multiplicadores de especialización del cuerpo (×3 / ×5) se aplican a los empleos de especialización de cada copia de distrito, primaria y secundaria (dueño, 2026-11-19).  
* Inactivo, nunca borrado: un edificio cuya casilla se bloquea, que pierde sus requisitos o cuya especialización ya no permite su grupo sigue construido pero inactivo (sin empleos ni recursos), con marco amarillo y el motivo. Demoler es siempre manual. Vale también al cambiar de imperio o cargar un planeta (se dice cuántos quedaron inactivos).  
* Las elecciones que dejan de ser válidas se reinician con un aviso: designación → «sin designación»; especialización de distrito retirada (sus edificios quedan inactivos); opción de política → la de por defecto del grupo.  
* Empleos: «Empleos creados / Empleos que se suponen ocupados»; clic ±10, Ctrl/Cmd ±100, Mayús \= 100 % / 0 %.  
* Edificios: todos los del juego, generados de sus archivos. Las casillas de una especialización permiten los grupos de edificios de su zona del juego; las de base, todos menos los de extracción, caballeros y automatización. Los límites son los del juego (por planeta o por imperio). Los edificios que ningún jugador construye sin más (eventos, imperios caídos, civilizaciones pre-FTL) tienen sus propias categorías, cerradas al principio. Las tecnologías de Productividad de la capital dan a todos los empleos \+5 / \+10 / \+15 % de eficiencia en capital de nivel II / III / IV o más. La mano de obra automatizada ocupa esa parte de los empleos sin pops (sin vivienda, servicios ni mantenimiento de pops).

### **Características, barreras y modificadores del planeta (dueño, 2026-11-20)**

* Límite de distritos de recursos al revés: el usuario no elige las características del planeta; el simulador calcula las menos características de yacimiento que necesitan los distritos de recursos construidos en ese tipo de planeta (pestaña Cuerpo celeste). Aviso si salen menos de 4 o más de 15\.  
* Yacimientos estratégicos (los piden las especializaciones estratégicas): por defecto el peor (por ejemplo Crystalline Caverns \+0,05 en vez de Crystal Forest \+0,10); el usuario puede elegir otro.  
* Barreras seleccionables, solo las útiles: Collapsed Spire (reliquia), las cinco de Blazing Scourge, Nanite Harvest Basin, Shroudstone y Ruined Sanctum of the Dreamer, y las de origen (T5611: Árbol de la vida, Árbol joven de la vida, Cráter enorme, Región tocada por el Velo, Máquina armatoste). Las que solo quitan distritos se cubren con el tamaño manual.  
* Modificadores del planeta: lista seleccionable con efectos directos (recursos y también estabilidad, crimen, servicios, felicidad y otros valores del planeta). Todo texto que se muestra va en el idioma elegido.

### **Imperio**

* Rueda de éticas (3 puntos; gestalt es exclusiva), autoridades y civismos (máx. 3\) con sus reglas de requisito y exclusión. Las éticas absolutas (Willpower) cuestan 3 puntos, van en el anillo exterior de la rueda, cumplen los requisitos de su ética fanática y base, y se pueden elegir directamente, sin ideología, DLC ni proyecto (dueño, 2026-11-29).  
* Orígenes (T5604, T5609): se ofrecen los orígenes de 4.6.0 que se pueden jugar o actúan en el planeta, con sus reglas y efectos (distritos, vivienda, habitabilidad); Wilderness con su modelo completo (distritos, capitales, biomasa, simbiontes y designaciones propias).  
* Imperio nómada (T5609, T5612, T5613): casilla en la pestaña Imperio. Los orígenes nómadas la piden y los que piden un imperio no nómada la prohíben; decide los edificios, empleos, costes y zonas nómadas, y las designaciones: las 13 normales que piden no ser nómada no se ofrecen y las 15 arcas solo a un imperio nómada.  
* Los efectos de civismos que cambian los cálculos del planeta se aplican (dueño, 2026-12-04): producción, eficiencia, mantenimiento, unidad, felicidad, estabilidad, crimen y servicios; también sus empleos, edificios y distritos, los empleos automatizados y la velocidad de construcción. No se aplican costes y reembolsos, crecimiento de pops, reasentamiento, esclavos, facciones, atracción, habitabilidad ni sensores.  
* Políticas: económica, comercial (gestalt: logística), de producción (gestalt) y postura diplomática, con sus valores por defecto. Trade League y Holy Covenant se pueden elegir (se supone la pertenencia a la federación).  
* Edictos: pestaña propia; los que haya, guardados con el imperio. Se incluyen los que tienen efecto calculable en la economía o las condiciones del planeta; su coste es del imperio (se muestra, nunca se carga al planeta).  
* Nivel de vida de la especie fundadora: se elige uno, guardado con el imperio; si falta o deja de valer, el del imperio por defecto sin aviso.  
* Primero el imperio (T5602): sin éticas completas o sin autoridad, la pestaña Planeta dice «configura primero el imperio» con un botón a la pestaña Imperio. Lo que solo falla por requisitos del imperio sale desactivado con el motivo y «ajústalo en la pestaña Imperio».  
* Perfiles de imperio: se guardan por nombre (1–60 caracteres, único sin distinguir mayúsculas). Sin guardado automático: al editar aparece «●» y al cambiar de imperio o cargar un planeta con cambios sin guardar se pregunta Guardar / No guardar / Cancelar. Se recupera el último imperio elegido al recargar.

### **Dominador y sucursales (T5601)**

Una pestaña para todo lo que otro imperio construye en la colonia, en dos partes, cada una con su dueño, sus ajustes, sus casillas y sus edificios permitidos; las dos se guardan con el planeta.

* Posesiones del dominador: casilla «este imperio es súbdito y su dominador tiene posesiones en esta colonia»; el dominador es un perfil guardado (copiado, solo lectura) o uno a medida; el acuerdo da las casillas (término del límite 0–4, \+1 con Franchising, máx. 4). Cada posesión, una por colonia; una opción cuyas reglas fallan sale desactivada con el motivo. Su mantenimiento lo paga este planeta.  
* Sucursales (dueño, 2026-11-20): el planeta es el anfitrión y la sucursal es de otro imperio corporativo, cuyos civismos y legalidad se eligen en la pestaña. El mantenimiento lo paga el planeta anfitrión; los edificios ilegales pasan su bonificación de comercio a los empleos de criminal; el valor de la sucursal y los efectos del dueño se muestran como información, no en el saldo del planeta. Un edificio de sucursal por colonia.

### **Cálculo de la economía**

* Orden: 1 producción y mantenimiento base de los empleos → 2 bonificaciones por empleo (edificios, edictos, sucursales) → 3 eficiencia o cambio de mantenimiento → 4 % de la producción de empleos (también la política de producción por estrato) → 4a efecto de la estabilidad → 4b conversión del comercio → 5 producción y mantenimiento fijos → 6 multiplicadores de ética, autoridad, postura y edictos → 7 bonificaciones fijas del imperio (ingresos externos).  
* Los modificadores de la misma categoría se suman (dueño; sin verificar en los archivos, que no dicen cómo los combina el motor).  
* Efecto de la estabilidad: \+0,6 % por punto por encima de 50 y −1 % por punto por debajo, sobre la producción positiva de los empleos.  
* Mantenimiento de pops: el del tipo de especie y los bienes de consumo del nivel de vida por estrato.  
* Ingresos externos (influencia del imperio) aparte del saldo del planeta, con una línea «total con ingresos externos».  
* Coherencia: producido \+ consumido \= suma de las líneas del desglose \= saldo; si no, aviso de error.  
* Comparación A/B: fijar el planeta actual como escenario A; B es siempre el planeta en vivo; cada fila muestra A, B y la diferencia, verde si mejora y rojo si empeora. Solo en memoria.  
* Evolución de las reservas: por recurso, una reserva inicial y la reserva tras 1 / 12 / 60 / 120 meses; un saldo negativo es un déficit y se avisa de cuándo se acaba.  
* Tiempo de construcción total: suma, uno tras otro, de los niveles de capital, los edificios activos, cada copia de distrito y cada especialización, con la velocidad de construcción de civismos, origen y designación. Se construye de uno en uno; excepciones: Wilderness construye de 5 en 5, algunas arcas nómadas más de 1 a la vez y un principio nuevo de Willpower lleva a 2 edificios en paralelo (dueño, 2026-12-24, T5903). \+15 % de velocidad divide el tiempo entre 1,15 (dueño, 2026-12-24, T5904).  
* Los empleos automatizados no reciben la eficiencia de empleo de los pops (dueño, 2026-12-24, T5904).

### **Condiciones del planeta**

* Pops \= empleos ocupados \+ civiles manuales (consumen vivienda y servicios).  
* Felicidad (no gestalt): 50 \+ efecto de los servicios, entre 0 y 100\. Estabilidad: 50 \+ aprobación \+ estabilidad de empleos − penalización por falta de vivienda, entre 0 y 100\. Gestalt: sin felicidad; los servicios afectan directamente a la estabilidad.  
* Crimen por baja felicidad: solo se muestra (sin penalización inventada). En gestalt se llama desviación.  
* Cada valor va marcado como Manual (lo pone el usuario), Estimado (depende de una simplificación) o Derivado (sale de los datos). Felicidad y estabilidad manuales de −100 a 100 para fuentes no modeladas.

### **Guardado**

* Planetas e imperios en localStorage, con exportación e importación en JSON. Un archivo con versión de datos desconocida o más nueva se rechaza; los ids desconocidos se cambian por los de por defecto, nunca se inventan.  
* Imperio borrado: el planeta guarda una copia y muestra «sin imperio». Cargar un planeta sustituye al actual sin preguntar (solo preguntan los cambios del imperio sin guardar).  
* Importar partidas guardadas (dueño, 2026-12-24, T5608): sí, en dos fases (primero el imperio, luego un planeta), solo partidas de la versión de datos actual; cada versión futura tiene su propio lector y los anteriores se conservan. Pendiente de hacer: T5615 y T5616. El archivo se lee en el dispositivo del usuario, nada sale de él.

### **Simplificaciones conocidas**

* Reglas de acumulación propias del simulador (todas suman).  
* No se modelan: modificadores de uso de servicios, efecto del crimen en la estabilidad, facciones, eventos, rasgos, líderes, almacenamiento de recursos, crecimiento y ensamblaje de pops, especímenes, acuerdos de caravana, ventajas de ascensión, principios y pactos comerciales. Un edificio o empleo que depende de ellos lo dice en su tarjeta.  
* Políticas sin efecto en el planeta: militares, de investigación, sociales, Industrialism y otras diplomáticas.  
* Ideas para más adelante: valoración de recursos y retorno, cola de construcción, crimen con eventos, enlaces compartibles, búsqueda y orden de la biblioteca, favoritos, deshacer borrado, notas en tarjetas, exportación en lote.  
* Fuera de alcance: pops individuales, diseño de especies, asignación de estratos, desempleo, crecimiento y migración, facciones, galaxia, flotas, guerra, diplomacia e IA.

## **2.4 Árbol de tecnologías** {#2.4-árbol-de-tecnologías}

### **Objetivo**

Convertir los datos de tecnología del juego en un árbol explorable dentro de Codex Ignis: ver las tecnologías por área, campo y nivel, seguir los requisitos y lo que desbloquea cada una, buscar y filtrar, y consultar versiones anteriores del árbol según se actualiza el juego.

### **Créditos e inspiración**

Inspirado en el Stellaris Tech Tree de BloodStainedCrow (https\://bloodstainedcrow.github.io/stellaris-tech-tree/) y en su versión anterior de turanar. No se reutiliza código ni datos de esos proyectos (dueño, 2026-11-22): solo la idea (disposición por área y nivel, líneas de requisitos, explorar al hacer clic). Los créditos se ven en la página, en el pie y en CREDITS.md; «Enlaces útiles» pone nuestro árbol primero y el de BloodStainedCrow como inspiración.

### **Fuentes y versiones**

* La fuente son los archivos del juego, con el extractor propio; la wiki ya no es fuente (dueño, 2026-11-22).  
* Un archivo de datos por versión del juego; una versión nueva se añade, nunca sobrescribe la anterior. Selector de versión en la página y la versión en cada ficha.  
* Comparar dos versiones: tecnologías añadidas, quitadas y cambiadas (coste base, nivel, requisitos), cada una enlazada a su nodo.

### **Página**

* Una ventana para las tres áreas (Física, Sociedad e Ingeniería) en filas, una encima de otra, con fondo teñido (azul, verde, naranja), un solo desplazamiento y zoom; columnas por nivel (0–5) y una fila por campo. Botones para saltar a cada área. En móvil, la misma disposición; el árbol se desplaza de lado dentro de su ventana, nunca la página.  
* Nodos: icono, nombre, nivel y tipo. Líneas de requisitos, también entre áreas.  
* Estados: normal, seleccionada, requisito de la seleccionada, desbloqueada por la seleccionada (toda la cadena en las dos direcciones), y colores por tipo (inicial, rara, peligrosa, repetible, de evento). Un segundo clic o Escape quita la selección.  
* Ficha: coste base, nivel, tipo, área y campo, descripción, variantes, requisitos y «lleva a», otros requisitos, desbloqueos (enlazados a Architect), efectos, peso como información, niveles repetibles, DLC y versión. En escritorio flota en la esquina superior derecha sin mover el árbol; en móvil es una hoja inferior.  
* Búsqueda por nombre (sin distinguir acentos ni mayúsculas, todas las palabras) y filtros por área, campo, nivel, tipo y DLC. Filtro de DLC (propuesta de Claude, 2026-12-23, T5501): un desplegable con una casilla por DLC, «Todos» y «Ninguno»; una tecnología se ve si están marcados todos sus DLC; el juego base siempre está; la elección se guarda en el navegador y «Quitar filtros» no la toca.  
* Zoom y desplazamiento con botones, Ctrl \+ rueda, pellizco y teclas; enlace directo tech-tree.html\#\<id\>.  
* Tecnologías peligrosas (dueño, 2026-12-24, T5701): un botón de spoiler con por qué son peligrosas, de los archivos de la última versión. Pendiente de hacer.

### **Ideas para más adelante**

* Marcar tecnologías investigadas, calcular lo que falta para un objetivo y guardar una ruta de investigación.  
* Simulación del sorteo de investigación y de los niveles: fuera de alcance; los pesos son solo información.

## **2.5 Testellaris** {#2.5-testellaris}

### **Objetivo**

Un juego de preguntas corto y para repetir, para quien conoce Stellaris: preguntas cada vez más difíciles, conservar las vidas, usar cada comodín en su momento e intentar entrar en el salón de la fama compartido. Cada pregunta enseña algo: al final, cada fallo muestra la respuesta correcta, una explicación corta y su fuente.

### **Reglas (dueño, 2026-11-22)**

* Cinco niveles, de lo que ve cualquier jugador en sus primeras partidas a lo que solo sale leyendo los archivos: 1 Primitivo, 2 Espacial, 3 Potencia galáctica, 4 Ascendido, 5 Imperio caído (nombres en borrador).  
* Se empieza en el nivel 1 y se sube tras 5 aciertos en el nivel actual; el 5 no tiene techo. Primero se sortea la categoría, a partes iguales entre las elegidas, y luego una pregunta de esa categoría (dueño, T4403). Nunca se repite una pregunta en la misma partida y se evitan las 200 últimas.  
* 3 vidas; un fallo quita una y muestra la respuesta correcta. No se recuperan vidas.  
* Cuatro comodines, uno por categoría, cada uno una vez por partida, antes de responder y solo uno por pregunta (dueño, T4502): 50 % (Ingeniería, World Cracker: quita dos respuestas falsas y la pregunta vale la mitad), Saltar (Sociedad, Galactic Administration: cambia la pregunta por otra del mismo nivel), Segunda oportunidad (Física, Deflectors: tras un fallo se elige otra vez sin perder vida) y Reciclar (Unidad, Enhanced Recycling: devuelve al azar uno de los otros ya gastados). Nombres oficiales del juego e iconos del juego.  
* Puntos: 100 × nivel por acierto (la mitad con 50 %); partida completada: \+250 por vida que quede. La partida acaba sin vidas, al completar el banco o con «Rendirse» (con confirmación); los puntos cuentan siempre.  
* Sin tiempo límite: va de conocimiento, no de velocidad de lectura.  
* Filtro de DLC: los DLC instalados con el juego que cambian el juego, todos marcados por defecto, con «Todos» y «Ninguno». Una pregunta sale solo si están marcados todos sus DLC. Un solo salón de la fama para todos los filtros; cada entrada guarda cuántos DLC tenía marcados.

### **Preguntas**

* Cuatro respuestas distintas y solo una correcta según los datos; las falsas son del mismo tipo y se comprueba que son falsas con los mismos datos. Nombres oficiales del juego en cada idioma, nunca traducidos a mano. Sin preguntas negativas salvo que las cuatro respuestas estén claras, sin «todas las anteriores».  
* Fuentes (dueño, 2026-11-26): los datos extraídos del juego y la wiki de la comunidad (copias 4.5.2 y 4.6), nunca la memoria. Lo que es un número o un nombre del juego se comprueba con los datos y, si no coincide, ganan los datos. Las preguntas de la wiki se escriben con palabras propias, nunca copiadas.  
* Fuente en la página (dueño, T4503): tras cada respuesta, una frase legible con la fuente y, debajo, el archivo y la clave o el artículo y la sección.  
* Categorías (dueño, 2026-11-26): Ingeniería (naranja, las cifras), Física (azul, cómo funcionan la galaxia y sus mecánicas), Sociedad (verde, especies y cómo se construyen los imperios) y Unidad (azul celeste \#b2f8f7, identidad del imperio e historia de la galaxia). Las cuatro, equilibradas en total y en cada nivel (±20 % de la media), solo añadiendo preguntas, nunca quitando las buenas.  
* Combate (dueño, 2026-12-04): un tema propio, prioritario; cómo funciona una batalla y qué elección contrarresta cuál.  
* Bancos por versión: cada versión del juego tiene su banco y su salón de la fama; la última es la de por defecto. Banco 4.5.4 (dueño, 2026-12-24, T5908): deja de hacer las 17 preguntas de la wiki quitadas del banco 4.6.0; en general no se mantienen preguntas ni datos antiguos, se trabaja siempre con la última versión.

### **Salón de la fama**

* Un top 10 compartido sin cuentas. Cada entrada: nombre, puntos, nivel alcanzado, preguntas respondidas, aciertos, DLC marcados, versión y fecha.  
* Nombre de 1 a 10 caracteres de cualquier alfabeto, con espacio, guion, guion bajo y punto; sin emoji. Solo se pide si la puntuación entra en el top 10\. Filtro de palabras definitivo (dueño, 2026-12-24, T5902).  
* Servidor: función de Vercel con MongoDB Atlas. Sin conexión, se usa un top 10 local y se avisa.  
* Antiabuso: validación del envío, reglas del nombre, puntuación plausible, como mucho 5 envíos cada 10 minutos por cliente (con un hash de la IP que caduca a las 24 horas; la IP nunca se guarda) y moderación del dueño directamente en MongoDB.

### **Página**

* Inicio: título, reglas cortas, versión, filtro de DLC, categorías, botón Empezar y el top 10 de esa versión.  
* Pregunta (dueño, T4501): fondo teñido con el color de la categoría, cuatro respuestas en cuadrícula de 2 × 2 (también en móvil desde 360 px), arriba el nivel, el número de pregunta y los puntos (solo números, con iconos del juego) y las vidas como 3 corazones.  
* Tras cada respuesta: acierto o fallo, la respuesta correcta y la explicación. Final: puntos, nivel, aciertos, comodines usados y los fallos con su respuesta, explicación y fuente.  
* Primero móvil: 320 px sin desplazamiento lateral, botones de al menos 44 px; teclado (1–4 o A–D) y lector de pantalla.

## **2.6 Shipyard** {#2.6-shipyard}

Diseñador de naves y flotas: aplazado hasta después de la versión 1.0 (dueño, 2026-12-03). Nombre «Shipyard», igual en todos los idiomas (dueño, 2026-12-10).

# **3\. Datos y fuentes** {#3.-datos-y-fuentes}

* Los datos salen de los archivos del juego instalado con el extractor propio, nunca se modifican. Siempre los de la última versión disponible (dueño, 2026-12-24); las anteriores quedan como versiones previas.  
* Los archivos del juego mandan sobre la wiki, sin preguntar (dueño, 2026-12-04). La wiki solo es fuente de preguntas de Testellaris, comprobadas con los archivos.  
* Los nombres del juego son siempre los oficiales de su localización.

# **4\. Idiomas** {#4.-idiomas}

* La interfaz de Architect y del árbol se ofrece en los diez idiomas oficiales del juego; Testellaris en español, inglés y japonés. Los nombres del juego son los oficiales de cada idioma.  
* Los textos de la interfaz se escriben en español, inglés y japonés; los otros siete idiomas se revisan con los nombres oficiales del juego, que se dan por buenos porque no hay revisores nativos (dueño, 2026-12-24, T5917).  
* Wiki: el dueño escribe en español y Claude traduce al inglés y al japonés cuando se lo pide (dueño, 2026-12-24, T5916).

# **5\. Aspecto y temas** {#5.-aspecto-y-temas}

Un solo tema oscuro para todo el sitio, con aspecto de terminal de ciencia ficción: fondo verde casi negro con una rejilla suave, texto verde claro y un verde lima como color de acento; rojo para déficits, errores y borrar, amarillo para avisos y cambios sin guardar. No hay tema claro. (Redacción de Claude a partir de la web actual, aceptada por el dueño, 2026-12-24.)

Letras: Orbitron para títulos e interfaz y una letra monoespaciada para datos y números.

Todas las páginas comparten la misma cabecera con los enlaces a las herramientas, repartidos por igual entre las líneas (T5910), el selector de idioma (se recuerda la elección; si no hay, el idioma del navegador) y el mismo pie.

Iconos: los del propio juego siempre que tenga sentido, sin límite (T5911).

Móvil: por debajo de 700 px cada página pasa a una columna; nunca hay desplazamiento lateral de la página.

Se respeta la preferencia de reducir el movimiento del sistema.

# **6\. Cuentas y privacidad** {#6.-cuentas-y-privacidad}

* Sin cuentas. Lo que se guarda va en el navegador (localStorage): planetas e imperios de Architect, progreso de los bingos, preferencias del árbol y de Testellaris.  
* Salón de la fama: nombre, puntos y fecha; hash de la IP durante 24 horas. La página de privacidad lo describe.  
* Responsable del tratamiento (dueño, 2026-12-24, T5901): el alias «Ignis» (Ignis Stellaris) con su canal de YouTube; base legal: el consentimiento.  
* Las partidas guardadas que se importen se leen en el dispositivo del usuario y no salen de él.

# **7\. Rendimiento y alojamiento** {#7.-rendimiento-y-alojamiento}

* Sitio estático en Vercel, sin paso de compilación; la única parte de servidor es la función del salón de la fama, con MongoDB Atlas.

# **8\. Publicación y versiones** {#8.-publicación-y-versiones}

* Cada versión del juego tiene sus propios datos; una versión nueva se añade sin borrar la anterior y pasa a ser la de por defecto.  
* Publicar en producción necesita el visto bueno del dueño.

# **9\. Origen** {#9.-origen}

Pasado al DDW el 2026-12-24 (T6001) desde PLANET\_SIM\_GDD.md, TECH\_TREE\_GDD.md y TESTELLARIS\_GDD.md y las tareas hechas de tasks.md. Los detalles técnicos están en la pestaña CLAUDE. Fuera: el historial de tareas, las tablas de valores que ahora salen de los datos generados del juego (tipos de cuerpo, edictos, niveles de vida, orígenes) y las marcas de verificación pendientes. Los nombres del juego se dejan como en los GDD (en inglés) hasta revisarlos con los nombres oficiales.

# **1\. Directrices para implementación con CLAUDE**

## **Stack and architecture**

* Static site, vanilla JS ES modules, no build step, hosted on Vercel; the only server code is api/hall-of-fame.js (MONGODB\_URI, database CodexIgnis, collections HallOfFame and rate). Images from STELLARIS\_ASSETS\_BASE (js/asset-config.js; file list in StellarisAssetsFileTree.txt); UI icons in img/ui/.  
* Game data: tools/extract/ reads the installed game files into data/generated/\<rulesetId\>/ (GAME\_FILES\_EXTRACTOR.md); report\_differences.py and compare\_versions.py write reports/\<rulesetId\>/. Generated JS files are never edited by hand: fix the generator or the extractor.  
* Versions: js/data-version.js registers DATA\_COLLECTIONS with rulesetId, source and verification (unverified \| wiki-verified \| game-data-verified \| approximated \| unsupported), exceptions in PROVENANCE\_OVERRIDES.  
* Tests: python tests/policies-smoke.py \--block-remote \--quiet \[areas\] (Playwright, English UI, from the root); areas are the modules of tests/smoke/.

## **Architect**

* Shared state js/planet-state.js. Modules, one responsibility each: planet-sim.js (entry, refresh()), planet-sim-state.js (edited planet; registers job swaps before JOBS is read), planet-sim-rules.js (capitals, districts per body, slots, caps, deposits, blockers, modifiers, requirements), planet-sim-economy.js (computeTotals(), staffing), planet-sim-text.js (names, icons, formats, isEmpireRule), sim-text-helpers.js, planet-sim-dom.js, planet-sim-tabs.js, one view per tab (planet-sim-planet-ui.js, \-catalog-ui.js, \-jobs-ui.js, \-production-ui.js, \-conditions-ui.js, \-body-tab.js, \-branch-tab.js, \-holdings-ui.js), planet-sim-config.js (capture/apply), planet-sim-events.js, planet-sim-deeplink.js (architect.html\#building=\<id\> / \#district=\<id\>). Others: empire.js, empire-profiles.js, celestial.js, planet-summary.js, planet-library(-ui).js, confirm-dialog.js, info-panels.js, stacking-rules.js, scenario-compare.js, stockpile-timeline.js, concept-icons.js, planet-sim-stat-pills.js. Module names (planet-sim-\*) and localStorage keys did not change with the Architect rename.  
* Data: planet-data.js (CAPITAL\_LINES), body-type-data.js (bodyTypeRules, jobSwaps), empire-data.js, civic-rules.js, designation-data.js, celestial-data.js, planetary-features-data.js (BLOCKERS, STRATEGIC\_DEPOSITS), planet-modifier-data.js, policy-data.js, edict-data.js, branch-office-data.js, overlord-holding-data.js, living-standard-data.js, origin-data.js. Generated: game-job-data.js (build\_sim\_jobs.py from jobs.json and scripted\_triggers.json), game-building-data.js (build\_sim\_buildings.py; old ids kept in sim\_building\_ids.json), civic-effects-data.js (build\_civic\_effects.py), build-time-data.js (build\_build\_times.py), tech-unlock-links.js (tools/build-tech-links.mjs). tests/smoke/sim\_coverage.py fails if a game job or building is missing.  
* Conditions: tools/extract/sim\_conditions.py turns a game condition into a rule of js/building-requirements.js. In what the game gives, an absent condition is never met (ruleHolds); in what a building requires, it is shown and never blocks. Body ids follow js/celestial-data.js (ringworld, shatteredRingworld, savannah for has\_climate \= dry).  
* Job swaps: every source adds its base job (gestalt drones via gestalt; Dystopian Society elite Enforcers), then each base job becomes the met swap with the highest weight (ties: data order); a swapped job keeps its base job's data. jobChain: modifiers from the job, the job it replaces and the individualist job of a drone, plus its economic categories. manualJobs holds jobs no building or district gives.  
* Conventions: building and job effects stored ×100, divideEffect() once when computing; jobs, pops, housing and amenities displayed ×100 (100 \= 1 pop). CSS: never set display on an element toggled with hidden without :not(\[hidden\]).  
* Calculation order: CALCULATION\_ORDER in stacking-rules.js (texts modifierOrder\*). Consistency check tolerance 0.001. Net breakdown lines show the game modifier icons (ICONS.md).  
* Saved data: localStorage codex-ignis-empires, codex-ignis-planets, codex-ignis-last-empire. JSON export/import {type: planet \| empire}; missing or unsupported rulesetId or newer schemaVersion rejected; new id on import. Planet: schemaVersion 1, rulesetId, name, celestialTypeId, designationId, planetSize, capitalTier, districts, built, staffingOverrides, empireId, empireSnapshot, noEmpire, and optional manualConditions, policyIds, civilians, neuralChips, edicts, branchOffice, overlordHoldings, strategicDeposits, blockerIds, planetModifierIds, civicInputs, manualJobs, empireCapital. Empire: schemaVersion, rulesetId, id, name, ethicIds, authorityId, originId, civicIds, speciesType, policyIds, edictIds, livingStandardId, nomadic flag. Optional fields keep schemaVersion 1\.  
* Save import (T5615, T5616): a .sav is a zip with meta and gamestate in the game's text format; read in the browser with DecompressionStream, only the player's country and the chosen planet; one reader per data version, old readers kept.

## **Tech tree**

* Data file js/tech-data/\<rulesetId\>.js (export TECH\_DATA) built by tools/extract/build\_tech\_data.py; versions listed in js/tech-versions.js (one entry per file, newest isCurrent); the page loads only the chosen file (?version=, then the stored choice, then the current one). Comparison in js/tech-tree-compare.js. Validation in js/tech-tree-validate.js (prerequisites exist, no cycles, unique ids, area, field and tier).  
* Record: id (game key), name, description, area, field, tier, baseCost, kind (repeatable \> starter \> event \> dangerous \> rare \> normal) plus all flags, prerequisites, requirements (potential block, NOT → not: true), unlocks (buildings, districts, edicts, deposits; sim links via report\_differences.py matcher), effects, drawWeight, dlc, icon (technologies/\<texture\>.png, always filled), variants (technology\_swap, never nodes), repeatable {costPerLevel, levels}.  
* New version: extract\_all.py → report\_differences.py → build\_tech\_data.py \--data data/generated/\<rulesetId\> (never \--out an old file) → entry in tech-versions.js (move isCurrent) → icons to StellarisAssets and regenerate StellarisAssetsFileTree.txt, register in data-version.js → smoke tests.  
* Texts: js/i18n-tech-tree.js (es/en/jp) and js/ui-texts/\<code\>.js for the other seven languages; game names from js/game-names/\<lang\>.js. Tests: tests/smoke/tech\_tree.py and tests/tech-data-check.mjs with the fixtures of tests/fixtures/tech-tree/. DLC filter stored in localStorage techTreeDlcOff.

## **Testellaris**

* Bank data/testellaris/\<rulesetId\>/questions.json {rulesetId, gameVersion, count, questions}; schema and validator tools/testellaris/question\_bank.py (TOPICS, CATEGORIES, TOPIC\_CATEGORY); generator tools/testellaris/generate\_questions.py (TEMPLATES, MODULES, MODULES\_460, RULESETS, TEMPLATE\_CATEGORY, CAPS, balanced, wiki\_copies); review tools/testellaris/review\_bank.py (review.json, CATEGORY\_TOLERANCE, copied-text check of 8+ words). Wiki questions: wiki\_46.py (source.version "4.6"), wiki\_checked\_460.py (HOLDS, REWRITES, DROPPED).  
* Question record: id \<topic\>.\<template\|hand\|wiki\>.\<game id or slug\>, tier, topic, category, dlc, source {file, key, loc} or {kind: wiki, article, section, version}, text/answers/explanation in es/en/jp, correct, optional icon.  
* Generator tier: the higher of the template minimum and the item's obscurity; at most 40 questions per template and tier, chosen by a hash of the id; combat at most 24 per category and tier.  
* Page: testellaris.html, js/testellaris\*.js, js/i18n-testellaris.js; localStorage testellaris-version, testellaris-categories-off and the last 200 question ids. API: GET top 10, POST one entry; body under 1 KB; rate limit 5 POST per 10 minutes keyed by a salted IP hash with a 24 h TTL index; word list api/\_lib/blocked-words.js.

## **Implementation decisions**

* The Architect, tech tree and Testellaris designs were in PLANET\_SIM\_GDD.md, TECH\_TREE\_GDD.md and TESTELLARIS\_GDD.md until 2026-12-24 (T6001); the full text, with the audit tables (body types, edicts, living standards, origins), is in git history and in \_to\_delete/.

# **1\. Directrices para implementación con CHATGPT**

