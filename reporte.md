# Reporte de exploración

## Integrantes

- Integrante A: ALDO
- Integrante B: ALFONSO GOMEZ URQUIZA GARCIA

## Base de datos

Nombre: VEHICULOS ELECTRICOS EN ESTADOS UNIDOS

Fuente: https://data.wa.gov/api/views/f6w7-q2d2/rows.csv?accessType=DOWNLOAD

Descripción breve: La base de datos muestra toda la posesion de vehiculos en Estados Unidos

## Exploración inicial

La base de datos cuenta con 16 variables.

## Hallazgo del integrante A

Pendiente.

## Hallazgo del integrante B

¿Cuáles son los diez valores más frecuentes de la variable Make?

% tail -n +2 datos.csv | cut -d',' -f7 | sort | uniq -c | sort -nr | head      

122291 TESLA
20218 CHEVROLET
15997 FORD
15994 NISSAN
14897 KIA
14374 TOYOTA
12581 HYUNDAI
12395 BMW
10150 RIVIAN
8255 VOLVO


TESLA es el Maker numero uno de carros electricos en Estados Unidos, superando a TESLA por mas de un 83% al siguiente en la lista que es Chevrolet.

## Conclusión del equipo

ESTADO_CONCLUSION: PENDIENTE

## Reflexión sobre Git

Pendiente.
