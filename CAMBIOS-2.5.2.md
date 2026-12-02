# Cambios 2.5.2 · Plan de juego: qué hacer cuando termina la apertura

La app enseñaba el Sistema Londres y la Eslava jugada por jugada hasta el enroque y ahí se acababa, con una línea de texto ("Plan: caballo a e5..."). La 2.5.2 entrena ese paso: un mazo nuevo, **Plan de juego**, con un plan por apertura, contado como historia y practicado en cuatro fases. Cada jugada que la app pide está comprobada con Stockfish 19 a profundidad 22 (`tools/verify_252.py`, informe en `tools/verify_252_report.md`: 21 ítems, 54 comprobaciones, todo OK).

## 1. Los dos planes

### Sistema Londres · "El ataque Ne5" (15 posiciones)
- **Historia** (`pl_l_hist`): la casilla e5 como puesto de vigilancia → `Ne5` → `...Nxe5 dxe5` echa al caballo de f6 → `...Nd7` → ¿qué casilla quedó débil? (h7) → `Qh5` amenaza `Qxh7#`.
- **¿Es el momento?**: `...Qe7` y `...Re8` preparan `...e5` → `Ne5` de inmediato (mejor del motor; `O-O` cede 0,4-0,6). `...Qc7` → **no** saltes: tres atacantes contra dos defensores, `...Nxe5 dxe5 Bxe5` gana un peón (−1,7).
- **Castiga sus errores**: tenedor del peón `dxe5` contra `Bd6` + `Nf6` (dos posiciones, +6); `...Nd7??` que tapa a su dama (`Nxc6` o `Bxh7+`); tras `Qh5`: `...Re8??` (`Qxh7+ Kf8 Qh8#`), `...Bb7??` (`Qxh7#`), `...Nf6??` (`exf6`) y `...h6` (`Bxh6!`, marcado como difícil).
- **Ejecuta**: `Qh5` contra h7; `f4` cuando su dama se suma contra e5 (`O-O` pierde un peón); `...c4` contra `Bd3` → `Bc2`; `...cxd4` → `exd4`.

### Eslava · "Muralla y rupturas" (6 posiciones)
- **Historia** (`pl_e_hist`): final de `esl_nc3`, el blanco rompe con `e4` → `...dxe4` → `...c5` (o `...e5`).
- **¿Es el momento?**: `...e5` prematuro pierde un peón (−2,5): mejora piezas (`...Rfe8`, `...h6`). Con alfiles enfrentados en d6/g3, `...Qb6??` deja el `Bd6` sin defensa (−7): primero `...Bxg3`.
- **Su caballo en e5**: con su `Bg3` defendiendo e5, `...Nxe5??` cae en el tenedor (−5,5) → `...Bxe5`. Sin su alfil oscuro, `...Nxe5` gana un peón (+2,1).
- **Ejecuta**: Eslava abierta con `Qe2` → `...Ne4` o `...Bg6` frenan e4.

## 2. Formato y pantallas
- **Paso nuevo `show`**: historia con flechas de colores (verde: tu plan, rojo: el rival, amarillo: la idea), jugadas animadas, botones Seguir y Atrás.
- **Respuesta del rival entre preguntas** (`opp`): tras acertar, el rival juega (animado) y sigue la siguiente pregunta.
- **Alternativas y errores con explicación** (`alts`, `wrongs`): una jugada buena que no es la del plan no cuenta como error; un error típico recibe su explicación propia.
- **Flechas y marcas al responder** (`arrows`, `marks`): la cuenta de e5, el tenedor, la diagonal a h7.
- **Pantalla del plan**: diagrama, idea en simple y a nivel profesional, reglas "si pasa esto, haz esto", las 4 fases con su porcentaje de acierto y una ronda mixta de 6.
- **Entradas**: Aperturas ("Después de la apertura"), ficha del Londres y de la Eslava, final de cada rama, y una tarjeta en Hoy hasta que veas las dos historias.
- **Sesión diaria**: después de ver la historia de un plan, entran 2 posiciones por día de ese plan (el de menor acierto), tras el repaso de aperturas.
- `Board.arrows(lista)` dibuja varias flechas; `Board.arrow` sigue igual.

## 3. Verificación
- `python tools/verify_252.py` (prof. 22). Criterios: jugada pedida ≤ 0,30 de la mejor (o mate, o ganadora ≥ +3 cuando la mejor también lo es); alternativa ≤ 0,30 (o ≤ 0,50 si gana por +1,5 o más); error marcado ≥ 0,40 peor; jugada desaconsejada en preguntas Sí/No pierde ≥ 1,00.
- Caché de evaluaciones en `tools/verify_252_cache.json` (ignorado por git).
- Probado en Chromium (390×844, claro y oscuro): los 21 ítems de principio a fin, Atrás en la historia, alternativas, errores, salida al plan, final de rama, sesión y versión.

## 4. Sin migración
Los ítems nuevos usan ids propios (`pl_*`) en `S.items`. No cambia la estructura del estado. `APP_VERSION` 2.5.2 y caché del service worker `ajedrez-v2.5.2`.
