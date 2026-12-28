# Troyes

Mapa interactivo HTML para localizar Troyes y consultar los lugares de formación citados en el contrato marco, con un radio de 50 km desde el Ayuntamiento.

## Uso

Abre `index.html` en un navegador. La página permite:

- mostrar u ocultar el radio orientativo de 50 km y los marcadores;
- cambiar entre las vistas de Francia, el radio completo y los lugares citados;
- acercarse a cada ubicación desde la lista o desde su marcador;
- consultar la dirección, la distancia aproximada al Ayuntamiento y la fuente de cada coordenada.

Requiere conexión a Internet para cargar MapLibre GL JS desde `unpkg.com` y el estilo, las teselas vectoriales, las fuentes y los sprites de OpenFreeMap. No utiliza los servidores raster de `tile.openstreetmap.org`, que pueden rechazar las solicitudes realizadas desde archivos locales sin `Referer`.

## Validación

Ejecuta `python3 tests/validate_map.py` para comprobar el HTML, la sintaxis JavaScript, los controles, las direcciones y las coordenadas. El workflow `.github/workflows/validate.yml` ejecuta la misma validación en las pull requests, en los pushes a `main` y manualmente.

## Alcance

El círculo toma como referencia el Ayuntamiento de Troyes. La expresión contractual « résidence professionnelle » es ambigua, por lo que la visualización no constituye una interpretación jurídica definitiva. Los lugares marcados son posibles sedes INTRA citadas en el CCAP 6-1 y en el CCTP del lote 21; su inclusión no confirma disponibilidad.
