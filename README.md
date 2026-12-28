# Troyes

Mapa interactivo HTML para localizar Troyes y consultar los lugares de formación citados en el contrato marco, con un radio de 50 km desde el Ayuntamiento.

## Uso

Abre `index.html` en un navegador. La página permite:

- mostrar u ocultar el radio orientativo de 50 km y los marcadores;
- cambiar entre las vistas de Francia, el radio completo y los lugares citados;
- acercarse a cada ubicación desde la lista;
- abrir la ficha fotográfica pulsando el número de un lugar, tanto en la lista como en su marcador;
- consultar la dirección, la distancia aproximada al Ayuntamiento y la fuente de cada coordenada.

Requiere conexión a Internet para cargar MapLibre GL JS desde `unpkg.com` y el estilo, las teselas vectoriales, las fuentes y los sprites de OpenFreeMap. Las cuatro fotografías están incrustadas en `index.html`, por lo que no necesitan una carpeta de imágenes ni solicitudes adicionales. No utiliza los servidores raster de `tile.openstreetmap.org`, que pueden rechazar las solicitudes realizadas desde archivos locales sin `Referer`.

## Fotografías y licencias

| Lugar | Autor | Licencia | Fuente |
|---|---|---|---|
| Ayuntamiento de Troyes | DXR | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/deed.es) | [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Maison_Commune_-_H%C3%B4tel_de_Ville,_Troyes_20140509_1.jpg) |
| Hôtel du Petit Louvre | DXR | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) | [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:H%C3%B4tel_du_Petit_Louvre,_Troyes,_South_view_20140509_1.jpg) |
| Espace Audiffred | Valentin F.R. | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/deed.es) | [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Ancien_orphelinat_Audiffred.jpg) |
| Espace Argence | Chabe01 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es) | [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Espace_Argence_Troyes_2.jpg) |

Las miniaturas de 960 px se distribuyen incrustadas en el HTML; se eliminó el EXIF sin modificar los píxeles. Las imágenes CC BY-SA continúan bajo su misma licencia. La foto de Audiffred muestra el antiguo orfanato, identificado como el actual CMAS por sus coordenadas y por fuentes históricas locales.

No se ha encontrado una foto adecuada y verificable del Centre Technique Municipal ni de la sede de Troyes Champagne Métropole. Esos dos visores muestran un aviso. No se han incorporado imágenes de Google Maps ni de las webs institucionales sin autorización; las vistas localizadas en Mapillary no mostraban de forma útil y verificable esos dos edificios.

## Validación

Ejecuta `python3 tests/validate_map.py` para comprobar el HTML, la sintaxis JavaScript, los controles, las direcciones y las coordenadas. El workflow `.github/workflows/validate.yml` ejecuta la misma validación en las pull requests, en los pushes a `main` y manualmente.

## Alcance

El círculo toma como referencia el Ayuntamiento de Troyes. La expresión contractual « résidence professionnelle » es ambigua, por lo que la visualización no constituye una interpretación jurídica definitiva. Los lugares marcados son posibles sedes INTRA citadas en el CCAP 6-1 y en el CCTP del lote 21; su inclusión no confirma disponibilidad.
