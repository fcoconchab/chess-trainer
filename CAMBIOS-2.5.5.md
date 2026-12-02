# Cambios 2.5.5 · Datos fuera de index.html (E5)

Sin cambios de contenido ni de comportamiento de los ejercicios: la app usa exactamente los mismos datos que la 2.5.4. Lo que cambia es dónde viven, para que cada PR de contenido se pueda revisar desde el celular.

## 1. Dónde quedaron los datos

- `index.html` pasa de 1,0 MB a 350 KB. `DATA` vive en `data/`, en 32 archivos JSON indentados (2 espacios, nunca en una sola línea):
  - `data/indice.json`: orden de las 19 claves de `DATA` y qué archivo tiene cada una.
  - `data/repertorio/`: `londres`, `eslava`, `escandinava`, `otras_b` (una apertura por archivo).
  - `data/mas-adelante/`: las 10 aperturas para más adelante.
  - `data/<módulo>.json`: `radar`, `contar`, `motivos`, `mate1`, `mate2`, `defend`, `themes`, `conceptos`, `segura`, `escaneo`, `nada`, `castiga`, `remontar`, `convertir`, `kpk_start`, `plan`, `plan_meta`.
- Un cambio de contenido se verá en el PR como las líneas que cambian en el archivo de esa apertura o módulo.
- Para editar datos con scripts: `tools/datos.py` (`load_data` y `write_data` mantienen el formato). `python tools/datos.py --check` revisa el índice y el formato. Los verificadores (`verify_250` a `verify_254`) ya leen `data/` y siguen leyendo el formato viejo.

## 2. Cómo carga la app

- `index.html` pide `data/indice.json?v=2.5.5` y los archivos con el mismo `?v=`, arma `DATA` en el orden del índice y recién ahí arranca la app (su script queda como texto hasta ese momento, así no cambia nada de su código).
- Si falta un archivo o no hay conexión en la primera visita: aparece "No pude cargar los datos de la app" con Reintentar, nunca una pantalla en blanco.
- Ya no abre con doble clic desde el disco (`file://`): se usa desde GitHub Pages o con un servidor local (como en las pruebas).

## 3. Service worker

- Cada versión se guarda completa al instalarse: `index.html`, los 32 archivos de datos con `?v=versión`, el manifiesto y los íconos. La app se sirve siempre desde esa copia, así `index.html` y datos nunca se mezclan entre versiones. Si la instalación no termina, sigue la versión anterior entera.
- Cambio respecto de la 2.5.4: ya no se reescribe `index.html` suelto en segundo plano. La versión nueva entra completa cuando cambia `sw.js` y ahí aparece "Hay una versión nueva".
- Convención: `VERSION` en `sw.js` igual a `APP_VERSION` en `index.html` (el caché se llama `ajedrez-v` + versión). `tools/e2e_255.py` lo revisa.

## 4. Verificación

- Igualdad exacta con la 2.5.4: `DATA` rearmado desde `data/` es, byte a byte, la línea `DATA` de la 2.5.4 (652.943 bytes). En el navegador, `loadData()` y `DATA` con la app ya arrancada son idénticos (`JSON.stringify`, mismo orden de claves) a los de la 2.5.4.
- `python tools/verify_254.py` (Stockfish 17.1, prof. 22): todo OK, mismo informe que en la 2.5.4.
- `python tools/e2e_254.py`: 58 de 58 OK sobre la 2.5.5, incluido el paso real 2.5.3 → 2.5.5.
- `python tools/e2e_255.py`: 14 de 14 OK. Paso real 2.5.4 → 2.5.5 con el aviso "Hay una versión nueva"; Actualizar carga la 2.5.5 completa con un solo caché; abre sin conexión; falla de datos con mensaje claro; versión y formato coherentes.

## 5. Efecto en tu progreso

- Sin migración: el progreso guardado en el teléfono no cambia.
- `APP_VERSION` 2.5.5 y caché del service worker `ajedrez-v2.5.5`.
