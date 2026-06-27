# Sellos de pronósticos — Quiniela del Mundial 2026

Registro **público y a prueba de manipulaciones** de los pronósticos de la
quiniela. Existe por una sola razón: que **nadie tenga que confiar en la palabra
del administrador**. Cualquier participante puede comprobar, por su cuenta y con
matemáticas, que ningún pronóstico se modificó después del cierre y que el
administrador —que también juega— no tuvo ninguna ventaja.

## El problema que resuelve

El administrador de la quiniela tiene acceso técnico a la base de datos. En
teoría podría:

- cambiar su propio pronóstico después de ver un resultado, o
- mirar los pronósticos ajenos antes de cerrar el suyo.

Este registro demuestra que eso **no** ocurre. No con una promesa, sino con una
prueba que cualquiera puede verificar.

## Cómo funciona

Cuando un partido cierra (15 minutos antes del pitazo inicial), el sistema toma
**todos** los pronósticos de ese partido —el del administrador incluido— y
calcula su **huella digital** (un hash SHA-256): una cadena de 64 caracteres con
dos propiedades clave:

1. Cambia por completo si se altera aunque sea un solo dígito de un solo
   pronóstico.
2. Es imposible deducir los pronósticos a partir de ella (no revela las
   apuestas de nadie).

Esa huella se publica **aquí**, en este repositorio público, **antes** de que
ruede el balón. Desde ese instante los pronósticos quedan "sellados": si alguien
modificara uno, la huella dejaría de coincidir y la manipulación sería evidente.

La fecha de publicación queda registrada de forma independiente para que el
administrador no pueda "retroceder en el tiempo" y rehacer un sello:

- el **commit de GitHub**, con su fecha y su historial inmutable;
- la **misma huella compartida en el grupo** de la quiniela, donde cada quien
  guarda su copia; y
- opcionalmente, un anclaje en la **cadena de Bitcoin** mediante OpenTimestamps.

## Cómo verificar (cuando el partido ya cerró)

1. Obtén los pronósticos ya revelados del partido (exportados desde la app).
2. Descarga de este repo el sello del partido: `commitments/match-<n>.json`.
3. Ejecuta el verificador (Python 3, sin dependencias):

   ```
   python3 verify/verify.py commitments/match-49.json pronosticos-match-49.json
   ```

   Si imprime `OK`, la huella coincide: los pronósticos son **exactamente** los
   que estaban sellados antes del partido. Si imprime `MISMATCH`, algo cambió.

¿Quieres probar el verificador ahora mismo? Hay un ejemplo de juguete incluido:

```
python3 verify/verify.py verify/example/commitment.json verify/example/predictions.json
```

No necesitas confiar en nadie: el cálculo lo haces tú.

## Privacidad

Aquí solo se publican las **huellas**, nunca los pronósticos en claro. Tus
predicciones siguen siendo privadas dentro de la app; la huella basta para
probar integridad sin exponer las apuestas de nadie a todo internet.

## Detalles técnicos

El formato exacto del sello, la serialización canónica y el algoritmo están en
[SPEC.md](SPEC.md). El verificador de referencia es
[verify/verify.py](verify/verify.py).
