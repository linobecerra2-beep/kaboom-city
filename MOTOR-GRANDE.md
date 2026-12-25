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

## Rendimiento máximo (14/12, sin publicar)
- El freno en teléfono es el costo por objeto de three.js. Dibujos por cuadro 167 → 72:
  zonas juntas (`grMerge/grSplit/grStep`, 2×2 columnas que llevan 2 s sin cambios = 1 malla; se separan al cambiar;
  las mallas de los trozos se guardan para que separar no dé tirón), vehículos y arma en mano unidos (`bake`), nubes instanciadas.
- Teléfono simulado (THR=4): vieja calle ~65→85, tras explosión ~65→75, nuclear ~25→30; real calle 92→130, nuclear 36→70.
- `sc_calls.js` cuenta dibujos y prueba que una zona se separa y se vuelve a juntar.

## Ciudad real completa (14/12, sin publicar)
- Solo mapa real (`?mapa=vieja` abre la vieja). Suelo `LOTE` (asfalto) en todo; verde solo en parques/grama/canchas grandes.
- Parque La Federación al 70 %, Jardín Botánico solo x<150 m; lo liberado (`FREE`) se llena con terrenos y edificios nuevos.
- Pisos reales de OSM (`l` en ciudad.json); Los Marqueses = 2 torres de 12 pisos; ~7 % de edificios medianos con 5–9 pisos.
- Minimapa (`mmBuild/mmDraw`): gira con la mirada, nombres de calles, calle actual; al tocarlo, ciudad completa.
- Postes con cables y farola (calles) y farolas dobles (avenidas, `lampM`); rejas en ventanas de planta baja de casas.
- Día/noche (`dayNight`, 10+10 min, sol a saltos de 5°): ventanas encendidas (trozos y cajas lejanas), charcos de luz, estrellas, faros.
- Armas: Mazo, M4, Escopeta, C4, Lanzacohetes, Nuclear, Láser.
- Autos manejables (`AUTOP`, `updCar`): Tacoma blindada, Yaris, Arauca turbo. Choques, abolladuras (`dent`), humo/fuego, explotan y reaparecen.
- Tráfico (`traffic`, red `RGN/RGE`): 14 autos por carril derecho; frenan y dan la vuelta ante huecos/escombros; física al ser golpeados.
- Gente (56) alrededor del jugador, en aceras; se recicla al alejarse.
- Teléfono simulado: calle ~110 FPS, explosión ~75, nuclear sobre edificios ~30. Prueba larga `sc_estab.js` sin errores.

## Arreglos y cielo/agua (14/12, sin publicar)
- Edificios que caían de un tiro: al soltarse y rearmarse (`stamp`), `g0` (base) se sumaba otra vez → `checkB` creía
  que la base había perdido la mitad y tumbaba todo. Ahora `stamp` pone `g0=0`. Edificios anchos: columnas de concreto
  cada 7 m (sin ellas las losas a >12 m de una pared caían al primer daño). Pruebas `sc_m4.js`, `sc_grande.js`.
- "Teletransporte" hacia arriba: si algo quedaba dentro del jugador subía 0,5 m por cuadro sin tope. Ahora `unbury`:
  sube hasta 1 m o se corre a un lado hasta 1,3 m; si está enterrado abre su hueco. Prueba `sc_tp.js`.
- Cielo: resplandor de atardecer/amanecer hacia el sol (`gK`,`gC`,`gD`), sol rojizo, nubes altas con textura de ruido
  (`SKYN`, 2 lecturas) teñidas, 40 s de crepúsculo (`DSK`). Todo en el mismo dibujo del cielo.
- Agua real: caños, laguna y piscinas (`WDP` hondura por columna, `WKD` tipo; `strat` hunde el suelo), superficie en
  `WLV`=GH-0,3 con 2 mallas (`waterReal`, refleja el cielo y brilla con el sol), `waterAt` la reconoce (nado). `sc_nado.js`.
- FPS (THR=4) igual al original dentro del ruido.

## Calles y redoma (14/12, sin publicar)
- Objetos de calle en `poles` por tipo `k` (0 poste, 1 farola, 2 semáforo, 3 banco, 4 papelera) con malla propia
  (`PKM`) y cuenta propia (antes poste y farola dibujaban todas las instancias vacías).
- Semáforos (`streetFurniture`): nodos de OSM (`semaforos` en ciudad.json, agregado por `hacer_ciudad.py`) + cruces de
  avenida con avenida o con calle "Avenida ...". Hoy salen 8 en 3 cruces. Luces `semL` cambian de fase (`updSem`).
- Bancos y papeleras en los caminos de los parques (106 + 35).
- Redoma de Punto Fresco (`REDO`), según fotos (IAM Venezuela 2017, Google Maps 2026): isla con grama y brocal
  amarillo, fuente redonda turquesa, columna blanca lisa con disco y Zamora a caballo encabritado (`zamora`), 6 farolas.
  La huella de la escultura vieja (demolida en 2014) ya no se arma como edificio (`RDI`).
- Entrada UNELLEZ (`unellezGate`, foto Wikimedia 2008): pórtico de 3 pilares de ladrillo con techo de tejas sobre la
  vía de servicio que sale al norte de la redoma, y valla blanca con el nombre. Las letras rojas "UNELLEZ VPDS" están
  dentro del campus (sitio exacto desconocido): no puestas.
- `propV`: objeto de vóxeles que solo marca sus columnas; `nl` = sin caja lejana. Prueba `sc_redoma.js` (VISTA en PRE).
- Dibujos por cuadro 65 → 71.

## Revisión de fallos y rendimiento (14/12, sin publicar)
- M4 contra edificio grande: cada tiro hacía `checkB` completo (~180 000 vóxeles) → teléfono simulado 44 ms/cuadro
  (picos 136). Ahora revisión local (`quickOK`/`reach`): los vecinos de lo quitado buscan el suelo (máx. 2500 pasos,
  mismas reglas que checkB); si alguno no llega, o la base perdió demasiado (`gl`), o hubo >48 bajas (`rmF`), se hace
  la completa. Resultado 11 ms/cuadro. `sc_prof.js` (perfil.py) y `sc_cae.js` (corte de piso y base caen; 1 vóxel no).
- Cortes parciales (bala o láser a medio cortar) ya no piden revisión del edificio. `checkB` reutiliza su arreglo (`SPB`).
- `stamp` cuenta la base al final (antes, si un trozo no se soltó, `put` no la contaba y el edificio no caía entero).
- Semáforos, bancos, papeleras y letrero no se dibujan si no hay ninguno a <200 m (`cullFurn`): 71 → 67 dibujos.

## Interiores y tierra suelta (14/12, sin publicar)
- `stamp` arma por dentro: puerta de 2 casillas hacia la acera (sin pared ni reja, dintel WDD), escalera en zigzag
  (franja 8×4, carril A sube a +x en pisos pares y B a −x en impares; el hueco de losa empieza 1 casilla antes para
  no chocar la cabeza), tabiques `PART` cada 8 m con puerta de 1 m, piso de cerámica (oficina con alfombra si ≥4 pisos),
  muebles en 4 puntos por cuarto y piso (cama, sofá, mesa, estante, mata, cocina, alfombra; escritorios en oficinas).
  Pruebas: `sc_int.js` (entra por la puerta), `sc_int3.js` (sube 2 pisos), `sc_int4.js` (capturas).
  Edificios con ~40 % más vóxeles (memoria 190→228 MB); FPS igual dentro del ruido.
- Tierra sin base: `removeVoxel` anota tierra quitada en `GQ`; `groundCheck` (4 por cuadro) busca apoyo desde cada
  vecino (`gFloat`: roca madre, trozo sin cargar, zona ya apoyada o >12 000 pasos = apoyada). Si queda suelta, cae como
  bloque (`FBLK`, `updFall`, máx. 6 a la vez) con polvo, golpe y sacudida. `sc_tierra.js`: cuadro 8×8×6 cae 5 bloques.

## Vegetación y suelo (14/12, sin publicar)
- Árboles nuevos (`mergeT`, atributo `tk`: 0 corteza, 1 tronco de palma, 2 copa, 3 fronda, 4 pasto; `treeShader`):
  palma con tronco curvo anillado, 14 frondas arqueadas con hojuelas en V (las de abajo secas) y cocos; mango con
  tronco, 3 ramas y 9 copas abolladas con color por vértice (más oscuras abajo). Frondas y pasto con `treeMatD`
  (doble cara; la cara de atrás usa la luz de delante, si no salía negra).
- LOD y recorte (`treeLOD`): solo si la cámara se mueve o gira; fuera de vista se saltan; <75 m completos
  (`palmM`/`mangoM`), 75–650 m simples (`palmL`/`mangoL`), más lejos no se dibujan. Cada árbol guarda `t.m`/`t.c`.
- Pasto en relieve (`grassUpd`): hasta 2400 matas sobre vóxeles de pasto a <26 m, se rehace al avanzar 3 m o al
  romper el suelo (`GRS.dirty`). OJO: un InstancedMesh que comparte material con otros con instanceColor también
  necesita instanceColor (si no, three r128 se cae).
- Suelo (rama kk 6 del shader): manchas verde/seco, terrones de tierra, piedritas y relieve que sigue al sol;
  asfalto con grietas. Escenario `sc_veg.js` (capturas), `sc_arbol.js` (árbol destruido sale de la lista).
- Se mantiene three.js r128: el cambio de motor obligaría a rehacer todo y no mejora el aspecto en teléfono.

## Gráficos Ultra y armas realistas (14/12, sin publicar)
- Calidad nueva "Ultra" (QUAL=2, por defecto; se guarda en `kbQ`; menú Baja/Media/Alta/Ultra). En Ultra:
  `chunkMatU` (MeshStandard con la misma pintura de `chunkMatL`) → luz por píxel, relieve con normales movidas por
  ruido (fuerte en tierra, piedra y escombros; se apaga a >55 m), rugosidad por material (vidrio pulido, zinc algo
  metálico); sombras 4096 cada cuadro; resolución hasta 3× la pantalla. Costo en PC con THR=4: calle 95→60 FPS.
- Armas (`VM`): piezas extruidas con bisel (`prof`, `rbox`), torneadas (`lathF`), cilindros, riel con dientes;
  materiales MeshStandard (`VMT`) con reflejos de `ENV` (panorama pintado → PMREM `fromEquirectangular`; con
  `fromScene` al iniciar salían NEGRAS) y texturas de código (`TX`: rayones, punteado, vetas, ranuras, etiqueta C4,
  pantalla). Nunca poner `customProgramCacheKey` igual a todos (comparten programa y salen negras). Se dibujan delante
  comprimiendo la profundidad en el vértice. Arma más cerca de la cámara: vm en (.19,-.2,-.3), giro .04.
  Captura de todas: `scratchpad/capall.py` + `escenarios/sc_arma.js`.

## Texturas reales, techos y bruma (14/12, sin publicar)
- `tex/albedo.jpg` y `tex/normal.jpg` (Poly Haven CC0, ver `tex/LEEME.md`): 9 capas de 512 px → `DataTexture2DArray`
  (`TEXL`, solo WebGL2). En Ultra el shader elige capa por material (kk) y proyecta según la cara; el color de la foto
  multiplica el del juego (se conservan los colores) y el relieve reemplaza al ruido. Tras subirlas se suelta la copia
  en memoria (`onUpdate`). Al publicar hay que subir la carpeta `tex/`. `copia_prueba.sh` ya la copia.
- Techos planos: concreto gris, manto rojizo o aluminio (`roofPick`); pretil del color de la pared; tanques negros,
  condensadores y caseta de escalera (BLD.y1 = techo + 7 para que caigan con el edificio). Aires de ventana (`ACU`)
  sueltos por fuera: caen solos si se rompe la pared. Moldura blanca arriba en edificios de 2+ pisos.
- Ultra: bruma desde 45 m teñida por el sol; polvo de derrumbe hasta 130 nubes que suben y duran 9–16 s;
  la resolución automática solo baja si va a <30 FPS.
- Armas: `bakeVM` junta las piezas por material y solo el arma en uso queda en la escena.
- FPS (THR=4, esta PC): Alta 80 en la calle (publicada 87), Ultra 49. Escenarios: `sc_aereo.js`, `sc_frente.js`,
  `sc_split.js`, `sc_calls.js`, `sc_fpsU.js` (Ultra).
- iPhone a 60 FPS: es el límite de Safari (WebKit), no del juego.

## Tránsito aéreo, gente más lista y choques (14/12, sin publicar)
- Escombros: piezas quietas revisan apoyo real (`debSup`: vóxel debajo u otra pieza quieta), si no, vuelven a caer;
  al borrarse un montón viejo se revisan todas. Forma de piedra irregular (`debG`), no caja.
- `carHit`: el jugador a pie y la gente chocan con carros y vehículos vacíos (cajas giradas `VBOX`); el techo sirve de
  piso; si un carro te cae encima puedes salir.
- Tránsito aéreo (`AIRS`, 5 cupos: avión de pasajeros, 2 avionetas, 2 helicópteros; vuelven cada 15–50 s).
  Vuelan por encima del edificio más alto (`airH`). Se dañan con balas/láser (`airRay`), cohetes con espoleta de
  proximidad (`airNear` en `updProj`), explosiones (`airBlast`) y nuclear. Muerte: `airKill` → caída física
  (avión: sustentación que se apaga + alabeo creciente = espiral; helicóptero: sin rotor de cola gira y cae) →
  `airCrash` con explosión (el grande: cadena de 4). En el agua se hunde. El helicóptero rodea las explosiones
  y a quien le dispara. Sonido de motor del más cercano (`airSnd`).
- Gente (92): destino propio (`npcGoal`), rodea obstáculos probando ángulos (`npcFree`), no se lanza a huecos ni al
  agua (huyendo sí), espera en la acera antes de cruzar (`npcClear`), esquiva al vehículo que viene, sube las manos
  solo si le apuntas, mira/graba explosiones lejanas (`npcLook`, estado 4).
- Carros (24): paran en rojo en las 8 esquinas con semáforo (`semFor`); tocan corneta si los trancas.
- Escenarios: `sc_flota*.js`, `sc_camina*.js`, `sc_carcol.js`, `sc_air*.js`, `sc_gente*.js`.

## Mapa grande, rascacielos y modelos nuevos (14/12, sin publicar)
- Mapa 2640 × 1584 m: se sumó Alto Barinas Sur (Av. Raúl Blonval López, Táchira, Luzern, Constancia, La Fe) al suroeste.
  Calles de OpenStreetMap (`mapa/osm2.json`); edificios de Overture Maps (`mapa/edificios_ov.json`, sobre todo Google Open
  Buildings: Microsoft no tiene casas en esa zona). `hacer_ciudad.py` arma `ciudad.json` (5640 huellas, 612 calles).
  El origen se movió ~992 m al oeste: pruebas con coordenadas fijas del mapa viejo usan `sc_fpsW2.js` (suma 992).
- Motor: número de trozo = columna (cx + cz·NCX, 14 bits) | cy (3 bits) → el índice del vóxel usa 32 bits y puede ser
  negativo; leerlo siempre con `>>>` y `&`. `NCX·NCZ` debe ser ≤ 16384. Arreglado `subClear` (usaba la clave vieja).
- Rascacielos: 9–11 torres de 14–28 pisos junto a la Av. 23 de Enero (`REAL_TW`), muro cortina de vidrio, interiores solo
  en los 2 primeros pisos; caja lejana color vidrio.
- Carros: 4 modelos por perfil (sedán, hatchback, SUV, pickup) con material de pintura con reflejos (`carMatI`, atributos
  `pk`, `rm`); versión simple a más de 45 m (`CARML`); solo se dibujan los cercanos y a la vista (`carDraw`). Los autos
  manejables usan la misma carrocería (`vehMesh`); tanque, excavadora nuevos; helicóptero y avión = modelos del tránsito aéreo.
- Gente: proporciones de adulto, dos colores por parte (`ic2`: piel, pelo, zapatos), `npcMat`.
- Rendimiento: cajas lejanas empacadas a < 1 km (`lodPack`), postes/farolas solo < 340 m (`propLOD`), escombros de 12
  triángulos, nuclear revisa objetos cada 3 cuadros, minimapa dibuja solo su pedazo, tráfico nace en calles cercanas (`RGEN`).
  Teléfono simulado en la misma tanda: calle 62 vs 39 (v8.08), nuclear 37 vs 6. Espoleta de cohete 4,5 m.

## v8.10 (14/12 noche): vehículos dañables, minigun, láser, heridas, incendios, calles y relleno
- Vehículos: balas, láser, cohetes/obuses/misiles y explosiones dañan a TODOS (tanque, heli, avión, excavadora, autos).
  `vehRay` (rayo contra la caja girada `VBOX`), `vehAt` (proyectiles estallan al tocarlos; `q.own` = vehículo que disparó),
  `vehHurt`/`vehKill` (aguante `VHP` y blindaje `VAR`; al morir estalla, fuego y vuelve a los 12 s). Choques entre
  vehículos: `vehBump` (se separan por peso `VMS`, se empujan y se dañan). Tu propio vehículo recibe 30 % de explosiones.
- Minigun (heli y "Balas" del tanque): `hitscan(..., mg=1)` con trazadoras (`trM`, una malla), arranca trozos de 30 cm
  (`carve`), más cadencia y alcance (340 m); a la gente le arranca partes (`npcHit` tipo 'mg').
- Láser: alcance 420 m (antes 160); ancho 1–6 con flechas ←/→ (teclado), cruceta ←/→ (mando) o barra `#lwBar` del HUD
  (solo pantallas táctiles, con el láser elegido). `setLW`, `lwUI`.
- Heridas: cada parte tiene su color (antes se compartían); el tiro mancha la parte (`wound`, el láser la quema),
  retroceso del cuerpo (`n.ht`), mano en la herida al huir, chorros a pulsos de los muñones, niebla roja y trozos en
  despedazados; sin una pierna se arrastra boca abajo dejando rastro hasta desangrarse (`crawlOrDie`, `n.crawl`).
- Incendios (`addFire`/`updFires`): los de explosión duran 20 s; a más de 70 m se apagan a los 10 s; fuegos pegados se
  juntan; menos llamas lejos o detrás de la cámara; queman al jugador a pie y a la gente que los pisa.
- Calles: bordillo claro (`CURB`), pasos de cebra en cruces con semáforo, y adornos de acera como instancias (k 5–11 en
  `poles`/`PKM`): hidrantes, paradas de autobús, materos, bolsas de basura, señales de PARE, motos y buhoneros (~5000).
- Relleno: terrenos baldíos grandes (30 × 30 m casi vacíos) se llenan con casas, galpones y edificios de 3–6 pisos
  (~2400, `FILLN`), con patio de concreto (`PATIO2`).
- Rendimiento: `propCheck` solo revisa lo que está en el recuadro donde se rompió suelo (`PCB`; antes ~9000 `colTop`
  cada 0,4 s), semáforos en lista aparte (`SEMP`), tráfico mira solo carros cercanos y cada 3 cuadros, minimapa no se
  redibuja si no te mueves, mallas de adornos vacías no se dibujan.
- Pruebas: `sc_v810.js` (vehículos, fuego, láser), `sc_calleD.js` (captura de una parada con adornos).

## v8.11 (24/12/2026): policía, ejército, misiones, sonido y humo
- **Búsqueda**: `crime(calor,puntos,tipo,id)` suma `HEAT`; `STAR` 0–5 (umbrales `STH`). `FOEX`=true mientras el daño es de ellos (no suma ni los hiere).
  Agentes = 14 cupos extra de `NPCS` (`n.slot`, `n.foe` 1 policía / 2 soldado), IA en `foeStep`; equipo en `FHAT/FVEST/FGUN`.
  Patrullas = carros del tráfico con `c.pol` (1 patrulla, 2 camión). Ruta: `polField` llena `PFD` (distancia por calle al jugador cada 2,5 s);
  la usan patrullas (`polPick`) y agentes a pie (`foePath`). Empujan carros civiles; si el camino está cerrado, bajan ahí.
  Helicóptero (`FHL`, dentro de `AIRS` con `foe`) desde 3 estrellas; tanque (`FTK`, `VEH` con `foe`) con 5.
  Se escapa si nadie te ve 12 s; luego baja una estrella cada 8 s. Se apaga en Configuración (`kbLaw`).
- **Misiones**: `MISL`, `misNew(k)`, `misEv(tipo,id)`; edificio marcado con `beam`. Edificio derrumbado = 30 % de sus bloques (`fellCheck`).
- **Sonido**: `snd(tipo,tamaño,dist,x,z)` con lado (panner), retraso por distancia y eco (`RVB`); ambiente en `updAudio`.
- **Efectos**: `PLUMES` (humo de ruinas), `soot` (hollín), `fireLight` (reusa `boomL`: no agrega luces).
- Pruebas: `sc_v811a/b/c/d/e/h` (con `shot.py`, máximo 2 a la vez: más agota la memoria), `fotos.py` (varias capturas, GPU real), `sc_fps811`.
- Lección: la red de calles (`RGN/RGE`) sigue fuera del mapa: filtrar esos nudos.

## v8.12 (24/12/2026)
- Paredes rectas (`wallGeo`, `WDS`), bordes de calle lisos (`gmBuild`, `RSD`), lugares reales (`LUG`, `SY`, `estilo`), letreros (`letreros`), parque infantil (`parquecito`).
- OJO: MeshLambert (r128) NO recibe `cameraPosition`; usar el uniforme `camP` (`CAMU`).
- **Mallas en hilos** (`MW`, `mwSend`, `meshCore`, `meshPut`): 1 o 2 Workers hechos con el código de `meshCore`. Si el navegador los bloquea (o `?hilos=0`) se arma en el hilo principal. En pruebas, `KB.remesh(ms)` arma todo al momento.
- Vértices de 20 bytes (antes 40): `position` + `normal` Int8x4 + `ck` (color en raíz cuadrada + tipo de superficie). Ya no existen `color` ni `mk` en los trozos.
- `lodGo` reparte las zonas que entran por cuadro (cerca primero); `LDA` (90 a 150 m) ajusta sola la distancia con detalle según los FPS; `dynRes` en Ultra baja resolución si no llega a 45 FPS.
- `MATQ`: tipo de superficie que ve el sombreado (11 = pared lisa sin friso caído); `MATK` sigue mandando al romper.
- Medido (THR=4, misma calle): ciudad completa en unos 9 s (v8.11: más de 30 s). Con todo cargado, igual o algo más rápida que v8.11; explosión, 5 estrellas y nuclear: parecido, dentro del ruido.
- Lección: antes de comparar FPS hay que ver que las dos versiones dibujen lo mismo (`pruebas/srv` + `KB.chunksA()`): la v8.11 daba 60 FPS porque la ciudad no había cargado.
- Pruebas nuevas: `sc_tour`, `sc_letras`, `sc_rompe812`, `sc_corre812`, `sc_perf812`; `perfil.py` acepta `INC=1` (inclusivo) y `PRE=archivo.js`. `sc_doors`/`sc_doors2` son del mapa viejo: fallan también en v8.11.

## v8.13 (24/12/2026): aspecto y física de todo lo cercano
- **Nubes** (`CLOUDS`): cúmulos de copos en la tarjeta gráfica (26 nubes × 12 copos, atlas `cloudTex`), cirros en el cielo.
- **Pasto** (`grassG`, `GRN` 4200, 30 m): hojas curvas con ráfagas; se acuesta con el jugador, vehículos, rotor y explosiones
  (`uGP`). Explosión en suelo natural: chorro de terrones y polvo (`MATK[GTOP]===6`).
- **Casas** (`facade`, `facUpd`, `facM`): marcos, rejas finas, balcones, aleros de teja y aires en los edificios cercanos, sin vóxeles.
  `FACS.dirty=1` obliga a rehacerlos (lo hace `stamp`). **Derrumbes** (`TROZOS`, `trozos(cnt)`, `updTrz`): caen pedazos enteros
  de fachada que se parten al tocar el piso.
- **Vehículos**: ruedas y suspensión en el sombreador de `carMatI`. Atributos: `wc` (centro y radio de la rueda, por vértice) e
  `iw` (giro, dirección + 4 si frena, cabeceo, balanceo, por carro). Los manejables usan `uW/uH` (`carSpring`). Piezas: `pk` 2 faro, 3 luz trasera.
  Huellas (`trackQ`, 900), polvo y humo de caucho (`carTrail`), orugas que ruedan (`mkTrack/trackSet`), tanque que se sacude al
  disparar (`rk/rr`), carros que se vuelcan (`c.tip`), rotor que levanta polvo.
- **Personas**: `npcPose` calcula la postura en `n.J` (0-3 ángulo de brazos y piernas, 4-7 codo/rodilla, 8-11 separación, 12-15 doblez de
  lado) y el sombreador `NPSH` dobla codos y rodillas (atributo `ib`; la sombra usa `npcDep`). El paso sale de lo que de verdad
  caminó: los pies no patinan. Muertos: péndulo (`n.fg` = boca arriba o abajo según el golpe, `n.fv`) y extremidades flojas (`n.R` postura final).
  Se corrigió que los brazos apuntaban hacia atrás al huir y al apuntar. Variedad: pelo largo, gorra, morral, estatura, mangas.
- **Armas**: `hand()` hace las manos; `mv('pump'|'roc'|'blk', pieza)` marca piezas móviles que `bakeVM` hornea aparte. `vmAnim` (resortes, vaivén,
  golpe del mazo, corredera, recarga) y `vmFire` (fogonazo `FLM`, casquillos `casM`, luz).
- **Adornos de calle de Blender** (`modelos/calle.bin`, ver `modelos/LEEME.md`): `PKN` cerca, `PKM` lejos; `PKR` metros y `PKC` cantidad.
  Si el archivo no carga, quedan los simples. **Publicar también `modelos/`.**
- Pruebas: `sc_v813a` paisaje, `b` y `f` vehículos, `d` y `e` casas y derrumbe, `g` y `h` personas, `c` e `i` armas. Primero `arranca.py`.
- Lecciones: código que corre al cargar antes de `const ZERO=…,tC=…` no puede usar `tC`. En `mat4`, girar +X sube el frente (-Z).
- **Rendimiento v8.13**: `npcM` guarda los datos de la gente y no se dibuja; `npcCull` copia cada cuadro a `npcD` solo a quien se ve (detallado < 20 m,
  ligero `NPCL` lejos; brazos y piernas en una malla cada uno). Fachadas: cola `FACS.q` con ~0,5 ms por cuadro y rehacer cada 0,3 s.
  Teléfono simulado (THR=4, `sc_fps813.js`, misma ciudad cargada, promedio de 2 tandas alternadas) v8.12 → v8.13: calle 38,5 → 38, parque 42 → 38,5,
  explosión 29,5 → 27. M4: muy variable en ambas. Nuclear (sin frenar la CPU) igual. Qué pesa cada cosa: `sc_peso813.js`; carga: comparar trozos por segundo.

## v9.0 (24/12/2026): física de Blender, montar vehículos, armas nuevas, dinero y tres modos
- **Física y movimientos de Blender** (`modelos/fisica.bin`, fuentes en `blender/`): `FIS` lo carga. `npcAnim` mezcla los clips de gente (caminar, correr,
  apuntar, subir, moto) y `npcMx` arma las matrices; `rdGo` elige una caída simulada para los muertos; `WKS/WKM` piezas del carro que estalla
  (capó, puerta, parachoques, rueda); `rubGo` piedras, `tumbGo` árboles y postes, `volGo` objetos sueltos. `fisReset` al reconstruir. Si el archivo no carga, sigue lo simple.
- **Montar** (`nearVeh` → `{st:carro}` o `{mo:poste k=10}` → `stTomar`): el carro del tráfico se cambia por uno manejable (`stGet`, máximo 2 por tipo) y al bajarse vuelve (`stBack`).
  Patrullas incluidas (`v.pol`, luces y calor). Moto: `carSpring` (caballito), `motoTira` (caída) y piloto visible `AV` + `piloto(dt)` en el puesto `NN` de `npcM`.
- **Armas 7–13** (`NVM`, `armMat`, `modelos/armas.bin`): lanzagranadas, minigun, francotirador (`tiroPerf`, `zoomFov`, `#mira`), lanzallamas (`fuego`), racimo, sísmico (`sismo`), aéreo.
  La pieza que se mueve va en `G.userData.giro`. `rayFino`: las balas entran por los trocitos de 25 cm que faltan (antes se trababan en bloques a medio romper).
- **Economía** (`HIS`, `PREC`, `NIV`, `compra`, `gana`, `niv`, `tiene`): se guarda en `kbHist` (historia), `kbSand` (niveles del sandbox), `kbModo`, `kbGod`.
  xN multiplica el VOLUMEN destruido: radio × raíz cúbica de N. Bomba nuclear xN = N bombas seguidas.
- **Modos**: `jugar('historia'|'sandbox')`, `abreMenu`; Online es un botón apagado. `refW` arma tienda y barra según lo comprado.
- **Historia** (`CAPS`, `HM`): capítulos = lista de pasos (`ir, montar, carrera, blanco, carro, edif, compra, escapa, patrulla, agente, aire, aguanta`). `histEv` recibe los mismos
  sucesos que `misEv`. `ley` enciende la policía solo en ese capítulo (`leyOK`). Las misiones sueltas pagan más según el capítulo.
- Lecciones: `new THREE.Vector4()` empieza en (0,0,0,**1**): la moto salía acostada. `v.st` ya era el timón: no usarlo como marca (ahora se mira `v.g`).
- Medido (THR=4, tandas alternadas) v8.13 → v9.0: calle 33 → 30, parque 35 → 35; explosión igual en el perfil (física nueva: 2,9 % del cuadro). Diferencias dentro del ruido.
- Pruebas: `sc_v9a` armas en mano, `sc_v9c1/c2` volumen por arma y mejora contra un muro, `sc_v9h0/h6/h9` los 12 capítulos, `sc_v9k` casos especiales,
  `sc_v9pil` moto y piloto, `sc_v9tw` torre, `sc_v9x10` todo a x10, `pantallas.py` menú, tienda e historia.

### v9.0: rendimiento (25/12/2026)
Teléfono simulado (THR=4, tandas alternadas contra la v9.0 sin optimizar, resolución automática activa): quieto 30 → 47 FPS, caminando 22 → 36,
explosiones 19 → 27. Con la resolución fija: quieto +22 %, caminando +11 % (el resto lo da la resolución automática).
- **Zonas juntas** (`GRZ`, `grStep`): lista de zonas que cambiaron en vez de recorrer 16 384 casillas. Dibujos de ciudad 113 → 39.
- **Filtro de órdenes WebGL** (junto a `const R`): three r128 reconfigura cada `InstancedMesh` en cada dibujo; se recuerda por VAO. ~750 → 60 órdenes por cuadro.
- **`instRng`**: sube solo las copias en uso (`count`). OJO: si una lista cambia sin `needsUpdate`, no se sube. `renderBufferDirect` salta lo que tiene 0 copias o `nv` (adornos fuera de la vista).
- **Sombras** (`ShaderChunk` retocado antes de crear materiales): 5 lecturas en vez de 16 salvo en bordes; nada si la cara da la espalda al sol. En movimiento, cada 2 cuadros bajo 50 FPS y cada 3 bajo 32.
- **`dynRes`**: busca 60 (antes 45) hasta 60 % de resolución, actúa aunque la CPU vaya cargada (`c*f<800`) y no repite en 45 s la que no dio (`drHi`).
- Gente fuera de la vista: cada 4 cuadros (`sk`). Colores de gente y carros: solo si cambian.
- El cielo se pinta de último (`xyww`, `renderOrder` 9) y la ciudad de cerca a lejos (`ordenD`, `rd`): en la Iris Xe no se notó.
- **Fallo corregido** (también en v8.13): al recuperar la tarjeta gráfica (`webglcontextrestored`) la ciudad volvía negra; ahora recarga las texturas.
- Lección: `perfil.py` con THR=4 frena menos que `fps.py`; para FPS usar `fps.py`. Lo más fiable: apagar partes en la misma partida (`sc_abl9`, `sc_abx9`). No tapar la ventana.
- Pruebas: `sc_real9` (quieto y caminando), `sc_realx9` (explosiones), `sc_cmp9` (mismas vistas), `sc_ctx9` (perder la tarjeta), `sc_cnt9` (órdenes).
