# Cambios 2.10.0 · Hoy con una sola tarea, y lo fallado vuelve

Fase 3 de la auditoría del 24 de diciembre (C1, C4, N7, N10 y N11). No agrega mazos, aperturas ni ejercicios nuevos.

## Qué cambia
- **Hoy pide una sola cosa.** Un botón, "Empezar": unas 5 posiciones de tus partidas, unos 8 minutos. Entran lo que fallaste otro día, los errores de tu partida nueva (si llegó una), una tranquila para que no sepas si hay trampa, una de Dos preguntas y lo que toca repasar. ¿Es segura? queda en Táctica.
- **Si cierras la app a la mitad, sigue donde quedaste** ("Te quedan 2 de 5").
- **Al terminar, a jugar.** El resultado, "Ahora juega una partida 15+10" con el botón a Chess.com y la pregunta de tu foco. Nada más. Si hoy llevas dos derrotas seguidas, te dice que descanses.
- **Cuando vuelves de jugar**, la app busca la partida sola. Queda para la tarea de mañana; si quieres, la ves en el momento.
- **Lo que fallas se repite al final de la misma ronda**, sin nota. En todos los mazos.
- **Y vuelve al día siguiente.** En la tarea y en los mazos, lo que fallaste otro día sale antes que lo nuevo.
- **Dos aciertos en días distintos resuelven una posición** (antes tres). El primero la aleja 3 días. Las que ya tenían dos quedan resueltas. Partidas dice cuántas has visto: "3 de 45 vistas".
- **El plan avanza por días hechos:** "Plan: día 1 de 20". Antes avanzaba solo con el calendario.
- **La racha cuenta solo la tarea del día.** Parte de cero: practicar aperturas ya no la suma.
- **Aperturas** quedan como enlace chico en Hoy: 8 jugadas como máximo, 2 días por semana. La pestaña no cambia.
- **Sin porcentajes engañosos.** Con menos de 10 respuestas dice "1 de 72" en vez de "100 %". En Aperturas, cuántas variantes llevas: "2 de 18 variantes".

## En el código
- Primero, sin cambiar nada a la vista: una sola versión de Hoy, del cierre de mazos, de Partidas, de una partida, de Cómo vas, del repaso y de la revisión (había de 2 a 4 capas de cada una). Se borró lo que nadie usaba: `gameStats`, `metricsPanel`, `lessonsWeekHtml`, `seguraItem`, `teachButton`, `teachReplay`, `uid`, `speedEs`, `PLAN_PHASES`, `STAGE_NAMES` y la revisión vieja (`SCREENS.revisar`). Se comparó antes y después en 74 estados y 1.349 pantallas y botones: idénticos.
- Bloque "Una sola tarea al día": `tarea()`, `tareaIds()`, `startTarea()`, `cierraTarea()`, `tareaHtml()`, `jugarHtml()`, `apLinkHtml()`. La lista del día vive en `S.plan4.days[hoy].t` y se borra al cerrar. `S.plan4.hist` guarda cada tarea con `k: "mias"`.
- `fallada(id)`: el último resultado fue un error y fue antes de hoy. La usan `selectItems`, `pickDue`, `momentSet`, `startDos` y `tareaIds`.
- `run.fall`, `run.rep`, `run.n0`: la repetición al final de la ronda. No toca notas, aciertos ni fechas.
- `statOf()` y `seenTxt()`: porcentajes solo desde 10 respuestas.

## Verificación
- `tools/e2e_2100.py` en WebKit y Chromium. Incluye una simulación de 400 rondas en 10 mazos y otra de 120 días de tareas con partidas nuevas: el 100 % de lo fallado aparece al día siguiente (antes, entre 33 % y 46 % no volvía).
- Con el progreso real: un solo botón, 39 palabras (antes 97), y cinco días de tareas seguidos en los dos navegadores.
- Pruebas anteriores que hubo que actualizar porque miraban lo que se quitó o cambió de Hoy y del repaso: 260, 261, 264, 270, 271, 272 y 280.
