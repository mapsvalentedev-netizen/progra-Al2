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

#1. Directorio: `pwd` (Resultado: /home/@usuariogithub/progra-Al2/data)

#2. Tamaño del archivo: `ls -lh data/datos.csv` (Resultado: Aprox. 40MB)

#3. Número de líneas: `wc -l data/datos.csv` (Resultado: 191408)

#4. Observaciones (sin encabezado): `tail -n +2 data/datos.csv | wc -l` (Resultado: 191407)

#5. Primeras 5 filas.
head datos.csv 
VIN (1-10),County,City,State,Postal Code,Model Year,Make,Model,Electric Vehicle Type,Clean Alternative Fuel Vehicle (CAFV) Eligibility,Electric Range,Legislative District,DOL Vehicle ID,Vehicle Location,Electric Utility,2020 GEOID
3FMTK3SU8P,King,Seattle,WA,98177,2023,FORD,MUSTANG MACH-E,Battery Electric Vehicle (BEV),Eligibility unknown as battery range has not been researched,0,32,254622924,POINT (-122.37238 47.74068),CITY OF SEATTLE - (WA)|CITY OF TACOMA - (WA),53033000402
JM3KKEHA8S,Thurston,Yelm,WA,98597,2025,MAZDA,CX-90,Plug-in Hybrid Electric Vehicle (PHEV),Not eligible due to low battery range,26,2,277791643,POINT (-122.60735 46.94239),PUGET SOUND ENERGY INC,53067012412
5YJ3E1EB8J,King,Sammamish,WA,98075,2018,TESLA,MODEL 3,Battery Electric Vehicle (BEV),Clean Alternative Fuel Vehicle Eligible,215,41,347418676,POINT (-122.03539 47.61344),PUGET SOUND ENERGY INC||CITY OF TACOMA - (WA),53033032224
JHMZC5F12K,Island,Oak Harbor,WA,98277,2019,HONDA,CLARITY,Plug-in Hybrid Electric Vehicle (PHEV),Clean Alternative Fuel Vehicle Eligible,47,10,223620701,POINT (-122.64682 48.29077),PUGET SOUND ENERGY INC,53029970800
1C4RJXN65R,Kitsap,Bremerton,WA,98312,2024,JEEP,WRANGLER,Plug-in Hybrid Electric Vehicle (PHEV),Not eligible due to low battery range,21,26,256402674,POINT (-122.65223 47.57192),PUGET SOUND ENERGY INC,53035080600
5YJ3E1EA3J,Kitsap,Bainbridge Island,WA,98110,2018,TESLA,MODEL 3,Battery Electric Vehicle (BEV),Clean Alternative Fuel Vehicle Eligible,215,23,295732972,POINT (-122.521 47.62759),PUGET SOUND ENERGY INC,53035090800
KNDPYDDH0R,Thurston,Olympia,WA,98502,2024,KIA,SPORTAGE,Plug-in Hybrid Electric Vehicle (PHEV),Clean Alternative Fuel Vehicle Eligible,34,22,265842895,POINT (-122.92018 47.04575),PUGET SOUND ENERGY INC,53067010600
5YJXCBE23K,King,Kirkland,WA,98033,2019,TESLA,MODEL X,Battery Electric Vehicle (BEV),Clean Alternative Fuel Vehicle Eligible,289,45,195738217,POINT (-122.2066 47.67887),PUGET SOUND ENERGY INC||CITY OF TACOMA - (WA),53033022401
1N4BZ0CP1H,King,Auburn,WA,98092,2017,NISSAN,LEAF,Battery Electric Vehicle (BEV),Clean Alternative Fuel Vehicle Eligible,107,47,242562876,POINT (-122.18263 47.31825),PUGET SOUND ENERGY INC||CITY OF TACOMA - (WA),53033029602

#6. Ultimas 5 filas.
tail datos.csv 
5UX43EU03S,King,Seattle,WA,98146,2025,BMW,X5,Plug-in Hybrid Electric Vehicle (PHEV),Clean Alternative Fuel Vehicle Eligible,40,34,272111654,POINT (-122.36322 47.49736),CITY OF SEATTLE - (WA)|CITY OF TACOMA - (WA),53033026500
7SAYGAEE3S,King,Seattle,WA,98118,2025,TESLA,MODEL Y,Battery Electric Vehicle (BEV),Eligibility unknown as battery range has not been researched,0,37,279126508,POINT (-122.28083 47.54693),CITY OF SEATTLE - (WA)|CITY OF TACOMA - (WA),53033011101
3GN7DMRP5T,Snohomish,Lake Stevens,WA,98258,2026,CHEVROLET,EQUINOX,Battery Electric Vehicle (BEV),Eligibility unknown as battery range has not been researched,0,44,286850378,POINT (-122.06402 48.01497),PUGET SOUND ENERGY INC,53061052606
WB533CF05P,King,Seattle,WA,98109,2023,BMW,IX,Battery Electric Vehicle (BEV),Eligibility unknown as battery range has not been researched,0,36,244650269,POINT (-122.34845 47.63283),CITY OF SEATTLE - (WA)|CITY OF TACOMA - (WA),53033007203
7SAYGAEE2S,Snohomish,Everett,WA,98204,2025,TESLA,MODEL Y,Battery Electric Vehicle (BEV),Eligibility unknown as battery range has not been researched,0,38,274014611,POINT (-122.24128 47.91088),PUGET SOUND ENERGY INC,53061041906
5YJ3E1EA6T,King,Kent,WA,98031,2026,TESLA,MODEL 3,Battery Electric Vehicle (BEV),Eligibility unknown as battery range has not been researched,0,47,292759134,POINT (-122.20125 47.39318),PUGET SOUND ENERGY INC||CITY OF TACOMA - (WA),53033029408
5YJ3E1EA4R,Franklin,Pasco,WA,99301,2024,TESLA,MODEL 3,Battery Electric Vehicle (BEV),Eligibility unknown as battery range has not been researched,0,9,272852555,POINT (-119.09467 46.23542),BONNEVILLE POWER ADMINISTRATION||PUD NO 1 OF FRANKLIN COUNTY,53021020503
5YJ3E1EC5M,Snohomish,Snohomish,WA,98296,2021,TESLA,MODEL 3,Battery Electric Vehicle (BEV),Eligibility unknown as battery range has not been researched,0,44,166817724,POINT (-122.15134 47.88512),PUGET SOUND ENERGY INC,53061052121
1C4JJXR67P,Stevens,Loon Lake,WA,99148,2023,JEEP,WRANGLER,Plug-in Hybrid Electric Vehicle (PHEV),Not eligible due to low battery range,21,7,251080987,POINT (-117.63731 48.06288),NO KNOWN ELECTRIC UTILITY SERVICE,53065951301
1C4RJYB67P,Spokane,Deer Park,WA,99006,2023,JEEP,GRAND CHEROKEE,Plug-in Hybrid Electric Vehicle (PHEV),Not eligible due to low battery range,25,7,256123444,POINT (-117.47154 47.95431),BONNEVILLE POWER ADMINISTRATION||AVISTA CORP||INLAND POWER & LIGHT COMPANY,53063010301

#7. Nombre de las columnas.
head -n 1 datos.csv | tr ',' '\n' | cat -n
     1	VIN (1-10)
     2	County
     3	City
     4	State
     5	Postal Code
     6	Model Year
     7	Make
     8	Model
     9	Electric Vehicle Type
    10	Clean Alternative Fuel Vehicle (CAFV) Eligibility
    11	Electric Range
    12	Legislative District
    13	DOL Vehicle ID
    14	Vehicle Location
    15	Electric Utility
    16	2020 GEOID


## Hallazgo del integrante A

¿Cuáles son los 5 años de modelo (model year) con más vehículos registrados?

% tail -n +2 data/datos.csv | cut -d',' -f6 | sort | uniq -c | sort -nr | head -5

### Explicación del comando
* `tail -n +2 data/datos.csv`: Lee el archivo omitiendo la primera línea (para saltarse el encabezado de las columnas).
* `cut -d',' -f6`: Divide cada línea usando la coma como separador y extrae únicamente la sexta columna, que corresponde al año del modelo (Model Year).
* `sort`: Ordena los años extraídos de manera secuencial para agrupar los que son iguales.
* `uniq -c`: Revisa la lista ordenada y cuenta cuántas veces se repite cada año, colocando el total al lado de cada uno.
* `sort -nr`: Toma esos resultados y los vuelve a ordenar numéricamente (`-n`) y en reversa (`-r`), de modo que el año con más vehículos quede hasta arriba.
* `head -5`: Corta la lista para mostrarte únicamente los primeros 5 renglones (el Top 5).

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
quita el header | refiere a la columna 7 | Ordena para el consecuente unique | encuentra los valor unicos | ordena los valores unicos de mayor a menor | muestra los primeros cinco results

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

ESTADO_CONCLUSION: Los principales hallazgos del análisis fueron: 1) los vehículos 2023 lideran el mercado y 2) Tesla lleva la delantera en venta de autos electricos en Estados Unidos.


## Reflexión sobre Git

1 ¿Por qué en la primera parte ambas personas pudieron modificar docs/reporte.md sin generar un conflicto?
Porque estábamos actualizando partes diferentes de un archivo en distintas ramas.

2 ¿Por qué en la segunda parte sí apareció un conflicto?
Porque estabamos modificando la misma linea del mismo archivo.

3 ¿Qué información les dio git status durante la resolución?
En GitHub This branch has conflicts that must be resolved
Use the web editor or the command line to resolve conflicts before continuing.
* docs/reporte.md

En la terminal nos mando esto
nothing to commit, working tree clean
aldoher@Aldo:~/progra-Al2$ git pull origin main
From github.com:mapsvalentedev-netizen/progra-Al2
 * branch            main       -> FETCH_HEAD
hint: You have divergent branches and need to specify how to reconcile them.
hint: You can do so by running one of the following commands sometime before
hint: your next pull:
hint: 
hint:   git config pull.rebase false  # merge
hint:   git config pull.rebase true   # rebase
hint:   git config pull.ff only       # fast-forward only
hint: 
hint: You can replace "git config" with "git config --global" to set a default
hint: preference for all repositories. You can also pass --rebase, --no-rebase,
hint: or --ff-only on the command line to override the configured default per
hint: invocation.

4 ¿Qué hicieron para resolver el conflicto?
La persona que estaba atrasada, regreso a su rama e hizo git pull origin main, lo que ocasiono que chocaran las dos versiones y entonces ya se le quitaron los headers de conflicto para que pudiera ya correr como si nada

5 ¿Resolver un conflicto significa necesariamente escoger la versión de una sola persona?
No, se pueden las dos o una o la otra. La persona que revisa el conflicto es quien toma la decisión (obviamente teniendo sus permisos)

6 ¿Qué prácticas podrían utilizar en un proyecto real para reducir conflictos?
Siempre antes de empezar a trabajar hacer git pull origin main desde las nuevas ramas. Coordinarnos en cuanto a quien va a trabajar con que linea en caso de estar en el mismo archivo para hacerlo en fases.

7¿Qué diferencia observaron entre trabajar en una rama y trabajar directamente en main?
Al trabajar en una rama, una vez que ya se hizo y aprobó un pull request ya deja de servir y tenemos que hacer una nueva, entonces es mas trabajo pero la ventaja es que podemos trabajar de manera simultánea y decidir cuando es el mejor momento para integrar los cambios de todos aquellos que los hayan realizado.

