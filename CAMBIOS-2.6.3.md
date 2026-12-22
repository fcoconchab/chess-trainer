# Cambios 2.6.3 · Nada se sale por el lado y el título se lee

Reporte de Francisco (21 dic 2026, capturas de Táctica en iPhone).

| Problema | Causa | Arreglo |
|---|---|---|
| Táctica se movía hacia el lado | La fila de botones de temas no bajaba de línea y medía 527 px | Una sola lista: cada tema es una fila que abre su mazo. No se muestran temas vacíos |
| Ajustes se salía 2 a 4 px | El interruptor se encogía dentro de su fila | Ancho fijo |
| Título borroso arriba | iOS 26 difumina el borde de arriba de las apps instaladas que dibujan bajo la hora | Barra de estado normal y encabezado fijo y opaco |

- ¿Es segura? pasa a ser lo primero en Táctica: es lo que pide el plan.
- Las descripciones ya no se cortan con puntos suspensivos.
- El alto solo se corrige si la app todavía dibuja bajo la hora.
- `tools/e2e_263.py` revisa 44 pantallas en 375, 396 y 430 px en cada versión.

El título borroso no se puede probar fuera de un iPhone real. No borrar el ícono para probarlo: ahí se guarda el progreso.
Sin cambios en data/ ni en el progreso.
