# Propuesta del proyecto

## Titulo

**Optimizacion de recursos radio para la coexistencia de servicios URLLC y
eMBB mediante BWPs y numerologias diferenciadas en redes 5G NR.**

## Problema

URLLC busca baja latencia y alta confiabilidad, mientras que eMBB busca maximizar
la tasa de datos. Cuando ambos comparten los mismos recursos, una carga eMBB
alta puede perjudicar el servicio critico. 5G NR permite dividir el espectro en
BWPs con configuraciones distintas, pero reservar demasiado espectro para URLLC
tambien puede desperdiciar capacidad.

## Hipotesis

Una separacion adecuada de BWPs, acompañada de una numerologia mayor para
URLLC, reduce su retardo y mejora la entrega de paquetes frente a un BWP
compartido, con una perdida acotada de throughput eMBB.

## Objetivo general

Evaluar y optimizar la particion de recursos entre trafico URLLC y eMBB en una
celda 5G NR, considerando simultaneamente latencia, entrega de paquetes y
throughput.

## Objetivos especificos

1. Implementar una linea base con un unico BWP compartido.
2. Implementar escenarios con dos BWPs y numerologias diferenciadas.
3. Evaluar varias particiones de ancho de banda y niveles de carga eMBB.
4. Medir throughput, retardo, jitter, perdidas y cumplimiento de SLA.
5. Seleccionar la configuracion que maximice eMBB bajo restricciones URLLC.

## Contribucion

La contribucion no es una interfaz grafica ni un nuevo simulador. Es una
metodologia reproducible de exploracion y seleccion de configuraciones BWP bajo
objetivos contrapuestos, respaldada por simulacion del stack 5G NR en 5G-LENA.

## Limites declarados

- El trafico de aplicacion es sintetico.
- La primera iteracion usa retardo agregado de FlowMonitor.
- La seleccion inicial es *offline*: prueba configuraciones y recomienda una.
- No se afirmara que existe reconfiguracion dinamica de BWP hasta implementarla.

