A partir de la retroalimentacion de la profesora Elena sobra la Tarea 4, en este update se incluiran los siguientes cambios:
1 Agregar el CHANGELOG (Alfonso) DONE
2 OPCION 1 DE LAS INSTRUCCIONES (Aldo)
3 Mejora de N01 (Aldo)
4 Modular N02 (Alfonso) DONE
5 Limpieza del README incluyendo quitar los resultados
y pasar a bash las instrucciones de instalacion y de apertura del reporte con bash (Aldo)
6 Nos reuniremos el jueves de la siguiente semana a la misma hora para trabajar en la dockerizacion del producto.

## NOTAS

PUNTO CUATRO
Se tomaron cada una de las secciones de codigo de visualizacion generado por AI y entregado en la etapa anterior,
una a una, y se pidio al LLM que tomase los parametros genericos para hacerlos reutilizables
y se agregaron uno a uno al nuevo archivo src/visualization/viz.py. Los SQLs fueron creados en la etapa anterior
con IA, tras haber seleccionado las variables que utilizariamos, asi como la estructura general que tendria
la consulta.

TLDR: Todas las formulas Modularización de 5 visualizaciones
Se transformó el código suelto del notebook en funciones reutilizables dentro de viz.py
con parámetros genéricos (nombres de columnas, títulos, rutas de salida y estilos)
sin alterar la lógica ni el diseño original.
