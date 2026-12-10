# Decisiones por revisar

Solo lo que aún necesita la respuesta del dueño. No aparece aquí lo que ya dice un GDD (aceptado, dueño 2026-12-04), los valores sacados de los archivos del juego (siempre mandan sobre la wiki) ni los detalles técnicos sin nada que elegir. Cuando el dueño responde una, la respuesta pasa a su GDD y la entrada se borra de aquí. Dentro de cada grupo, las más nuevas primero.

La revisión del 2026-12-04 cerró las demás entradas. Las menciones antiguas de este archivo («DECISIONS_TO_REVIEW.md, T1402»…) se refieren al texto completo: `git show cea40c6:DECISIONS_TO_REVIEW.md`.

## Legal y publicación
- [ ] **Página de privacidad** (T4304): no dice quién es el responsable del tratamiento ni la base legal (el contacto ya está puesto). Sus textos son borradores, no asesoramiento legal.
- [ ] **Filtro de palabras del salón de la fama** (T4302): revisar la lista provisional de `api/_lib/blocked-words.js`. Falso positivo conocido: los nombres que contienen «disputa».

## Comprobar en el juego
- [ ] **Cola de construcción** (T2601): ¿cuántos edificios y distritos construye un planeta a la vez sin bonificaciones? No está en los archivos del juego; sin ese dato, Arquitecto solo da el total de construirlos uno tras otro.
- [ ] **Mano de obra automatizada y velocidad de construcción** (T5117): los archivos no dicen cómo los combina el motor. Arquitecto entiende que los empleos automatizados no reciben la eficiencia de empleo de los pops y que +15 % de velocidad de construcción divide el tiempo entre 1,15. ¿Es lo que muestra el juego?
- [ ] **Guía de crecimiento de naves biológicas** (T2533): da +3 de crecimiento por el aura del Gigante; en los archivos de 4.6.0 el aura que pueden montar las naves biológicas da +2 (la de +3 es solo de las arcanaves). ¿Se corrige la guía? Sus costes totales de naves dependen de los diseños de las capturas y también hay que comprobarlos.
- [ ] **Orden del bingo de orígenes** (T2402): sigue el orden de los archivos del juego; ¿es el de la pantalla de creación de imperio?
- [ ] **Testellaris, DLC de algunas preguntas** (T4402, T4404–T4406): las preguntas del Velo y psiónicas están marcadas como juego base, y el DLC de algunos modificadores, puestos del consejo y paragones se dedujo. Una etiqueta equivocada muestra la pregunta a jugadores sin ese DLC.

## Elecciones
- [ ] **Testellaris 4.5.4** (T4408): 17 preguntas de la wiki se dejaron fuera del banco 4.6.0 porque los archivos ni las confirman ni las contradicen, pero el banco 4.5.4 aún las hace (`DROPPED` en `tools/testellaris/wiki_checked_460.py`). ¿Se quitan también allí?
- [ ] **Principios que comparten casilla** (T1504): 11 casillas juntan varios nombres (Pescadores / Máquinas marinas…), algunos son principios distintos en el juego. ¿Se separan? Cambia el bingo y la lista de principios de Arquitecto.
- [ ] **Menú de la cabecera** (T5011): con cinco enlaces ocupa dos líneas entre unos 700 y 900 px de ancho.
- [ ] **Iconos de la wiki** (T4803): «como mucho una vez por línea» se entendió por concepto, así que una línea que nombra tres tipos de arma muestra tres iconos.
- [ ] **Casilla provisional del bingo de DLC** (T4602): el icono del juego solo mide 48 px y se ve borroso; el logotipo es nítido pero muy ancho.
- [ ] **Bingo de autoridades** (T2406): ¿se mantiene la casilla genérica «Alineamiento dictatorial» junto a sus cuatro versiones de gobernante? «Sin gobernante» es un nombre nuestro para la vacante.
- [ ] **Edificios ideológicos en español** (T2531): el texto del juego da «Ciudadela del Ideología»; arreglarlo necesita un nombre escrito a mano.
- [ ] **21 imágenes sin usar** (T2307): ¿se borran? En `img/`: `discord.png`, `twitch icon.png`, `youtube icon.png`, `Wallpaper banner.png`, `we want you.jpg`, `naves/Crucero portahangares con defensas de corto alcance.png`; en `img/ui/`: `blocker_frame_red`, `building_slot_bg`, `building_slot_used_bg`, `Colony_type_automated`, `Diplomacy_opinion`, `Diplomacy_restore_community`, `Faction_support`, `Focus_core`, `Focus_development`, `Job_clerk`, `Menu_icon_leaders`, `Menu_icon_technology`, `Menu_icon_traditions`, `No`, `Yes` (`.png`).

## Traducciones
- [ ] **Artículos solo en español** (T2207): `diseño-flotas-fauna-espacial`, `flotas-contra-crisis` y el oculto `lista-de-deseos-ignis` necesitan una traducción humana al inglés y al japonés.
- [ ] **Revisión nativa**: los textos de la interfaz en jp, pt, fr, de, ko, pl, ru y zh, las preguntas de Testellaris en jp y los textos del simulador en es son borradores (los nombres del juego son los oficiales).
