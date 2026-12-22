# Cambios 2.6.4 · Pantallas ordenadas

Pedido de Francisco (21 dic 2026): que se vea impecable en el iPhone y que todo se entienda en 3 segundos.

| Pantalla | Antes | Ahora |
|---|---|---|
| Hoy | 9 tarjetas, 2,2 pantallas, dos botones de empezar | El plan, tu partida y tu avance en una pantalla. Un solo botón principal |
| Hoy, consejo | "Juega rápido" (contradecía el plan) | "¿Qué dejo sin defensa? ¿Qué jaque tiene él?" |
| Aperturas | 3,6 pantallas, "92 jugadas vencidas" primero | Londres, Escandinava y Eslava con su tablero. Repaso de 8 jugadas. Lo demás, plegado |
| Ficha de apertura | 5,4 pantallas | 1,2: láminas, Practicar, y el mapa y las variantes plegados |
| Táctica | 13 mazos en fila | Lo del plan arriba; el resto en tres grupos |
| Finales | Descripciones cortadas con puntos suspensivos | Tres finales y dos secciones plegadas |
| Mis partidas vacía | Una frase | Tres pasos para pegar la partida y el botón |
| Errores vacía | Una frase | Tu Taller y cómo agregar. Con errores guardados: cada uno con su tablero, en tandas de 6 |
| Resultado de un mazo | Texto | Lo que fallaste, en el tablero con flechas |
| Final de una variante | Los botones al fondo, 2,8 pantallas | Botones y lo que fallaste primero |
| Ajustes | Todo junto, con el botón rojo de borrar a la vista | Cuentas, sonido y copia; lo técnico y Borrar en Avanzado |

- Palabras: fuera árbol, caja, rama, vencidas, núcleo, transpone, falsos positivos. Las opciones dicen "Peón a d4" con la notación al lado.
- La franja amarilla "Señal" ya no se corta por la mitad. Casillas con el estilo de la app. Los campos de texto no hacen zoom en el iPhone.
- La sesión mezclada (Radar, Contar, etc.) está en Táctica.
- Por dentro: las pantallas se dibujan una sola vez (antes había hasta 6 capas por pantalla).

Sin cambios en data/, mazos, aperturas ni progreso. `tools/e2e_264.py` revisa 17 pantallas en 3 tamaños, claro y oscuro, y el paso real desde la 2.6.3.
