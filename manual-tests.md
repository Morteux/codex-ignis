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

## Lo comprueba Claude (no lo pruebas tú)

| Fecha | Qué | Resultado |
| --- | --- | --- |
| 2026-12-16 | T5201: 473 preguntas `combat` en el banco 4.6.0, de 20 a 24 por categoría y nivel; banco válido, equilibrado, sin duplicados ni ambigüedades; sus datos comprobados otra vez contra los del extractor (`tests/testellaris/test_q_combat.py`) y el extractor nuevo (`tests/extract/test_combat.py`) | OK |

## Pendiente de entrega

_Vacío._
