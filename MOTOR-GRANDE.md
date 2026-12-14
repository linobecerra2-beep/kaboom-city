# Motor del mapa grande (Parque La Federación, 1640 × 951 m)

Meta: la ciudad real entera, "optimizada al máximo" para teléfono. Hoy el mundo es 576 × 576 vóxeles (288 m).
Mapa real: ~3280 × 1902 vóxeles. Guardarlo todo como hoy ocuparía cientos de MB: solo se guarda lo que cambió.

## Fases
1. [x] Número de trozo sin límite de 32 por lado (`ckId`, `cX`, `cZ`, `cY`; 7 bits x, 6 bits z, 3 bits y → hasta 2 × 1 km).
2. [x] Superficie (3 capas: tierra, base, acabado) calculada al momento (`gTop`, `gSub`, `strat` hasta `L0`, `PGC`).
   Un trozo de suelo solo ocupa memoria si algo lo cambia.
3. [x] Mallas solo cerca del jugador (radio según calidad) y se liberan al alejarse; ciudad lejana en cajas simples
   (una malla por zona con la huella y altura de cada edificio).
   Hecho con `lodSet/lodUpdate` (radio `LDR` 150 m, +0,6 por metro de vuelo, máx. 300), `COLIN` (columnas con malla),
   `WASM` (trozos que tenían malla, para volver a armarlos), cajas `lodM` (una por edificio de `BLD`, se recalcula su
   altura si se rompió: `BLDD`), suelo lejano `gfM` (textura 1 px/m). Prueba: `sc_lod.js`, `sc_lod2.js`; `KB.setLDR(m)` fija el radio.
4. [x] Edificios por plano: cada edificio guardado como datos (huella, pisos, estilo, semilla) y armado en vóxeles al
   acercarse; si nadie lo tocó, al alejarse se suelta y se vuelve a armar igual (misma semilla).
5. [x] Columnas por zonas en vez de arreglos del mundo entero (`bldCol`, `rub`, `rubB`, `SO1`, `SO2`, `AX_*`).
6. [ ] Ciudad real: calles de `mapa/osm.json` pintadas en `gTop`, edificios de `mapa/edificios_ms.json` (alturas
   estimadas por tamaño), parque, caño, UNELLEZ. Árboles, carros, gente y postes por zonas cercanas.
7. [ ] Medir en teléfono simulado (`THR=4`, `fps.py`) y ajustar radios.

## Rendimiento (14/12, teléfono simulado THR=4, `fps.py sc_fpsW`)
- Nuclear 24→33 FPS y tras nuclear 42→58: la tierra que vaporiza la nuclear se borra directo (3 % por la ruta completa
  para que siga saliendo escombro). `sc_nukefps.js` mide solo la nuclear.
- Radio de detalle 100 m no mejora (se pierde rearmando): se queda en 150 m.
- Silueta de ciudad fuera del mapa (120–750 m del borde), 1 llamada, sin luz ni niebla, tono de bruma.
- Pendiente sin preguntar a Lino no se toca: menos escombros en la nuclear cambia el look.

## Mapa real (14/12, sin publicar): abrir con `?mapa=real` (la ciudad vieja sigue siendo la de siempre)
- Mundo 3296 × 1920 vóxeles (1648 × 960 m). Datos: `mapa/ciudad.json` (se baja al abrir; publicar también ese archivo).
- Suelo `GTOP` (1 material por columna) pintado desde calles, aceras, áreas, caños; raya amarilla en avenidas.
- 1460 edificios como plano (`RB`/`RBI`): `stamp(id)` los arma al acercarse (semilla fija), `colFree` suelta los trozos
  que nadie tocó (`EDIT` por trozo). Pisos según área (1–3). Memoria de trozos: 5–11 MB caminando.
- Memoria por columna: escombros (`rub`), agua (`FH`) en mapas pequeños; ondas del subsuelo por zona (`soTile`).
- Teléfono simulado: calle 92 FPS, nuclear 36. Pruebas: `MAPA=1` en shot.py/fps.py/perfil.py, escenario `sc_real.js`.
- Falta: gente y tráfico por las calles reales, tuberías, postes, agua de verdad en caño y laguna, puertas e interiores,
  techos de edificios girados, quitar el menú "catedral" viejo, alturas reales.
