# Flujo de trabajo — Codex Ignis (proyecto web)

Este documento es para ti, el dueño. Claude lee las mismas reglas en inglés en `CLAUDE.md`: cuando cambie una regla, se cambian los dos archivos en el mismo commit.

La **parte 1** vale para cualquier proyecto web y se puede copiar tal cual a otro. La **parte 2** es lo propio de Codex Ignis.

---

# Parte 1 · Proyecto web

## 1. Idiomas

- **En español:** los archivos que tú lees o editas: `README.md`, `WORKFLOW.md`, `tasks.md`, `tasks-history.md`, `DECISIONS_TO_REVIEW.md`, los GDD (`*_GDD.md`) y cualquier otro documento que tengas que leer. También cada línea que Claude añade en ellos (tareas, «Prueba manual», «Bloqueada», decisiones).
- **En inglés:** lo que solo usa Claude, para ahorrar los tokens de traducir: `CLAUDE.md`, `.claude/auto-tasks.json`, los documentos técnicos, el código, los comentarios, las pruebas, los informes generados y los mensajes de commit.
- Los **nombres** de archivos, carpetas, ids, claves y ámbitos de commit van siempre en inglés, aunque el contenido esté en español.
- Archivo nuevo: en español si lo vas a leer o editar tú; si no, en inglés.
- Los textos que ve el usuario de la web van en los idiomas de la web (parte 2), no siguen esta regla.

## 2. Documentos

| Archivo | Idioma | Para qué |
|---|---|---|
| GDD de cada herramienta (`<HERRAMIENTA>_GDD.md`) | español | Reglas y decisiones de diseño. Todo lo que dice está aceptado por ti. |
| `tasks.md` | español | Solo las tareas pendientes, por secciones. |
| `tasks-history.md` | español | Secciones terminadas. |
| `DECISIONS_TO_REVIEW.md` | español | Solo lo que necesita tu respuesta. |
| `README.md` | español | Estructura, pruebas y despliegue. |
| `WORKFLOW.md` | español | Este flujo. |
| `CLAUDE.md` | inglés | Este flujo y las reglas del proyecto, para Claude. Se carga solo en cada conversación. |
| `.claude/auto-tasks.json` | inglés | Ajustes del bucle automático. |

## 3. De la idea a producción

### 3.1 Idea → GDD
1. Escribes la idea, el guion o el GDD y se lo pasas a Claude.
2. Cada herramienta nueva empieza con **una tarea de diseño** que escribe o completa su GDD: objetivo, alcance (y lo que queda fuera), principios, reglas, datos y sus fuentes, idiomas, formato de enlaces o de guardado, y cómo se prueba. El código va después.
3. **Regla #1:** nunca se inventan cifras, reglas ni nombres. Si falta un dato, se pregunta.
4. Tus decisiones se citan con fecha: «(dueño, 2026-12-05)». Cuando apruebas el GDD, todo lo que dice queda aceptado.

### 3.2 GDD → tareas
1. Claude convierte el GDD en una **sección** de `tasks.md` con una tarea por paso (formato en el §4).
2. Las peticiones nuevas, ya sean tuyas, de revisores o de Discord, entran como **secciones nuevas** con su origen y fecha: «## 56 · Arquitecto: feedback de revisores (dueño, 2026-12-05)».
3. El orden del archivo es el orden de ejecución. Una tarea que depende de otra anterior no se bloquea: solo se bloquea lo que te necesita a ti.
4. Lo que se aplaza (por ejemplo, para después de la 1.0) se queda en su sección como bloqueado, con el motivo y la fecha.

### 3.3 Ejecución
- **Bucle automático** para las secciones grandes (§7).
- **Sesión interactiva** para planificar, cambiar documentos, arreglos sueltos y repasar feedback.

### 3.4 Ciclo de cada tarea
1. **Hacer** lo que dicen la tarea, sus notas y el GDD. Si falta contenido (textos, datos), Claude escribe un borrador marcado como propuesta.
2. **Comprobar:** si ha tocado código o datos, pasa las pruebas del proyecto hasta que no falle ninguna, y una función nueva añade sus propias pruebas. Si solo ha tocado documentos, no hacen falta pruebas.
3. **Mantener los documentos al día:** las decisiones de diseño van al GDD, las preguntas para ti a `DECISIONS_TO_REVIEW.md` y los cambios de estructura, archivos o pruebas al `README.md`.
4. **Marcar** la tarea `[x]`, recalcular el progreso y añadir debajo «Prueba manual: qué abrir y qué debería verse», en una o dos frases.
5. **Commit y push** (§5 y §6). Ese push ya es el paso a producción.
6. **Si no se puede hacer** (tu decisión, arte final, cuentas, pagos): no se marca; se añade «❓ Bloqueada: <la pregunta concreta>» y se sigue con la siguiente.

### 3.5 Revisión
1. Pruebas cada tarea con su «Prueba manual».
2. Respondes `DECISIONS_TO_REVIEW.md`: tu respuesta pasa al GDD y la entrada se borra.
3. Lo que encuentres tú o los revisores entra como sección nueva (§3.2).
4. En las sesiones interactivas, las secciones terminadas pasan a `tasks-history.md`.

### 3.6 Entrega = paso a producción
- En un proyecto web, **la entrega es el paso a producción, y el despliegue es un push a `main`**: Vercel despliega solo cada push. Da igual que lo haga Claude o que lo hagas tú a mano.
- Por eso **cada push es una publicación**: nunca se sube un commit con pruebas que fallan.
- Lo que tienes que revisar antes de anunciar una versión (textos legales, contenido) está en `DECISIONS_TO_REVIEW.md`, grupo «Legal y publicación».

## 4. Formato de `tasks.md`

```markdown
> Progreso: **0 / 3 tareas (0%)**

## 56 · Título de la sección (dueño, 2026-12-05)
Contexto de la sección, si hace falta.
- [ ] **T5601** Qué hacer, en una línea que se entienda sola
  - Modelo: sonnet
  - Nota: detalles y respuestas tuyas
  - ❓ Bloqueada: la pregunta concreta para ti
  - Prueba manual: qué abrir y qué debería verse (la añade Claude al terminar)
```

- **Id:** `T<sección><paso>`, dos cifras cada parte (T5601 = sección 56, paso 1). Sin más alias.
- `Modelo: sonnet` en las tareas que no necesitan Opus (traducir o revisar textos, cambiar datos o documentos sin tocar código). Sin esa línea se usa Opus.
- El bucle lee `Progreso`, `Modelo:`, `❓ Bloqueada:` y `[x]` tal cual: no se cambian esas palabras.
- Si hay una sección de verificación final, va siempre la última.
- El trabajo nuevo que aparece por el camino entra como tarea nueva, con el siguiente id libre de su sección.

## 5. Commits

- **Conventional Commits en inglés:** `tipo(ámbito): resumen`, en imperativo, en minúscula y con 72 caracteres como máximo.
- **Tipos:** `feat`, `fix`, `refactor`, `perf`, `test`, `docs`, `style`, `chore`.
- **Ámbito:** el nombre de la herramienta o de la parte común (la lista de este proyecto está en la parte 2). Uno por commit.
- **Id de la tarea:** en el cuerpo, como línea final `Task: T5601` (una línea por tarea si el commit cierra varias), nunca en el título. Es lo más barato: el bucle ya lo escribe así, no ocupa sitio en el título y `git log --grep "Task: T5601"` lo encuentra. Los commits sin tarea (planificación, documentos) no llevan `Task:`.
- **Última línea:** `Co-Authored-By: Claude <noreply@anthropic.com>`, igual en el bucle y en las sesiones.
- **Un commit por tarea:** se juntan dos tareas pequeñas que tocan lo mismo y se parte una muy grande.

Ejemplo:
```
feat(bingo): keep the marked cells of every bingo

Task: T5401
Co-Authored-By: Claude <noreply@anthropic.com>
```

## 6. Ramas y push

- Todo en `main`: sin ramas, sin pull requests y sin etiquetas.
- **Push justo después de cada commit.** Si el remoto tiene commits nuevos, `git pull --rebase` y push otra vez. Nunca se fuerza. Si el push falla, Claude avisa y deja el commit en local.

## 7. Bucle automático (`auto-tasks`)

- Se lanza **una sección por terminal**. La siguiente se abre solo cuando acaba la anterior; nunca dos a la vez, porque comparten la misma copia del repo.
- Cada sección es una conversación sin nadie mirando que hace sus tareas en orden, con un commit y un push por tarea.
- Mientras corre, no se edita ni se hace commit a mano en el proyecto.
- Para pararlo: crea `.claude/auto-tasks/STOP` (para entre dos secciones) o pulsa Ctrl+C en su terminal (la tarea a medias la termina la siguiente ejecución).
- Sus ajustes (`.claude/auto-tasks.json`): modelo por defecto `opus`, push activado y la forma de comprobar cada tarea. Las reglas las lee de `CLAUDE.md`.

---

# Parte 2 · Codex Ignis

## 8. Herramientas y sus GDD

| Herramienta | Página | GDD | Ámbito de commit |
|---|---|---|---|
| Wiki | `index.html`, artículos en `js/content.js` | — | `wiki` |
| Bingo | `bingo.html` | — | `bingo` |
| Arquitecto (simulador de planetas; se renombra en T5804) | `planet-sim.html` | `PLANET_SIM_GDD.md` | `architect` |
| Árbol de tecnologías | `tech-tree.html` | `TECH_TREE_GDD.md` | `tech-tree` |
| Testellaris | `testellaris.html`, `api/` | `TESTELLARIS_GDD.md` | `testellaris` |
| Shipyard (diseñador de naves y flotas, después de la 1.0) | `ship-designer.html` | se escribe en T5001 | `shipyard` |

**Ámbitos comunes:**
- `site`: cabecera, pie, páginas legales, 404, CSS común y configuración de Vercel.
- `i18n`: textos y traducciones.
- `extract`: el extractor y los datos generados.
- `tests`: solo las herramientas de prueba compartidas.
- `tasks`: `tasks.md`, `tasks-history.md` y `DECISIONS_TO_REVIEW.md`.
- `workflow`: `CLAUDE.md`, `WORKFLOW.md` y `.claude/`.
- `readme`: el `README.md`.

Los ámbitos antiguos ya no se usan: `sim`, `simulator`, `sim-data` y `planet-sim` pasan a `architect`, `content` a `wiki` y `ship-designer` a `shipyard`.

Documentos técnicos, solo para Claude y en inglés: `GAME_FILES_EXTRACTOR.md`, `LOCALISATION_PLAN.md` e `ICONS.md`.

## 9. Datos del juego

- **Versión actual:** Stellaris 4.6.0 (decisión del 2026-11-28, T2526), que se lee de la instalación con el extractor y nunca se modifica. Los datos 4.5.4 ya generados se conservan como versión anterior.
- **Prioridad de las fuentes:** los archivos del juego mandan sobre la wiki, sin preguntar. La wiki solo sirve como fuente de preguntas de Testellaris, y siempre se comprueba con los archivos.
- Si falta un dato, la tarea se bloquea; nunca se inventa.

## 10. Textos del sitio

- Todo texto nuevo de la interfaz lleva claves en es, en y jp en `js/i18n-<área>.js`. En las páginas con los diez idiomas del juego (Arquitecto y árbol de tecnologías) también lleva los otros siete en `js/ui-texts/<código>.js`, como borrador.
- Los nombres del juego son siempre los oficiales (`js/game-names/`) y nunca se traducen a mano.
- Los artículos de la wiki se escriben primero en español; la versión en inglés y en japonés es una traducción humana.

## 11. Pruebas

- `node --check` en cada JS tocado y después `BLOCK_REMOTE=1 python tests/policies-smoke.py` desde la raíz (navegador con Playwright; incluye las pruebas del extractor y de Testellaris).
- Cada función nueva añade sus comprobaciones en `tests/smoke/<área>.py`.

## 12. StellarisAssets

Es otro repositorio (`C:/Users/ignis/OneDrive/Documentos/StellarisAssets`) con las imágenes del juego. Sigue el mismo ciclo: commit y push allí, y después se regenera `StellarisAssetsFileTree.txt` en este proyecto.
