# Reporte de exploración

## Integrantes

- Integrante A: ALDO JESUS HERNANDEZ GUTIERREZ
- Integrante B: ALFONSO GOMEZ URQUIZA GARCIA

## Base de datos

Nombre: VEHICULOS ELECTRICOS EN ESTADOS UNIDOS

Fuente: https://data.wa.gov/api/views/f6w7-q2d2/rows.csv?accessType=DOWNLOAD

Descripción breve: La base de datos muestra toda la posesion de vehiculos electricos  en Estados Unidos

## Exploración inicial

La base de datos cuenta con 16 variables.

## Hallazgo del integrante A

¿Cuáles son los 5 años de modelo (model year) con más vehículos registrados?

% tail -n +2 data/datos.csv | cut -d',' -f6 | sort | uniq -c | sort -nr | head -5

### Resultado
39634 2023
27832 2022
20000 2021
17834 2018
15654 2024

### Interpretación
La gran mayoría de los vehículos eléctricos registrados son modelos recientes (2021-2024), destacando el 2023 como el año de mayor adopción de estos vehículos.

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

TESLA fue la numero uno, seguido por Chevrolet con 83% menos presencia.

## Conclusión del equipo

ESTADO_CONCLUSION: PENDIENTE

## Reflexión sobre Git

Pendiente.
