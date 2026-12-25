# Pruebas de extremo a extremo v2.5.5 (datos fuera de index.html)

Chrome con perfil de iPhone. 14 pruebas · todo OK

| Grupo | Prueba | Estado | Detalle |
|---|---|---|---|
| Coherencia | sw.js y index.html declaran la misma versión | **OK** | ('2.11.0', '2.11.0') |
| Coherencia | index.html ya no trae DATA adentro | **OK** | 448734 bytes |
| Coherencia | índice completo y todos los archivos en formato estándar (indentados) | **OK** | [] |
| Coherencia | ningún archivo de datos va en una sola línea | **OK** | [] |
| Igualdad | Python: data/ rearmado es byte a byte la línea DATA de la 2.5.4 (salvo RADAR, REP, PLAN, PLAN_META, SEGURA, MOTIVOS, CONVERTIR, MATE1, MATE2, DEFEND, CONCEPTOS, cambiadas después, y LATER, ESCANEO, NADA, CASTIGA, REMONTAR, que ya no están) | **OK** | 652943 bytes |
| Igualdad | navegador: loadData() es idéntico a DATA de la 2.5.4 (mismo orden, salvo RADAR, REP, PLAN, PLAN_META, SEGURA, MOTIVOS, CONVERTIR, MATE1, MATE2, DEFEND, CONCEPTOS) | **OK** | {'same': True, 'keys': 19} |
| Igualdad | navegador: DATA ya arrancada la app es idéntico en 2.5.4 y en la actual (salvo RADAR, REP, PLAN, PLAN_META, SEGURA, MOTIVOS, CONVERTIR, MATE1, MATE2, DEFEND, CONCEPTOS) | **OK** | 795547 caracteres |
| Igualdad | sin errores en consola | **OK** | [] |
| Paso 2.5.4 → actual | con la 2.5.4 abierta aparece Hay una versión nueva | **OK** | ('2.5.4', '2.5.4') |
| Paso 2.5.4 → actual | Actualizar carga la 2.11.0 completa, sin aviso y solo con su caché | **OK** | {'v': '2.11.0', 'keys': 19, 'lines': 4, 'on': False, 'caches': ['ajedrez-v2.11.0']} |
| Paso 2.5.4 → actual | la copia guardada tiene index.html y los 23 archivos de datos con ?v=2.11.0 | **OK** | 23 datos |
| Paso 2.5.4 → actual | sin conexión abre igual (index y datos desde la copia guardada) | **OK** | {'v': '2.11.0', 'keys': 19} |
| Paso 2.5.4 → actual | sin errores en consola | **OK** | [] |
| Falla de datos | si falta un archivo: mensaje claro y Reintentar (no pantalla en blanco) | **OK** | No pude cargar los datos de la appRevisa la conexión y vuelve a abrir. (radar.json: 404)Reintentar |
