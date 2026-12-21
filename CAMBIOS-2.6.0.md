# Cambios 2.6.0 · El castigo se ve en el tablero, Hoy es tu plan, aspecto del Taller

Sale de la auditoría del 21 dic 2026 (propuestas A y C; la B queda para después del 14 ene). Incluye la 2.5.9 (rama 2.Qf3 de la Escandinava).

## Qué ve el usuario

| Dónde | Antes | Ahora |
|---|---|---|
| ¿Es segura?, al responder | Una frase de texto; 39 de 72 posiciones con la misma | Flechas en el tablero (amarilla: tu jugada; roja: quien come o ataca; verde: quien defiende) y un panel como el del Taller: Rival, Por qué, **Señal** en amarillo y La próxima |
| ¿Es segura?, si regala algo | Solo texto | "Ver cómo sigue" juega tu jugada y la del rival en el tablero |
| ¿Es segura?, si es segura | "Segura: nada queda colgado" | Quién la ataca y quién la defiende; si es un cambio, qué vale cada pieza; si destapa un ataque, cuál |
| Radar | Texto | Flechas de atacantes y defensores, y la cuenta de cada pieza |
| Aperturas, al fallar | Texto "Bg4 no es. Bg4? Qxg4..." | Flechas de tu jugada y del castigo, "Ver el castigo" las juega y vuelve; sin el "X no es." repetido |
| Hoy | Sesión que no era la del plan | Primero, la tarjeta del plan de 4 semanas: semana y día, la tarea (días 1-4 ¿Es segura?, 10 posiciones; día 5 Radar), lo que va fuera de la app con casillas que se guardan, y tu acierto y segundos por sesión |
| Aspecto | Gris verdoso | Madera del Taller (nogal, arce, amarillo de señal), títulos en Zilla Slab (incluida en la app, funciona sin conexión), claro y oscuro |

## Cómo se arman los textos

- Salen de la posición (chess.js: quién ataca y quién defiende cada casilla) y de datos ya verificados con motor (`punish` en las 33 posiciones que regalan algo, `att` y `why` en Radar). No se escribió contenido nuevo de ajedrez.
- Sin defensor a la vista en una jugada segura: si tu jugada destapa un ataque contra la dama o el rey, se dice cuál; si no, se dice solo que crea una amenaza mayor, sin inventar el motivo.
- No cambió ningún archivo de `data/`: mismos identificadores y mismo progreso.

## Archivos

- `index.html`: paleta y títulos (CSS), sección "v2.6.0" al final del script (envuelve `finishStep`, `advance`, `lineJudge`, `deckFinish` y `SCREENS.hoy`), fuente Zilla Slab 700 (SIL OFL 1.1) embebida. APP_VERSION 2.6.0.
- `sw.js`: VERSION 2.6.0.
- `tools/e2e_260.py`: 26 pruebas, incluye revisar el panel de las 72 + 152 preguntas y el paso real 2.5.9 → 2.6.0 sin conexión.

## Pruebas

| Suite | Resultado |
|---|---|
| e2e_260 | 26/26 |
| e2e_259 · e2e_258 · e2e_257 · e2e_256 · e2e_255 · e2e_254 | OK (incluye contraste en modo oscuro) |
| datos.py --check · rama_259 --check | OK |
