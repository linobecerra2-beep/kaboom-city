# Adornos de calle de Kaboom City hechos en Blender

12 modelos en `calle.bin` (530 KB), con el mismo origen, tamaño y orientación que los del juego.
El orden del archivo es el de `PKM` (k 0–11): poste, farola, semáforo, banco, papelera, hidrante, parada, matero, basura,
señal PARE, moto, buhonero.

## Conectarlos al juego
1. Copiar `calle.bin` a `Kaboom game/modelos/calle.bin`.
2. `python aplicar.py "ruta/index.html"`. Cambia 4 puntos de ese archivo. Si alguno no calza, no escribe nada.
3. Al publicar, incluir `modelos/calle.bin` en el commit y en el artefacto. En `pruebas/copia_prueba.sh`, copiar también `modelos/`.

Si `calle.bin` no carga, el juego sigue con los modelos simples de siempre.

## Cómo funciona
- `PKN[k]`: malla detallada del tipo k. Se dibuja solo cerca; más lejos sigue `PKM[k]`.
- `PKR[k]`: hasta cuántos metros. `PKC[k]`: cuántos a la vez. Si el teléfono va justo, bajar estos dos.
- Las luces del semáforo las sigue poniendo el juego (`semL`); los cables llegan a los aisladores del poste.

## Probado (copia de la v8.13 en trabajo, 24/12)
- Fotos de los 12 dentro del juego, sin errores de consola: `fotos/`.
- Medido en 5 lugares, con y sin los modelos: +3 % a +9 % de triángulos y +2 a +6 llamadas de dibujo.
- **Sin medir:** FPS en un teléfono real.

## Rehacer o cambiar un modelo
`blender --background --python calle.py -- <carpeta> [nombres] [foto.jpg]`
`kb.py` es la librería (formas, sombras de contacto en los colores, exportar y foto de control).

## Otros archivos
- `fisica.bin` (302 KB): caídas de personas, carros que estallan, piedras, árboles, postes y movimientos de la gente, simulados en Blender.
  Rehacer: `fisica.py` y `animar.py` (cada uno a un `.json`) y luego `python empacar.py <carpeta de los json> ../modelos/fisica.bin`.
- `armas.bin` (1,1 MB): 7 armas nuevas con sus piezas móviles (`nombre.1`), la moto para montar y las piezas sueltas de carro.
  Rehacer: `blender --background --factory-startup --python armas.py -- ../modelos todos [foto.jpg]`.
- Las fuentes están en `../blender/`. **Publicar los tres `.bin`.**
