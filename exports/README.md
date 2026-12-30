# Exportación de la tabla del lote 21

Fuente: notification **MP012600775**, página 1 de `01_Notification_Attribution_Lot21_Signee_2026-12-22.pdf`.

SHA-256 del PDF de origen: `5275fa30b5800df94c8b504ed9075fd1ec851d0e242d4ba9f79d9d536c384598`.

Los valores se contrastaron entre la extracción OCR y el contenido interno del PDF. La tabla tiene cinco columnas y una fila de datos. La celda de **CMAS está vacía en el original**; no representa un importe cero.

- `lot-21-logiciel-pao-montants.xlsx`: importes numéricos con formato de euros, filtros, cabecera inmovilizada y diseño horizontal para impresión.
- `lot-21-logiciel-pao-montants.csv`: texto visible de la tabla, codificado en UTF-8 con BOM.

El PDF original no se incluye y los exports no contienen los datos personales del resto del documento.

Validación: `python3 tests/validate_exports.py`.
