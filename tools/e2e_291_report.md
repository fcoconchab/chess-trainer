# Pruebas v2.9.1 (no perder el progreso)

WebKit y Chromium con perfil de iPhone. 81 pruebas · todo OK

| Grupo | Prueba | Estado | Detalle |
|---|---|---|---|
| Guardado · webkit | en uso normal no hay aviso | **OK** |  |
| Guardado · webkit | al fallar una respuesta, el aviso aparece en el ejercicio | **OK** | No se está guardando. Guarda una copia ahora.Guardar copia |
| Guardado · webkit | sigue a la vista en las 7 pantallas | **OK** | [] |
| Guardado · webkit | la copia trae todo, también lo respondido después de la falla | **OK** | {'hoy': 1, 'disco': 0, 'dias': 3, 'l': 1, 'rep': True} |
| Guardado · webkit | cuando vuelve a guardar, el aviso se va y queda en el teléfono | **OK** |  |
| Guardado · webkit | sin errores | **OK** | [] |
| Guardado · webkit | bloqueado desde el inicio: aviso apenas abre | **OK** |  |
| Guardado · webkit | bloqueado desde el inicio: la copia trae tu progreso, no uno vacío | **OK** | [2, 1, True] |
| Guardado · webkit | sin almacenamiento: la app funciona y avisa | **OK** | [] |
| Guardado · webkit | cargar una copia sin poder guardar: manda la copia | **OK** |  |
| Copia · webkit | el día que instalas la versión no molesta | **OK** |  |
| Copia · webkit | si cierras el menú de compartir, no cuenta como copia | **OK** | Todavía no guardas una copia. |
| Copia · webkit | al guardarla, Ajustes dice que fue hoy | **OK** | Última copia: hoy. |
| Copia · webkit | la copia se puede volver a cargar y queda idéntica | **OK** |  |
| Copia · webkit | a los 13 días nada; a los 14 lo recuerda en Hoy | **OK** | (False, True, '14 días sin guardar una copia.Ahora noGuardar copia') |
| Copia · webkit | no interrumpe ejercicios ni otras pantallas | **OK** | (False, False) |
| Copia · webkit | «Ahora no» lo calla otros 14 días | **OK** | (False, True) |
| Copia · webkit | guardar desde el recordatorio lo cierra | **OK** |  |
| Copia · webkit | sin menú de compartir, queda copiada y dice dónde pegarla | **OK** | Copiada. Pégala en Notas. |
| Copia · webkit | si nada funciona, el texto completo queda en pantalla para copiarlo a mano | **OK** |  |
| Copia · webkit | sin errores | **OK** | [] |
| Permanencia · webkit | lo pide al abrir y Ajustes dice que el teléfono lo protege | **OK** | Tu teléfono no lo borra aunque le falte espacio. |
| Permanencia · webkit | lo pide al abrir y Ajustes dice que el teléfono no lo asegura | **OK** | Tu teléfono podría borrarlo si le falta espacio. |
| Permanencia · webkit | un teléfono sin esa función abre igual y no afirma nada | **OK** | [] |
| Partida nueva · webkit | sin tocar nada: se revisa con el motor y deja 3 momentos | **OK** | {'err': '', 'n': 1, 'partida': True, 'momentos': 3, 'normales': 1, 'amenazas': 1, 'texto': False} |
| Partida nueva · webkit | de esa partida salen también una posición tranquila y una con amenaza o calma | **OK** | {'err': '', 'n': 1, 'partida': True, 'momentos': 3, 'normales': 1, 'amenazas': 1, 'texto': False} |
| Partida nueva · webkit | sin tocar nada: queda guardado | **OK** | [] |
| Partida nueva · webkit | Borrar todo deja el progreso en cero | **OK** |  |
| Partida nueva · webkit | Borrar todo: se revisa con el motor y deja 3 momentos | **OK** | {'err': '', 'n': 1, 'partida': True, 'momentos': 3, 'normales': 1, 'amenazas': 1, 'texto': False} |
| Partida nueva · webkit | Borrar todo: también entran sus posiciones tranquilas y amenazas | **OK** | {'err': '', 'n': 1, 'partida': True, 'momentos': 3, 'normales': 1, 'amenazas': 1, 'texto': False} |
| Partida nueva · webkit | Borrar todo: queda guardado | **OK** | [] |
| Partida nueva · webkit | carga una copia de la 2.7 (sin posiciones tranquilas ni amenazas) | **OK** |  |
| Partida nueva · webkit | una copia de la 2.7 (sin posiciones tranquilas ni amenazas): se revisa con el motor y deja 3 momentos | **OK** | {'err': '', 'n': 1, 'partida': True, 'momentos': 3, 'normales': 1, 'amenazas': 1, 'texto': False} |
| Partida nueva · webkit | una copia de la 2.7 (sin posiciones tranquilas ni amenazas): también entran sus posiciones tranquilas y amenazas | **OK** | {'err': '', 'n': 1, 'partida': True, 'momentos': 3, 'normales': 1, 'amenazas': 1, 'texto': False} |
| Partida nueva · webkit | una copia de la 2.7 (sin posiciones tranquilas ni amenazas): queda guardado | **OK** | [] |
| Partida nueva · webkit | carga una copia de la 2.4 (sin nada de lo nuevo) | **OK** |  |
| Partida nueva · webkit | una copia de la 2.4 (sin nada de lo nuevo): se revisa con el motor y deja 3 momentos | **OK** | {'err': '', 'n': 1, 'partida': True, 'momentos': 3, 'normales': 1, 'amenazas': 1, 'texto': False} |
| Partida nueva · webkit | una copia de la 2.4 (sin nada de lo nuevo): también entran sus posiciones tranquilas y amenazas | **OK** | {'err': '', 'n': 1, 'partida': True, 'momentos': 3, 'normales': 1, 'amenazas': 1, 'texto': False} |
| Partida nueva · webkit | una copia de la 2.4 (sin nada de lo nuevo): queda guardado | **OK** | [] |
| Guardado · chromium | en uso normal no hay aviso | **OK** |  |
| Guardado · chromium | al fallar una respuesta, el aviso aparece en el ejercicio | **OK** | No se está guardando. Guarda una copia ahora.Guardar copia |
| Guardado · chromium | sigue a la vista en las 7 pantallas | **OK** | [] |
| Guardado · chromium | la copia trae todo, también lo respondido después de la falla | **OK** | {'hoy': 1, 'disco': 0, 'dias': 3, 'l': 1, 'rep': True} |
| Guardado · chromium | cuando vuelve a guardar, el aviso se va y queda en el teléfono | **OK** |  |
| Guardado · chromium | sin errores | **OK** | [] |
| Guardado · chromium | bloqueado desde el inicio: aviso apenas abre | **OK** |  |
| Guardado · chromium | bloqueado desde el inicio: la copia trae tu progreso, no uno vacío | **OK** | [2, 1, True] |
| Guardado · chromium | sin almacenamiento: la app funciona y avisa | **OK** | [] |
| Guardado · chromium | cargar una copia sin poder guardar: manda la copia | **OK** |  |
| Copia · chromium | el día que instalas la versión no molesta | **OK** |  |
| Copia · chromium | si cierras el menú de compartir, no cuenta como copia | **OK** | Todavía no guardas una copia. |
| Copia · chromium | al guardarla, Ajustes dice que fue hoy | **OK** | Última copia: hoy. |
| Copia · chromium | la copia se puede volver a cargar y queda idéntica | **OK** |  |
| Copia · chromium | a los 13 días nada; a los 14 lo recuerda en Hoy | **OK** | (False, True, '14 días sin guardar una copia.Ahora noGuardar copia') |
| Copia · chromium | no interrumpe ejercicios ni otras pantallas | **OK** | (False, False) |
| Copia · chromium | «Ahora no» lo calla otros 14 días | **OK** | (False, True) |
| Copia · chromium | guardar desde el recordatorio lo cierra | **OK** |  |
| Copia · chromium | sin menú de compartir, queda copiada y dice dónde pegarla | **OK** | Copiada. Pégala en Notas. |
| Copia · chromium | si nada funciona, el texto completo queda en pantalla para copiarlo a mano | **OK** |  |
| Copia · chromium | sin errores | **OK** | [] |
| Permanencia · chromium | lo pide al abrir y Ajustes dice que el teléfono lo protege | **OK** | Tu teléfono no lo borra aunque le falte espacio. |
| Permanencia · chromium | lo pide al abrir y Ajustes dice que el teléfono no lo asegura | **OK** | Tu teléfono podría borrarlo si le falta espacio. |
| Permanencia · chromium | un teléfono sin esa función abre igual y no afirma nada | **OK** | [] |
| Partida nueva · chromium | sin tocar nada: se revisa con el motor y deja 3 momentos | **OK** | {'err': '', 'n': 1, 'partida': True, 'momentos': 3, 'normales': 1, 'amenazas': 1, 'texto': False} |
| Partida nueva · chromium | de esa partida salen también una posición tranquila y una con amenaza o calma | **OK** | {'err': '', 'n': 1, 'partida': True, 'momentos': 3, 'normales': 1, 'amenazas': 1, 'texto': False} |
| Partida nueva · chromium | sin tocar nada: queda guardado | **OK** | [] |
| Partida nueva · chromium | Borrar todo deja el progreso en cero | **OK** |  |
| Partida nueva · chromium | Borrar todo: se revisa con el motor y deja 3 momentos | **OK** | {'err': '', 'n': 1, 'partida': True, 'momentos': 3, 'normales': 1, 'amenazas': 1, 'texto': False} |
| Partida nueva · chromium | Borrar todo: también entran sus posiciones tranquilas y amenazas | **OK** | {'err': '', 'n': 1, 'partida': True, 'momentos': 3, 'normales': 1, 'amenazas': 1, 'texto': False} |
| Partida nueva · chromium | Borrar todo: queda guardado | **OK** | [] |
| Partida nueva · chromium | carga una copia de la 2.7 (sin posiciones tranquilas ni amenazas) | **OK** |  |
| Partida nueva · chromium | una copia de la 2.7 (sin posiciones tranquilas ni amenazas): se revisa con el motor y deja 3 momentos | **OK** | {'err': '', 'n': 1, 'partida': True, 'momentos': 3, 'normales': 1, 'amenazas': 1, 'texto': False} |
| Partida nueva · chromium | una copia de la 2.7 (sin posiciones tranquilas ni amenazas): también entran sus posiciones tranquilas y amenazas | **OK** | {'err': '', 'n': 1, 'partida': True, 'momentos': 3, 'normales': 1, 'amenazas': 1, 'texto': False} |
| Partida nueva · chromium | una copia de la 2.7 (sin posiciones tranquilas ni amenazas): queda guardado | **OK** | [] |
| Partida nueva · chromium | carga una copia de la 2.4 (sin nada de lo nuevo) | **OK** |  |
| Partida nueva · chromium | una copia de la 2.4 (sin nada de lo nuevo): se revisa con el motor y deja 3 momentos | **OK** | {'err': '', 'n': 1, 'partida': True, 'momentos': 3, 'normales': 1, 'amenazas': 1, 'texto': False} |
| Partida nueva · chromium | una copia de la 2.4 (sin nada de lo nuevo): también entran sus posiciones tranquilas y amenazas | **OK** | {'err': '', 'n': 1, 'partida': True, 'momentos': 3, 'normales': 1, 'amenazas': 1, 'texto': False} |
| Partida nueva · chromium | una copia de la 2.4 (sin nada de lo nuevo): queda guardado | **OK** | [] |
| Paso 2.9.0 → actual | Actualizar carga la 2.11.0 con todo el progreso idéntico | **OK** |  |
| Paso 2.9.0 → actual | sin conexión abren todas las pantallas | **OK** | 7 |
| Paso 2.9.0 → actual | sin errores en consola | **OK** | [] |
