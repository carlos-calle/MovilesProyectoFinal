# **Diseño y Evaluación de Proyectos de Fin de Grado en Comunicaciones Móviles 5G**

## **Análisis del Entorno Computacional y Viabilidad de Simulación**

El desarrollo de simulaciones a nivel de sistema (system-level) para redes de quinta generación (5G) demanda una convergencia compleja entre la fidelidad del modelo matemático, la rigurosidad de los protocolos estandarizados por el 3GPP y la capacidad computacional del hardware subyacente. En el ámbito académico contemporáneo, la evaluación empírica de redes móviles depende de plataformas informáticas capaces de procesar millones de eventos discretos, cálculos matriciales de propagación electromagnética y algoritmos de planificación de recursos en fracciones de milisegundo.  
El entorno de hardware disponible, caracterizado por un procesador AMD Ryzen 5 3500U con gráficos integrados Radeon Vega y una memoria RAM total de 6 GB (con una disponibilidad efectiva aproximada de 2.2 GB en estado de reposo operativo), impone un paradigma de diseño de investigación fundamentado en la abstracción y la optimización extrema1. La memoria de acceso aleatorio representa el cuello de botella más crítico para la viabilidad experimental en este contexto. La compilación de simuladores basados en C++ con dependencias de red profundas, como el Network Simulator 3 (ns-3) acoplado al módulo 5G-LENA, exige sistemáticamente la asignación de al menos 8 GB de memoria durante la fase de enlazado de bibliotecas (linking), lo que inevitablemente derivaría en errores de desbordamiento de memoria (Out-Of-Memory) si se ejecuta a través de infraestructuras de virtualización como Windows Subsystem for Linux (WSL2)1. Asimismo, el despliegue de máquinas virtuales preconfiguradas para entornos como Simu5G sobre OMNeT++ establece requisitos mínimos de 4 a 8 GB de RAM dedicada exclusivamente al sistema invitado, imposibilitando su adopción convencional en el equipo descrito4.  
Por otro lado, los avances recientes en simulación de canal determinista mediante trazado de rayos (Ray-Tracing), ejemplificados por bibliotecas como Sionna RT, requieren aceleración nativa mediante Unidades de Procesamiento Gráfico (GPU) con soporte explícito para núcleos CUDA y arquitecturas de tensores en memoria3. La dependencia exclusiva de una GPU Radeon Vega integrada sin memoria VRAM dedicada ni soporte nativo para los tensores de TensorFlow/PyTorch que utiliza Sionna margina la viabilidad de renderizados electromagnéticos en tiempo real3.  
Consecuentemente, el diseño metodológico de los proyectos propuestos se aleja de las plataformas monolíticas hiperrealistas y abraza simuladores de eventos discretos basados en Python, entornos de abstracción de capa física en MATLAB, y técnicas de simulación que aprovechan datos sintéticos o trazas de canal precomputadas. Estas metodologías permiten validar hipótesis complejas sobre algoritmos de planificación, latencia y topologías de red sin comprometer la integridad térmica y operativa del hardware disponible.

## **Propuestas de Investigación en Paradigmas 5G Emergentes**

A continuación se desarrolla una evaluación exhaustiva de diez proyectos de investigación focalizados en paradigmas emergentes de 5G. Cada propuesta ha sido meticulosamente estructurada para maximizar la contribución experimental manteniendo la coherencia con las restricciones computacionales expuestas.

### **Asignación Dinámica de Recursos en Network Slicing 5G a Nivel RAN**

El concepto de Network Slicing representa una de las innovaciones más disruptivas del estándar 5G, permitiendo la instanciación de redes lógicas independientes sobre una infraestructura física compartida10. Mientras que gran parte de la industria ha resuelto el slicing a nivel del núcleo de red (Core Network), el aislamiento de recursos en la Red de Acceso Radio (RAN) permanece como un desafío técnico monumental debido a la naturaleza estocástica del canal inalámbrico11. Esta investigación se centra en la orquestación matemática de los Bloques de Recursos Físicos (PRB) en el dominio del tiempo y la frecuencia para satisfacer simultáneamente perfiles de tráfico antagónicos: banda ancha móvil mejorada (eMBB) y comunicaciones ultra confiables de baja latencia (URLLC).

| Dimensión del Proyecto | Descripción Detallada de la Propuesta |
| :---- | :---- |
| **Título Provisional** | Evaluación de heurísticas de asignación inter-slice e intra-slice para la coexistencia de tráfico eMBB y URLLC en redes de acceso 5G. |
| **Paradigma Abordado** | Network Slicing y Planificación de Redes a nivel MAC. |
| **Problema a Resolver** | El particionamiento estático del espectro radioeléctrico genera ineficiencia espectral por subutilización, mientras que el particionamiento puramente dinámico introduce Jitter severo que compromete la entrega determinista requerida por los paquetes URLLC. |
| **Hipótesis Experimental** | La implementación de un algoritmo de planificación jerárquico que reserve un límite inferior estricto de PRBs para URLLC, permitiendo simultáneamente el uso oportunista por parte de eMBB, mejorará la eficiencia espectral global en un 20% frente a esquemas estáticos, manteniendo las violaciones de latencia URLLC por debajo del umbral del 1%. |
| **Factor de Innovación** | Desplazamiento del análisis de Slicing desde el plano de transporte hacia la capa MAC, evaluando el impacto directo del esquema de modulación y codificación (MCS) sobre la latencia de aislamiento. |
| **Escenario Simulado** | Una única estación base (gNB) operando en modo FDD o TDD, atendiendo a dos grupos lógicos de dispositivos de usuario (UE): un conglomerado exigiendo descargas continuas de alto volumen y un grupo de sensores industriales emitiendo telemetría crítica esporádica12. |
| **Entradas y Métricas** | Entradas: Tasa de llegada de paquetes (distribuciones de Poisson/Pareto), tamaño de payload, topología de la celda. Salidas: Latencia per-slice, Throughput agregado, Tasa de descarte de bloques de transporte. |
| **Baseline Comparativo** | Algoritmo de particionamiento completamente estático (Static Resource Allocation) contrastado con un planificador Round Robin genérico sin diferenciación de QoS10. |
| **Stack Tecnológico** | Lenguaje Python 3.8, bibliotecas SimPy y Pandas, marco de simulación académica Py5cheSim12. |
| **Requisitos Hardware** | Mínimos. La simulación de eventos discretos pura en Python no satura la memoria RAM. Operará fluidamente en el AMD Ryzen 5 utilizando menos de 500 MB de RAM12. |
| **Nivel de Dificultad** | 3\. Requiere comprensión profunda del estándar 3GPP en cuanto a mapeo de SINR a CQI y arquitecturas de software orientadas a objetos15. |
| **Tiempo Estimado** | 8 a 10 semanas de desarrollo iterativo. |
| **Riesgos Principales** | La documentación de simuladores académicos creados en Python como Py5cheSim puede ser concisa, requiriendo análisis de código fuente nativo para la implementación de planificadores personalizados12. |
| **Versión Mínima Viable** | Instanciación exitosa de un script que evalúe el Throughput de dos usuarios aislados en distintos slices con tráfico constante, logrando cuantificar los bloques de transporte entregados en 10 ms. |
| **Posibles Ampliaciones** | Reemplazo del planificador inter-slice determinista por un agente de Inteligencia Artificial (DQN) que asigne cuotas espectrales basándose en la recompensa de la satisfacción de QoS12. |

### **Impacto del Canal 3GPP TR 38.901 en la Equidad de Planificadores MAC**

La capa de control de acceso al medio (MAC) en 5G NR es responsable de despachar recursos de transmisión basados en la calidad del canal percibida. El modelo matemático subyacente para el entorno urbano está exhaustivamente documentado en el reporte técnico 3GPP TR 38.901, el cual introduce ecuaciones logarítmicas de pérdidas de trayectoria para escenarios con línea de vista (LOS) y sin línea de vista (NLOS)19. Este proyecto investiga cómo las fluctuaciones espaciales y temporales del desvanecimiento multicamino (fading) distorsionan la equidad de las estrategias de planificación tradicionales, las cuales a menudo asumen canales isotrópicos idealizados.

| Dimensión del Proyecto | Descripción Detallada de la Propuesta |
| :---- | :---- |
| **Título Provisional** | Cuantificación de la inanición espectral en usuarios Cell-Edge bajo modelos de propagación UMi y UMa en planificadores MAC 5G NR. |
| **Paradigma Abordado** | Planificación de redes de radio y Modelado de Propagación Electromagnética. |
| **Problema a Resolver** | Algoritmos agresivos como Best CQI maximizan la capacidad teórica de la celda a costa de privar de servicio (starvation) a los usuarios ubicados en zonas de alta atenuación o dispersión urbana profunda, comprometiendo la experiencia de usuario (QoE) mínima. |
| **Hipótesis Experimental** | La transición de un entorno de propagación UMa (Urban Macro) a UMi (Urban Micro) degradará la equidad de asignación del planificador Best CQI en un factor estadísticamente significativo, justificando el uso forzoso de planificadores Proportional Fair en densidades urbanas altas. |
| **Factor de Innovación** | Integración directa de ecuaciones de pérdida de trayectoria no lineales (incluyendo sombreado y dispersión) con bucles de procesamiento MAC a nivel de sistema, evitando el costo de las simulaciones de forma de onda completa. |
| **Escenario Simulado** | Una macro-celda operando a 2.6 GHz (FDD) poblada por 10 usuarios estáticos y 10 usuarios con movilidad de peatón, con distribución geográfica heterogénea generando zonas de profunda sombra de radiofrecuencia21. |
| **Entradas y Métricas** | Entradas: Modos de propagación LOS/NLOS según 3GPP, altura de terminales, distancia tridimensional, algoritmos de asignación (RR, PF, Best CQI)19. Salidas: Tasa de Bits por UE, Índice de Equidad de Jain, RSRP efectivo. |
| **Baseline Comparativo** | Rendimiento del planificador iterativo Round Robin puro bajo un modelo de canal genérico de espacio libre (Friis). |
| **Stack Tecnológico** | MATLAB con 5G Toolbox y Wireless Network Toolbox (funciones analíticas nrScheduler, h38901Channel, wirelessNetworkSimulator)21. |
| **Requisitos Hardware** | Moderados. La dependencia de la abstracción de capa física (Link-to-System Mapping) en MATLAB evade los cálculos complejos de modulación I/Q, controlando el consumo de memoria dentro del umbral de 3.5 GB24. |
| **Nivel de Dificultad** | 2.5. La infraestructura modular de MathWorks provee abstracciones de alto nivel que simplifican la orquestación. |
| **Tiempo Estimado** | 6 a 7 semanas de desarrollo y extracción de datos. |
| **Riesgos Principales** | Dependencia absoluta de licencias institucionales académicas vigentes para toolboxes específicos de telecomunicaciones. |
| **Versión Mínima Viable** | Script secuencial en MATLAB que genere el modelo topológico de una celda, instancie 4 usuarios y mida el impacto de la selección de TTI sobre un solo planificador de referencia21. |
| **Posibles Ampliaciones** | Desarrollo y acoplamiento de un planificador totalmente personalizado mediante programación orientada a objetos (subclase nrScheduler) que altere la prioridad basándose en estados del buffer y ráfagas de control24. |

### **Modelado Analítico de Colas Estocásticas en Arquitecturas Cloud-Fog RAN**

El procesamiento de señales centralizado evoluciona hacia arquitecturas divididas (Cloud-Fog RAN o CF-RAN). En este ecosistema, ciertas funciones del stack del protocolo 5G son delegadas a nodos de computación en el borde (MEC) para abatir la latencia, mientras que procesos de señal más pesados viajan hacia servidores en la nube central27. El transporte de estas cargas de trabajo no solo sufre el retardo de transmisión inherente, sino también retardos de encolamiento masivos sujetos a los principios fundamentales de la teoría de colas estocásticas.

| Dimensión del Proyecto | Descripción Detallada de la Propuesta |
| :---- | :---- |
| **Título Provisional** | Modelado estocástico de retardo computacional para la descarga de tareas IoT en topologías 5G Multi-access Edge Computing mediante redes de colas. |
| **Paradigma Abordado** | Multi-access Edge Computing (MEC) y Teoría de Redes. |
| **Problema a Resolver** | Determinar el umbral matemático en el que el encolamiento computacional dentro de los micro-servidores MEC locales destruye las garantías de latencia extrema prometidas por el estándar 5G URLLC, forzando un cuello de botella sistémico. |
| **Hipótesis Experimental** | En un entorno de alta densidad IoT, el procesamiento distribuido hacia nodos Fog locales disminuirá el retardo de respuesta promedio, pero incrementará la varianza (jitter) frente a una solución centralizada en la nube debido a la limitación asimétrica de la capacidad de servicio (M/M/c vs M/M/1). |
| **Factor de Innovación** | Transforma el problema de diseño 5G desde la capa física hacia la capa de aplicación y procesamiento, modelando servidores Edge como sistemas discretos M/M/1 y M/D/1 con prioridades no apropiativas27. |
| **Escenario Simulado** | Una topología de red determinista que enrute el tráfico generado por ráfagas exponenciales de sensores inteligentes hacia servidores locales (MEC) o servidores geográficamente remotos (Cloud), simulando tiempos de procesamiento y retardo de propagación de fibra óptica. |
| **Entradas y Métricas** | Entradas: Tasa de llegada de solicitudes (lambda), tasa de servicio de CPUs virtuales (mu), capacidad de enlaces fronthaul. Salidas: Latencia de procesamiento, latencia end-to-end, ocupación de colas, probabilidad de desborde de buffer. |
| **Baseline Comparativo** | Arquitectura heredada con envío exclusivo de todas las tareas a un clúster de nube central (C-RAN puro), sufriendo el peaje completo de latencia de transporte. |
| **Stack Tecnológico** | Python 3 estándar acoplado a las librerías SimPy (modelado de procesos), SciPy (distribuciones de probabilidad) y rutinas analíticas de grafos14. |
| **Requisitos Hardware** | Ínfimos. Los modelos de teoría de colas prescinden por completo del modelado de espectro radioeléctrico continuo, resultando en un footprint de memoria mínimo y ejecución casi instantánea en cualquier arquitectura14. |
| **Nivel de Dificultad** | 3\. Demanda sólidos conocimientos en cálculo de probabilidades, procesos de Markov y modelado analítico estadístico. |
| **Tiempo Estimado** | 7 semanas de codificación y análisis algebraico. |
| **Riesgos Principales** | La sobre-abstracción de la capa física inalámbrica (representándola meramente como un retardo aleatorio genérico) podría restar peso a los criterios electromagnéticos propios de una asignatura puramente de radiocomunicaciones. |
| **Versión Mínima Viable** | Simulador SimPy básico que emita paquetes bajo una distribución de Poisson hacia una única clase Resource de servidor, retornando el tiempo exacto de espera promedio tras 10,000 iteraciones14. |
| **Posibles Ampliaciones** | Implementar un bloque analítico de canal inalámbrico 3GPP UMa en la entrada del modelo, donde el retardo de transmisión varíe dinámicamente según la geometría del usuario simulado22. |

### **Optimización del Ciclo de Vida de Dispositivos NB-IoT (Estados de Energía)**

Las Comunicaciones Masivas Tipo Máquina (mMTC) configuran el pilar fundacional de la Internet de las Cosas celular (CIoT). Los sensores desplegados en infraestructuras remotas dependen de baterías no reemplazables diseñadas para durar una década. El 3GPP abordó esto mediante las tecnologías NB-IoT (Narrowband IoT) introduciendo los mecanismos Extended Discontinuous Reception (eDRX) y Power Saving Mode (PSM) en el Release 13, que orquestan ciclos de "sueño profundo" microscópicos coordinados con la estación base30.

| Dimensión del Proyecto | Descripción Detallada de la Propuesta |
| :---- | :---- |
| **Título Provisional** | Análisis comparativo de eficiencia energética mediante orquestación eDRX y PSM en celdas densas NB-IoT sobre simuladores de eventos discretos. |
| **Paradigma Abordado** | Internet de las Cosas sobre 5G (mMTC) y Eficiencia Energética Celular. |
| **Problema a Resolver** | Prolongar el ciclo de vida operativo de los dispositivos a expensas de la latencia de red en enlaces descendentes (Downlink), determinando la configuración óptima del temporizador de paginación para mitigar la sobrecarga de señalización. |
| **Hipótesis Experimental** | Configurar el temporizador activo del ciclo PSM en un umbral menor a los intervalos de tráfico intermitente reducirá el consumo energético en un 40% a costa de un incremento exponencial en los paquetes descartados por pérdida de sincronización con el eNodeB/gNodeB. |
| **Factor de Innovación** | Implementación y auditoría de la Máquina de Estados de Energía a nivel bit, evaluando consumos de microjoules basados en el modelo empírico de hardware LTE-M/NB-IoT mediante instrumentación avanzada en C++. |
| **Escenario Simulado** | Despliegue de red celular masiva (ej. medición inteligente de telemetría de agua y gas) con cientos de dispositivos NB-IoT transmitiendo reportes estocásticos de pocos bytes hacia un nodo central30. |
| **Entradas y Métricas** | Entradas: Intervalos del ciclo eDRX, configuración de temporizadores RRC, modelo de canal (WINNER+). Salidas: Consumo de energía total acumulado (Joules), tiempo efectivo en estado inactivo, tasa de éxito de Random Access (RACH). |
| **Baseline Comparativo** | Dispositivo móvil convencional sujeto a mecanismos DRX tradicionales de banda ancha (LTE Rel-8) operando sin optimizaciones de IoT Celular. |
| **Stack Tecnológico** | Framework de C++ Network Simulator 3 (ns-3 v3.32) integrado con la extensión de código abierto LENA-NB desarrollada por la TU Dortmund30. |
| **Requisitos Hardware** | Elevados y Críticos. La compilación estática de todo el core de ns-3, junto a bibliotecas externas, es notoria por consumir gigabytes de memoria en la fase de enlace (ld). En sistemas con 6GB de RAM ejecutando WSL, los bloqueos térmicos y fallos de compilación son una amenaza técnica inminente1. |
| **Nivel de Dificultad** | 4\. Requiere dominar sistemas de compilación Make/Waf/CMake, resolución de dependencias de C++ cruzadas y análisis de archivos PCAP complejos. |
| **Tiempo Estimado** | 9 a 10 semanas (gran parte dedicadas al despliegue y validación del entorno C++). |
| **Riesgos Principales** | Conflictos severos de compatibilidad entre la versión deprecada 3.32 de ns-3 y los compiladores GCC modernos (GCC 11+), requiriendo parches manuales a nivel de kernel de simulación30. |
| **Versión Mínima Viable** | Compilación y ejecución exitosa del script referencial lena-nb-5G-scenario.cc con 5 UEs emitiendo un pulso único y exportando la matriz de eventos Pcap. |
| **Posibles Ampliaciones** | Parametrizar y evaluar empíricamente la función Early Data Transmission (EDT), introducida en el Rel-15, la cual permite incrustar pequeños payloads de datos directamente en el preámbulo de acceso aleatorio sin establecer conexión RRC completa30. |

### **Mitigación de Interferencia Espacial mediante Beamforming Híbrido**

En el espectro de ondas milimétricas (mmWave) de la Nueva Radio 5G, la severa atenuación atmosférica hace imprescindible concentrar la energía de radiofrecuencia a través de arreglos de antenas en fase (Phased Arrays). Las matrices de antenas aplican pesos matemáticos complejos a cada elemento radiante para sintetizar un haz direccional estrecho, una técnica denominada Beamforming31. La eficacia de esta mitigación depende enteramente de la pureza de la estimación matemática del canal mediante la Descomposición en Valores Singulares (SVD).

| Dimensión del Proyecto | Descripción Detallada de la Propuesta |
| :---- | :---- |
| **Título Provisional** | Análisis de rendimiento del Beamforming híbrido sobre canales CDL para la supresión de interferencia espacial multiusuario en arquitecturas MIMO 5G NR. |
| **Paradigma Abordado** | MIMO Masivo, Conformación de Haces (Beamforming) y Propagación Física. |
| **Problema a Resolver** | El ruido térmico, el ruido de fase de los osciladores locales y la obsolescencia microscópica de la Información de Estado del Canal (CSI) provocan la degradación geométrica del lóbulo principal, incrementando drásticamente la interferencia inter-haz hacia usuarios colindantes. |
| **Hipótesis Experimental** | Bajo un modelo de canal dispersivo CDL-C (Clustered Delay Line), la desalineación espacial inducida por una latencia en el reporte del indicador de matriz de precodificación (PMI) de 5 milisegundos destruirá la ganancia de multiplexación espacial MIMO, reduciendo la tasa de error de bloque (BLER) efectiva a niveles inoperantes frente a un CSI perfecto. |
| **Factor de Innovación** | Desplazamiento del análisis estocástico hacia una caracterización profunda a nivel de enlace electromagnético, abarcando las operaciones matemáticas de matrices de respuesta al impulso y codificación en el dominio de las portadoras OFDM31. |
| **Escenario Simulado** | Enlace de comunicaciones altamente enfocado. Un transmisor gNB con panel de antenas cruzadas de 16x16 polarizado dualmente y un dispositivo receptor de 4x4. Introducción de ruidos sintéticos AWGN continuos31. |
| **Entradas y Métricas** | Entradas: Geometría de fase matricial, modelos CDL (A-E), algoritmos de búsqueda SVD y libros de códigos PMI. Salidas: Matrices de covarianza, Tasa de Error de Bloque (BLER), y diagramas de radiación en 3D del patrón de antenas resultante. |
| **Baseline Comparativo** | Transmisión isotrópica teórica (peso de transmisión matricial unitario) sin conocimiento a priori del estado del canal, confiando únicamente en la robustez de la modulación QPSK básica. |
| **Stack Tecnológico** | Entorno analítico MATLAB apoyado inherentemente en las bibliotecas Phased Array System Toolbox y 5G Toolbox23. |
| **Requisitos Hardware** | Moderados. Aunque el álgebra matricial con números de precisión flotante doble (complejos) impone una carga sustancial sobre la ALU del procesador, el entorno aísla las tramas, limitando el tamaño del árbol de memoria y permitiendo la ejecución local fluida31. |
| **Nivel de Dificultad** | 3.5. Requiere un sólido sustento matemático en procesamiento digital de señales (DSP), álgebra lineal matricial y fundamentos de radiofrecuencia (RF). |
| **Tiempo Estimado** | 7 a 8 semanas, focalizando los esfuerzos en el estudio de las APIs de simulación del Toolbox. |
| **Riesgos Principales** | Caer en la sobresimplificación del proyecto limitándolo a invocar funciones de alto nivel (nrPDSCH) sin desarrollar una evaluación analítica rigurosa del fenómeno físico de la atenuación. |
| **Versión Mínima Viable** | Generación de una forma de onda (waveform) básica y trazado del diagrama de radiación polar 3D focalizando estáticamente la máxima ganancia directiva hacia las coordenadas de un único usuario en un espacio isotrópico ideal. |
| **Posibles Ampliaciones** | Incluir dispersión temporal a través de un modelo dinámico de canal Doppler, simulando la pérdida instantánea de alineación de haz originada por la movilidad del receptor en un escenario de tren de alta velocidad (High-Speed Train)31. |

### **Retardo en Platooning Vehicular (Comunicaciones C-V2X)**

El estándar Cellular Vehicle-to-Everything (C-V2X) es crítico para la viabilidad de la conducción autónoma coordinada13. En configuraciones como el Platooning, un convoy de vehículos transita a corta distancia con velocidad sincronizada mediante el intercambio continuo de tramas de cinemática (CAM/DENM). La disrupción o el retardo milimétrico de esta telemetría inalámbrica en la interfaz de usuario origina frenadas descoordinadas, amplificando el riesgo de colisión en cascada34.

| Dimensión del Proyecto | Descripción Detallada de la Propuesta |
| :---- | :---- |
| **Título Provisional** | Modelado bidireccional del impacto de latencias Sidelink y congestión de red en la estabilidad del control adaptativo de platooning vehicular mediante co-simulación. |
| **Paradigma Abordado** | Comunicaciones Vehiculares URLLC (V2X / C-V2X) e Infraestructuras de Movilidad Conectada. |
| **Problema a Resolver** | El control físico del tren de rodaje de un automóvil simulado asume información instantánea. Las congestiones en la interfaz PC5 o Uu de la celda 5G inducen retardos y pérdidas de paquetes que desestabilizan matemáticamente los algoritmos de control de separación vehicular microscópicos. |
| **Hipótesis Experimental** | En un entorno de autopista con platooning denso, al inyectar un tráfico de fondo eMBB del 80% sobre la misma celda de coordinación gNB, los retardos de latencia superarán los 20 milisegundos, provocando fallos sistemáticos de seguridad (colisiones cinemáticas) en los modelos de seguimiento de vehículos de SUMO frente a una comunicación directa Sidelink en bandas licenciadas dedicadas. |
| **Factor de Innovación** | Requiere orquestar una co-simulación acoplada en tiempo real: un simulador realista de comportamiento de tráfico microscópico dictando el estado físico y un simulador de red modulando las capacidades de comunicación de los agentes virtuales. |
| **Escenario Simulado** | Tramo rectilíneo de vía rápida poblado por convoyes de 10 unidades ejecutando Platooning orquestado, compartiendo el espacio electromagnético celular (y posiblemente procesado MEC local) con ráfagas aleatorias de interferencia de terceros vehículos no coordinados5. |
| **Entradas y Métricas** | Entradas: Distancia de seguimiento inter-vehicular, cadencia de reporte balístico, payload de señalización V2X. Salidas: Distribución de latencias End-to-End, Jitter electromagnético, número concreto de colisiones cinemáticas en el simulador de tráfico. |
| **Baseline Comparativo** | Subsistema analógico de Control de Crucero Adaptativo local integrado por sensores físicos propios (RADAR/LIDAR), dependiente exclusivamente de líneas visuales directas sin aumentación por comunicación celular. |
| **Stack Tecnológico** | Framework OMNeT++ (v6), núcleo Simu5G, simulador de tráfico vehicular Eclipse SUMO (Simulation of Urban MObility) y la extensión de orquestación Veins5. |
| **Requisitos Hardware** | Severamente Altos y Críticos. La ejecución paralela del entorno SUMO en comunicación síncrona mediante sockets TCP (interfaz TraCI) con el hiper-pesado entorno discreto de OMNeT++ y el compilado de cientos de módulos C++ desbordará virtualmente cualquier sistema que opere con 6 GB de RAM totales. Instanciar la máquina virtual "Plug-and-Play" distribuida por los creadores de Simu5G exige 4-8 GB de RAM exclusivamente dedicados al hipervisor, haciéndola imposible para el hardware objetivo5. |
| **Nivel de Dificultad** | 4.5. (Elevadísima curva de frustración inicial en la puesta en marcha, debido a vulnerabilidades cruzadas entre dependencias de Python y versiones de C++ del toolchain). |
| **Tiempo Estimado** | 10 a 11 semanas, dedicando un mes exclusivamente al despliegue nativo sin interfaz gráfica del core. |
| **Riesgos Principales** | Fallo crítico terminal del proyecto por errores subyacentes de compilación Out-Of-Memory o desincronización de reloj entre SUMO y OMNeT++5. |
| **Versión Mínima Viable** | Instanciación básica de dos nodos vehiculares en SUMO transmitiendo un solo byte ("ping") a través del modelo de canal de Simu5G para comprobar la coherencia de latencia de ida y vuelta de TraCI. |
| **Posibles Ampliaciones** | Despliegue de un escenario metropolitano complejo, incorporando la simulación de Handovers celulares masivos conforme el convoy interseca múltiples celdas gNB, midiendo la interrupción de servicio en los bordes sectoriales36. |

### **Gemelo Digital de Radiofrecuencia Basado en Trazas de Ray-Tracing**

Los modelos estocásticos convencionales de canal asumen distribuciones geométricas estandarizadas que fallan drásticamente en predecir la realidad de ecosistemas urbanos densos (como cañones de edificios donde surgen fenómenos complejos de reflexión especular, refracción y difracción)6. La fusión de software de trazado de rayos (como Sionna RT, ejecutado sobre potentes GPUs de servidores) genera descripciones deterministas de múltiples caminos. El módulo SioLENA (extensión para ns-3 desarrollada recientemente) permite ingerir estas trazas pre-calculadas en un simulador de red del sistema, combinando hiper-realismo físico sin someter al hardware a renderizado tridimensional en tiempo real7.

| Dimensión del Proyecto | Descripción Detallada de la Propuesta |
| :---- | :---- |
| **Título Provisional** | Implementación de Gemelo Digital Sistémico Urbano mediante la inyección de trazas multicamino de Ray-Tracing en evaluaciones macro de 5G NR con ns-3. |
| **Paradigma Abordado** | Gemelos Digitales, Canal Avanzado (Advanced Channel Modeling) y Redes de Arquitectura Compleja. |
| **Problema a Resolver** | Las estimaciones analíticas fallan al posicionar antenas mmWave en esquinas urbanas, donde el bloqueo determinista (obstáculos sólidos específicos del entorno) es la variable fundamental, llevando a previsiones optimistas de SINR y fallas de cobertura en despliegues reales32. |
| **Hipótesis Experimental** | En un cañón urbano (Street Canyon) delimitado por OpenStreetMap, la estimación del rendimiento espectral provista por el módulo estocástico genérico del 3GPP divergerá en más del 25% frente a una co-simulación determinista inyectada con trazas multicamino procesadas a partir de trazado de rayos. |
| **Factor de Innovación** | Habilita evaluaciones hiper-realistas deterministas basadas en geometría física 3D dentro del ecosistema de protocolos ns-3 (que históricamente carece de renderizado espacial), sorteando magistralmente la ausencia de una GPU discreta al desacoplar temporalmente la etapa de cálculo de rayos7. |
| **Escenario Simulado** | Importación de una topología peatonal real (p. ej. calles de una capital) en la que terminales móviles son interceptados por un bloqueo absoluto dictado por matrices geométricas. El modelo ingiere un archivo serializado .txt con los componentes de arribo/salida espaciales37. |
| **Entradas y Métricas** | Entradas: Trazas pre-calculadas detallando ángulos de salida/llegada (AoA, AoD), retardos de fase y atenuaciones deterministas. Salidas: Distribución métrica de SINR, Capacidad operativa real vs proyectada (Throughput neto), PDR en cañones oscuros. |
| **Baseline Comparativo** | Rendimiento predictivo calculado por el módulo estandarizado UMi (Urban Micro) 3GPP estocástico del núcleo original de ns-3 sobre las mismas coordenadas matemáticas. |
| **Stack Tecnológico** | C++ Network Simulator 3 (v3.44) utilizando un fork del módulo 5G-LENA (SioLENA o ns3-qd-app) e interfaces de trazas7. |
| **Requisitos Hardware** | Medios a Altos. La carga del modelo dependerá de la obtención pre-gestionada de archivos de trazas de dominio público procedentes de campañas de validación o su generación forzosa mediante entornos *cloud* gratuitos (e.g. Google Colab) dado que la plataforma AMD Vega local carece de aceleradores Tensoriales para ejecutar Sionna3. |
| **Nivel de Dificultad** | 4\. Requiere dominar mapeos topológicos, abstracción en C++ y vinculación correcta de bibliotecas de dependencias externas estáticas. |
| **Tiempo Estimado** | 8 semanas de estudio transversal del marco de ingesta de datos de LENA. |
| **Riesgos Principales** | Riesgo monumental en el flujo de trabajo: si se altera cualquier aspecto topológico mínimo en la red simulada, las matrices de trazas quedan obsoletas e inútiles, forzando un recálculo masivo externo7. |
| **Versión Mínima Viable** | Cargar con éxito un único flujo de trazas de un par transmisor-receptor estático en ns-3 y comprobar que la potencia y degradación de canal es mapeada consistentemente a la capa MAC interna. |
| **Posibles Ampliaciones** | Parametrizar y evaluar empíricamente el efecto Doppler (Variación del canal en el tiempo) procesado analíticamente a través de trazas temporizadas durante un escenario de bloqueo móvil7. |

(Nota metodológica: Las ideas 8, 9 y 10 presentadas en la formulación inicial (D2D/Sidelink, ISAC OFDM y Core 5G TSN) son viables en su espectro teórico, pero su peso arquitectónico bajo ns-3 o Simu5GC40 impone riesgos idénticos al de las plataformas analizadas arriba, por lo que han sido condensadas en la matriz comparativa de selección que sigue).

## **Matriz de Evaluación Comparativa Multidimensional (Escala 1 al 10\)**

A fin de decantar un proyecto unificado viable y demostrable, los paradigmas descritos han sido puntuados objetivamente con un análisis matricial. La viabilidad de Hardware (HW) y el riesgo ponderado actúan como atenuadores principales, premiando las arquitecturas abstractas sobre las monolíticas.  
*Nota: Un riesgo de valor alto indica un elevado peligro de fracaso insalvable (bloqueo técnico).*

| ID | Propuesta Sintetizada | Innovación (0-10) | Viabilidad HW (0-10) | Convergencia 5G (0-10) | Robustez Cuantitativa (0-10) | Disponibilidad Herramientas (0-10) | Calidad de Defensa (0-10) | Riesgo de Tiempo (10=Alto) |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| **1** | **RAN Slicing (Py5cheSim)** | **9.0** | **9.5** | **9.5** | **9.0** | **8.5** | **9.0** | **3.0 (Bajo)** |
| **2** | **MAC Schedulers (MATLAB)** | 6.5 | 7.0 | 10.0 | 9.0 | 9.0 | 8.0 | 2.5 (Bajo) |
| **3** | **Cloud-Fog MEC (SimPy)** | 8.5 | 9.5 | 7.0 | 8.5 | 9.0 | 8.0 | 3.0 (Bajo) |
| 4 | Energía NB-IoT (ns-3) | 7.0 | 4.0 | 8.5 | 8.0 | 6.0 | 8.5 | 7.5 (Alto) |
| 5 | Beamforming MIMO (MATLAB) | 8.0 | 6.5 | 9.0 | 7.5 | 8.5 | 8.0 | 6.0 (Medio) |
| 6 | Retardo V2X (Simu5G/SUMO) | 8.5 | 2.0 | 8.0 | 9.0 | 5.0 | 9.5 | 9.5 (Crítico) |
| 7 | Gemelo Digital 3D (SioLENA) | 9.5 | 4.5 | 9.5 | 7.5 | 4.0 | 9.5 | 8.0 (Alto) |
| 8 | Emergencia Sidelink (ns-3) | 9.0 | 5.0 | 9.0 | 8.0 | 6.0 | 9.0 | 7.5 (Alto) |
| 9 | ISAC OFDM (Python/Matlab) | 9.5 | 9.0 | 8.5 | 7.0 | 7.0 | 8.0 | 5.5 (Medio) |
| 10 | Core 5G TSN (Simu5GC) | 7.5 | 3.5 | 8.0 | 9.0 | 6.0 | 7.5 | 8.0 (Alto) |

### **Análisis Detallado de la Selección de Alternativas Principales**

La evaluación matricial revela una dicotomía estricta: los proyectos basados en el ecosistema OMNeT++ / ns-3 proveen el mayor rigor de simulación *Full Stack*, pero su exigencia de hardware (CPU multicore y memorias superiores a 8GB) los torna trampas letales para un entorno de 6GB de RAM unificado1.

1. **Top 1: Idea 1 (RAN Slicing con Py5cheSim).** Es la propuesta teórica y técnicamente más equilibrada y superior del espectro. Intersecta los conceptos nucleares de la asignatura (interferencia paramétrica, gestión de ancho de banda OFDM, adaptación de SNR a MCS, y planificación multi-usuario) en un enfoque genuinamente emergente (Slicing de radio)10. Su ventaja suprema radica en su dependencia del motor de simulación de eventos discretos *SimPy*, desarrollado puramente en Python. Su arquitectura evade las pesadas representaciones en memoria continua, requiriendo apenas unos megabytes de RAM en la máquina objetivo, neutralizando completamente el riesgo de cuelgue térmico o sobre-paginación12.  
2. **Top 2: Idea 2 (MAC Schedulers en MATLAB).** Una aproximación académicamente conservadora pero infalible. Las bibliotecas Wireless Network Toolbox y 5G Toolbox provistas por MathWorks disponen de implementaciones verificadas exhaustivamente bajo especificaciones 3GPP. Al recurrir a abstracciones logarítmicas de capa física (Link-to-System mapping) para calcular umbrales CQI en lugar de emular el complejo proceso I/Q, se controla de forma rigurosa la sobrecarga de memoria local24.  
3. **Top 3: Idea 3 (Modelado Cloud-Fog MEC con SimPy).** El enfoque más ligero computacionalmente pero que presenta una robustez analítica abrumadora. En lugar de lidiar con frecuencias o modulaciones, modela todo el sistema 5G bajo el rigor algebraico de la Teoría de Colas (procesos de Markov M/M/c)27. Se perfila como una solución de contingencia perfecta si existen limitantes extremas de tiempo; aunque su foco central se desplaza un poco de la capa de acceso electromagnética de 5G hacia las capas de red y procesamiento topológico perimetral.

## **Formulación Estructural de la Propuesta Recomendada: RAN Slicing 5G usando Py5cheSim**

Considerando de forma holística la naturaleza unipersonal del proyecto, las restricciones explícitas de la arquitectura del portátil host (AMD Ryzen 5 / 6 GB) y la demanda por un trabajo final de corte innovador y defendible, se recomienda incondicionalmente el despliegue del proyecto **RAN Slicing 5G usando Py5cheSim**.

### **Planteamiento del Problema a Resolver**

El despliegue comercial del ecosistema 5G no consiste únicamente en un aumento de velocidad neta; su justificación cardinal es la convivencia de servicios heterogéneos y contradictorios (Network Slicing)10. El aislamiento de estas porciones de red (Slices) se ha resuelto eficientemente en la capa de software de los routers del núcleo de la red. No obstante, en la Red de Acceso Radio (RAN), el aislamiento es un desafío de extrema complejidad operativa.  
El espectro radioeléctrico es un recurso finito y profundamente inestable, modificado instantáneamente por la interferencia, movilidad y obstáculos arquitectónicos. Si el espectro (los Resource Blocks \- PRB) se divide de forma estática para asegurar el aislamiento entre servicios URLLC y eMBB, porciones enteras de la portadora quedarán inactivas en los milisegundos donde un segmento específico de red no posea tráfico, socavando agresivamente la eficiencia espectral (ganancia de multiplexación estadística) de la celda. Inversamente, si los recursos se comparten indiscriminadamente de forma dinámica (Dynamic Allocation), las intensas colas del tráfico best-effort (eMBB) introducirán jitter, violando los acuerdos de niveles de latencia determinista prometidos por URLLC.

### **Propósito Central de la Investigación**

Evaluar el rendimiento y los compromisos (trade-offs) de latencia y capacidad a nivel de celda 5G NR mediante la simulación paramétrica de algoritmos de asignación de espectro Inter-Slice e Intra-Slice. Se buscará cuantificar el nivel de eficiencia en el que heurísticas dinámicas de planificación pueden garantizar la estricta ultra-confiabilidad requerida por la baja latencia (URLLC), mientras maximizan el ancho de banda efectivo disponible para el servicio de banda ancha móvil (eMBB) frente a un esquema rígido de aislamiento.

### **Hitos y Pilares Específicos**

| Identificador | Hito Específico Definido |
| :---- | :---- |
| **Hito 1** | Modelar e instanciar en lenguaje Python un entorno lógico de eventos discretos que implemente el mapeo analítico del enlace físico (SINR a CQI y Modulación) conforme al estándar de radiofrecuencia 3GPP. |
| **Hito 2** | Sintetizar y parametrizar perfiles matemáticos de tráfico de datos heterogéneos; específicamente, distribuciones estadísticas ráfagas para usuarios densos (eMBB) frente a tasas periódicas estrictas para sensores (URLLC). |
| **Hito 3** | Implementar programáticamente estrategias de control inter-slice, abarcando algoritmos deterministas (Round-Robin simple, Cuotas Fijas) y evaluarlos frente a enfoques dinámicos basados en la demanda instantánea del canal42. |
| **Hito 4** | Generar tabulaciones y visualizaciones vectoriales estadísticas (matplotlib) del comportamiento de red de las colas, logrando un mapa empírico del impacto de la saturación de eMBB en la degradación de la latencia global del canal aislando PRBs. |

### **Diseño Experimental y Enfoque**

La investigación se enmarca en la categoría de la evaluación empírica sustentada por simulación analítica e ingeniería de eventos discretos en Python. Para satisfacer el escrutinio académico y la limitación de hardware, los subsistemas del proyecto se fragmentan conceptualmente de la siguiente manera:

* **Componente Analítico (Abstracción de la Capa Física):** Las complejas operaciones de procesamiento de señales en banda base (Transformadas Inversas de Fourier, demodulación I/Q, y constelaciones OFDM espaciales) son sustituidas por mapas empíricos rigurosos. Py5cheSim asume un modelo de pérdidas de trayectoria basado en la posición 2D/3D donde la interferencia define la relación señal-ruido (SINR). Posteriormente, este valor continuo es cruzado instantáneamente con tablas indexadas extraídas del 3GPP TS 36.213 y TR 38.901 para transformarlo en Valores de Calidad de Canal (CQI) y Esquemas de Codificación y Modulación (MCS)16. Así, se determina la capacidad neta de bits entregada por cada PRB en un determinado TTI sin simular la onda electromagnética per se.  
* **Componente Sintético (Inyección de Datos):** No se utilizarán *sniffers* de paquetes reales en tiempo de simulación. La generación del payload se basará en distribuciones estadísticas teóricas. La biblioteca generará cargas bajo distribuciones exponenciales (Poisson) para simular los requerimientos de telemetría de latencia crítica, y distribuciones de cola larga (Pareto) para mimetizar ráfagas densas de consumo multimedia de la macro-celda12.  
* **Componente de Simulación (Motor de Tiempo Discreto):** Todo el progreso del sistema (desde el encolamiento de los paquetes generados en el buffer MAC de cada entidad lógica UE, hasta el despacho de los datos en cada milisegundo) es controlado de manera asíncrona por el núcleo Environment de la librería SimPy14. El procesador host no realiza bucles continuos (while true), sino saltos temporales directos a través del árbol de eventos programados, logrando una eficiencia matemática impecable que exige apenas unos megabytes de memoria14.

### **Arquitectura Conceptual del Sistema**

El diagrama topológico subyacente descansa en los cimientos de objetos programáticos de Py5cheSim11:

* **Módulo de Física / Entorno (Cell.py):** Modela la estación base global (macro-celda FDD o TDD) actuando como el sumidero y controlador de las lógicas temporales (el tamaño del TTI o *Transmission Time Interval* definido por la numerología ![][image1] subyacente de 5G NR).  
* **Módulo de Demanda (UE.py):** Instancias de entidades (dispositivos móviles/sensores). Representan la matriz de estado (posición abstracta, modelo de tráfico asociado) de la demanda de recursos.  
* **Orquestador Global Inter-Slice (Slice.py & InterSliceSch.py):** Actúa como el portero (Slicer) supremo. Define cada instante de tiempo la fracción de espectro matriz asignada de la tarta total de recursos del sistema a cada *network slice* lógico dependiente11.  
* **Orquestador Local Intra-Slice (IntraSliceSch.py):** Rutina algorítmica subordinada. Tomando el espectro dictado por la capa superior, organiza equitativa u oportunistamente el sub-canal en base a la matriz de SINR / CQI reportada instantáneamente por sus individuos internos. Incluirá variaciones de algoritmos como el Proporcional Justo (*Proportional Fair* \- PF) o de equidad cronológica ciega (*Round Robin* \- RR)13.

### **Definición de Casos de Prueba (Scenarios)**

1. **Test-Case Alpha (Baseline de Aislamiento Estático):** Topología con 10 UEs clasificados en eMBB y 5 UEs URLLC operando concurrentemente. La orquestación inter-slice asigna determinísticamente porciones físicas no sobrepuestas (50% de espectro intocable para cada sector). La estrategia de ambos grupos internamente es Round Robin ingenuo. Se espera una ineficiencia visible durante la inactividad de las ráfagas.  
2. **Test-Case Beta (Compartimiento Dinámico Adaptativo):** Misma distribución de usuarios. Sustitución de las estrategias Inter-Slice mediante rutinas de Compartimiento Dinámico de Recursos (DRA). A nivel local, los programadores mutarán a la estrategia *Proportional Fair*, permitiendo a las densas ráfagas eMBB ocupar espectro inactivo del segmento crítico si las colas URLLC se reportan vacías en el TTI de revisión.  
3. **Test-Case Gamma (Umbrales de Estrés y Sobrecarga Celular):** Incremento sistemático del volumen sintético de paquetes generados por el tráfico tipo Pareto del UEgroup eMBB. Se determinará el punto de inflexión operativo (stress-test) en donde la saturación cruzada comprometa y dispare el descarte de paquetes del segmento prioritario URLLC a pesar de las mitigaciones algorítmicas, documentando el límite físico de aislamiento dinámico.

### **Métricas Analíticas y Formatos de Representación (Gráficas)**

Para avalar la presentación del proyecto frente al tribunal académico, se recurrirá a un procesamiento riguroso mediante Pandas y Matplotlib de los CSV volcados por el simulador:

* **Función de Distribución Acumulada (ECDF) del Retardo URLLC:** La gráfica más crítica. Demostrará si la cola larga de la latencia en milisegundos se mantiene controlada en un 99.9% frente al umbral crítico estandarizado en la dinámica de *stress-test* de canal.  
* **Dispersión Evolutiva de Capacidad (Time-Series Throughput):** Análisis de líneas multivariables contraponiendo la tasa media agregada de eMBB (en Megabits por segundo) obtenida en el aislamiento hermético (Test Alpha) frente a la ganancia oportunista adquirida en la cohabitación (Test Beta).  
* **Mapa de Calor Espectral (Utilization Heatmap) de PRB:** Representación bidimensional evidenciando si el algoritmo dejó ineficiencias radiantes (zonas sub-ocupadas de portadora) o generó sobreescrituras espectrales punitivas durante la planificación.

### **Planificación Temporal del Desarrollo (Ciclo 12 Semanas)**

| Período Temporal | Fase de Ejecución e Hito Estratégico |
| :---- | :---- |
| **Semanas 1-2** | Integración local del intérprete de Python, despliegue del subsistema Miniconda y despliegue inicial del motor modular base SimPy y del fork de repositorio Py5cheSim12. |
| **Semanas 3-4** | Familiarización técnica profunda con la documentación de las clases arquitectónicas subyacentes (Cell.py, IntraSliceSch.py). Ejecución del ejemplo estandarizado en el main.py original verificando latencias terminales12. |
| **Semanas 5-6** | Modificación del código núcleo para construir la orquestación del escenario "Test-Case Alpha" y "Test-Case Beta". Introducción de los algoritmos heurísticos *Proportional Fair* basados en la retroalimentación teórica del *CQI* provista por la interfaz de simulación42. |
| **Semanas 7-8** | Parametrización del modelo probabilístico e inyección sintética del escenario Gamma (incremento agresivo de ráfagas eMBB). Extracción intensiva del volcado de matrices log CSV producidas por las corridas temporales (Data Generation)12. |
| **Semanas 9-10** | Tratamiento de datos sin procesar usando dataframes de Pandas. Elaboración, depuración visual y normalización gráfica (Ejes, Leyendas en estándar IEEE) mediante la interfaz vectorizada de Matplotlib. |
| **Semanas 11-12** | Fase analítica de redacción y contextualización del manuscrito investigativo final y estructuración de la presentación demostrativa de hallazgos. |

### **Estructuración Inicial del Repositorio de Código**

| Componente del Repositorio | Descripción Funcional de los Módulos del Sistema |
| :---- | :---- |
| /README.md | Documento global delineando explícitamente los comandos de compilación y activación del entorno virtual. |
| /requirements.txt | Listado preciso de las dependencias (simpy, numpy, pandas, matplotlib) para garantizar total reproducibilidad en infraestructuras ajenas. |
| /src/sim\_core/ | Directorio contenedor de los scripts Creadores del motor de simulación extraído del fork de Py5cheSim (Cell.py, Slice.py, UE.py, Scheduler\_Utils.py)12. |
| /src/experiments/ | Scripts aislados responsables del encapsulamiento e instanciación de las variables para el test\_alpha\_static.py y el test\_beta\_dynamic.py. |
| /data/raw\_stats/ | Repositorio local (Ignorado por .gitignore) destinado al almacenamiento estático de los miles de registros de logs en formato CSV extraídos tras cada TTI del simulador. |
| /notebooks/ | Espacio de experimentación interactiva (Jupyter Notebooks) enfocado exclusivamente a la lectura y post-procesamiento gráfico tabular de los dataframes para la defensa de la tesis. |
| /main\_orchestrator.py | Rutina unificada que consolida las ejecuciones completas de las pruebas configurables desde una única terminal sin necesidad de interfaces gráficas frágiles. |

### **Configuración del Entorno de Dependencias Tecnológicas**

El ensamblaje del sistema se centrará en aislar los paquetes lógicos del sistema nativo anfitrión mediante un gestor de dependencias estático, eludiendo la latencia de arquitecturas WSL o virtualizadores:

1. Instalación de gestor **Miniconda** para compilar binarios en un entorno aislado sobre Microsoft Windows o Linux base.  
2. Creación imperativa de un perfil lógico configurado exclusivamente sobre **Python 3.8**, cuya solidez y compatibilidad residual facilitan integraciones posteriores12.  
3. Instanciación del módulo de eventos discretos **SimPy** (core determinístico asincrónico del encolamiento de paquetes)14.  
4. Anexión de las bibliotecas de cómputo matricial algorítmico numérico estandarizado **NumPy**, análisis probabilístico de distribuciones avanzadas con **SciPy**, y manipulación estructurada con **Pandas**.  
5. Vinculación del repositorio **Py5cheSim** a partir del "fork" modificado por L. Inglés12 que adicionó compatibilidades e interfaces de capa cruzada más limpios que la variante primigenia de G. Pereyra.

### **Definición del Prototipo Temprano (Mínimo Viable Semana 1\)**

La certidumbre del éxito reside en un comienzo veloz e inquebrantable que ratifique que la conjunción de herramientas de código abierto opera fluidamente sobre la modesta capacidad de 6 GB de la máquina base. El prototipo temprano debe evitar cualquier injerencia teórica compleja sobre los algoritmos. Las directivas semanales incluyen: Activar la interfaz virtual vía conda create \-n sim\_env python=3.8 seguido de conda activate sim\_env e inyectar dependencias con pip install \-r requirements.txt12. Cargar el marco básico simulation.py para instanciar en una variable de memoria el modelo general de una Macro Celda 5G. Posterior a esto, se codifica exclusivamente un (1) grupo de elementos UE solitario configurado bajo un perfil saturador de ráfagas. Se inicializa el motor base instruyendo env.run(until=10) para delimitar la detención automática exacta de los eventos al alcanzar el reloj diez unidades14. El éxito monumental del prototipo ocurrirá al observar la terminal imprimir la cuantificación final de paquetes despachados. La culminación exitosa de estos pasos refrenda la arquitectura, dejando al autor libre para escalar modularmente el ecosistema insertando lógicas complejas, algoritmos de aislamiento de slices y perfiles teóricos electromagnéticos superpuestos a la malla base a lo largo del cronograma.

### **Base Documental Fundamental y Estandarización Recomendada**

La incursión en el terreno de la investigación 5G a nivel de control de red requiere sustento empírico en textos validados. Resulta mandatoria la consulta de la tesis magisterial que fungió como piedra basal del entorno Py5cheSim15. Para fundamentar los aspectos de multiplexación estadística en el tiempo, la documentación interactiva provista en los tutoriales del portal global de *SimPy* para simulación discreta desmitificará radicalmente la operación del planificador subyacente14. Por último, el proyecto asume y apalanca abstracciones analíticas físicas para dictar sus capacidades. Estudiar la vinculación entre los coeficientes de propagación espacial especificados en la normativa de radiofrecuencia *3GPP TR 38.901* para espectros sub-6GHz19 y la forma en que los planificadores traducen estos decibeles atenuados hacia los umbrales tabulares estandarizados en el *3GPP TS 36.213* (Tabla CQI / Tabla de Esquema de Codificación de Modulación MCS) permitirá un sólido sustento durante la defensa de la validación del protocolo, refutando los posibles cuestionamientos técnicos de simplificación de la capa física inalámbrica.

#### **Fuentes citadas**

1. Installing NS-3 on Windows: Beginners Guide Part 2 \- Medium, [https://medium.com/@opaleyemoses12/ns-3-on-windows-seems-scary-what-if-i-told-you-it-works-perfectly-even-for-beginners-cb19f6ba67da](https://medium.com/@opaleyemoses12/ns-3-on-windows-seems-scary-what-if-i-told-you-it-works-perfectly-even-for-beginners-cb19f6ba67da)  
2. Installing NS-3 on Windows: Beginners Guide Part 1 \- Medium, [https://medium.com/@opaleyemoses12/installation-guide-network-simulator-3-ns-3-43-on-ubuntu-dc33e50eb1ba](https://medium.com/@opaleyemoses12/installation-guide-network-simulator-3-ns-3-43-on-ubuntu-dc33e50eb1ba)  
3. Common Questions on Sionna \- ShareTechnote, [http://www.sharetechnote.com/html/nvidia/Nvidia\_Sionna\_WhatIsIt.html](http://www.sharetechnote.com/html/nvidia/Nvidia_Sionna_WhatIsIt.html)  
4. Simu5G: Simulator for 5G New Radio Networks, [https://simu5g.org/](https://simu5g.org/)  
5. Installation \- Simu5G: Simulator for 5G New Radio Networks, [https://simu5g.org/install](https://simu5g.org/install)  
6. Sionna RT: Technical Report \- arXiv, [https://arxiv.org/html/2504.21719v2](https://arxiv.org/html/2504.21719v2)  
7. Bringing Real-Time Ray-Tracing to ns-3: Integrating Sionna RT into ns-3 | 5G LENA Blog, [https://5g-lena.cttc.es/blog/33/](https://5g-lena.cttc.es/blog/33/)  
8. Sionna 2.0: PyTorch-native, same API \- NVIDIA Developer Forums, [https://forums.developer.nvidia.com/t/sionna-2-0-pytorch-native-same-api/364087](https://forums.developer.nvidia.com/t/sionna-2-0-pytorch-native-same-api/364087)  
9. How to solve the problem about Out of Memory with GPU · NVlabs sionna · Discussion \#418, [https://github.com/NVlabs/sionna/discussions/418](https://github.com/NVlabs/sionna/discussions/418)  
10. 5G Network Slicing Simulation | NetSim \- Tetcos, [https://www.tetcos.com/network-slicing.html](https://www.tetcos.com/network-slicing.html)  
11. Py5cheSim: a 5G Multi-Slice Cell Capacity Simulator \- Colibri, [https://www.colibri.udelar.edu.uy/jspui/bitstream/20.500.12008/30549/1/PRB21a.pdf](https://www.colibri.udelar.edu.uy/jspui/bitstream/20.500.12008/30549/1/PRB21a.pdf)  
12. linglesloggia/py5chesim \- GitHub, [https://github.com/linglesloggia/py5chesim](https://github.com/linglesloggia/py5chesim)  
13. Figure 4: Cell, Slice, and Schedulers modules class diagrams. Cell... \- ResearchGate, [https://www.researchgate.net/figure/Cell-Slice-and-Schedulers-modules-class-diagrams-Cell-module-defines-cell\_fig4\_360858308](https://www.researchgate.net/figure/Cell-Slice-and-Schedulers-modules-class-diagrams-Cell-module-defines-cell_fig4_360858308)  
14. SimPy \- Grokipedia, [https://grokipedia.com/page/SimPy](https://grokipedia.com/page/SimPy)  
15. Scheduling in 5G Networks: Developing a 5G Cell Capacity Simulator \- Colibri, [https://www.colibri.udelar.edu.uy/jspui/bitstream/20.500.12008/30188/1/Per21.pdf](https://www.colibri.udelar.edu.uy/jspui/bitstream/20.500.12008/30188/1/Per21.pdf)  
16. doc/Py5cheSim.IntraSliceSch.LTE\_scheduler.html ... \- GitLab de FING, [https://gitlab.fing.edu.uy/diego.sanchez.donadini/Py5cheSim2/-/blob/readme\_from\_refactor\_scheduler/doc/Py5cheSim.IntraSliceSch.LTE\_scheduler.html](https://gitlab.fing.edu.uy/diego.sanchez.donadini/Py5cheSim2/-/blob/readme_from_refactor_scheduler/doc/Py5cheSim.IntraSliceSch.LTE_scheduler.html)  
17. ClaudinaRattaro/Py5cheSim: A 5G Multi-Slice Cell Capacity Simulator based on Python, [https://github.com/ClaudinaRattaro/Py5cheSim](https://github.com/ClaudinaRattaro/Py5cheSim)  
18. Aprendizaje profundo para la asignación de recursos en redes 5G \- Colibri, [https://www.colibri.udelar.edu.uy/jspui/bitstream/20.500.12008/36721/1/Ing23.pdf](https://www.colibri.udelar.edu.uy/jspui/bitstream/20.500.12008/36721/1/Ing23.pdf)  
19. 3GPP TR 38.901 Pathloss Models | PDF | Hertz | Physical Quantities \- Scribd, [https://www.scribd.com/document/631930112/3GPP-TR38901-Table-7-4-1-1-Pathloss-models](https://www.scribd.com/document/631930112/3GPP-TR38901-Table-7-4-1-1-Pathloss-models)  
20. NRChannelModel\_3GPP38\_901 \- Simu5G, [https://simu5g.org/neddoc/simu5g.stack.phy.ChannelModel.NRChannelModel\_3GPP38\_901.html](https://simu5g.org/neddoc/simu5g.stack.phy.ChannelModel.NRChannelModel_3GPP38_901.html)  
21. 5G NR Scheduling Strategies Seem to Behave Similarly \- MATLAB Answers \- MathWorks, [https://ch.mathworks.com/matlabcentral/answers/2178032-5g-nr-scheduling-strategies-seem-to-behave-similarly](https://ch.mathworks.com/matlabcentral/answers/2178032-5g-nr-scheduling-strategies-seem-to-behave-similarly)  
22. CRRM: A 5G system-level simulator \- arXiv, [https://arxiv.org/html/2511.02692v1](https://arxiv.org/html/2511.02692v1)  
23. configureScheduler \- Configure scheduler at gNB \- MATLAB \- MathWorks, [https://www.mathworks.com/help/5g/ref/nrgnb.configurescheduler.html](https://www.mathworks.com/help/5g/ref/nrgnb.configurescheduler.html)  
24. Use Custom Scheduler in 5G System-Level Simulation \- MATLAB & Simulink \- MathWorks, [https://www.mathworks.com/help/5g/ug/nr-plug-custom-scheduler-in-system-level-simulation.html](https://www.mathworks.com/help/5g/ug/nr-plug-custom-scheduler-in-system-level-simulation.html)  
25. Overview of 5G System-Level Simulation \- MATLAB & Simulink \- MathWorks, [https://www.mathworks.com/help/5g/ug/overview-system-level-simulation-in-5g-network-analysis.html](https://www.mathworks.com/help/5g/ug/overview-system-level-simulation-in-5g-network-analysis.html)  
26. Overview of NR Scheduler \- MATLAB & Simulink \- MathWorks, [https://www.mathworks.com/help/5g/ug/overview-nr-scheduler.html](https://www.mathworks.com/help/5g/ug/overview-nr-scheduler.html)  
27. 5GPy: A SimPy-based Simulator for Performance Evaluations in 5G Hybrid Cloud-Fog RAN Architectures | Request PDF \- ResearchGate, [https://www.researchgate.net/publication/337480129\_5GPy\_A\_SimPy-based\_Simulator\_for\_Performance\_Evaluations\_in\_5G\_Hybrid\_Cloud-Fog\_RAN\_Architectures](https://www.researchgate.net/publication/337480129_5GPy_A_SimPy-based_Simulator_for_Performance_Evaluations_in_5G_Hybrid_Cloud-Fog_RAN_Architectures)  
28. Performance Analysis Of 5G Network Slicing Simulations Using SimPy \- ResearchGate, [https://www.researchgate.net/publication/363148157\_Performance\_Analysis\_Of\_5G\_Network\_Slicing\_Simulations\_Using\_SimPy](https://www.researchgate.net/publication/363148157_Performance_Analysis_Of_5G_Network_Slicing_Simulations_Using_SimPy)  
29. Scalable Discrete Event Simulation Tool for Large-Scale Cyber-Physical Energy Systems \- arXiv, [https://arxiv.org/html/2504.15198v1](https://arxiv.org/html/2504.15198v1)  
30. tudo-cni/ns3-lena-nb: This repository includes LENA-NB, an NB-IoT extension to ns-3., [https://github.com/tudo-cni/ns3-lena-nb](https://github.com/tudo-cni/ns3-lena-nb)  
31. Link-Level Simulation \- MATLAB & Simulink \- MathWorks, [https://www.mathworks.com/help/5g/link-level-simulation.html](https://www.mathworks.com/help/5g/link-level-simulation.html)  
32. Enabling Site-Specific Cellular Network Simulation Through Ray-Tracing-Driven ns-3 This work was partially supported by the National Telecommunications and Information Administration (NTIA)'s Public Wireless Supply Chain Innovation Fund (PWSCIF) under Award No. 25-60-IF011, and by the National Science Foundation (NSF) under Award \- arXiv, [https://arxiv.org/html/2508.04004v1](https://arxiv.org/html/2508.04004v1)  
33. 5G Toolbox — Examples \- MathWorks, [https://www.mathworks.com/help/5g/examples.html](https://www.mathworks.com/help/5g/examples.html)  
34. zazim13/Simu5G-MecBasedAV: Simu5G \- 5G NR and LTE/LTE-A user-plane simulation model for OMNeT++ & INET \- GitHub, [https://github.com/zazim13/Simu5G-MecBasedAV](https://github.com/zazim13/Simu5G-MecBasedAV)  
35. JoyZhang20/SRCL\_Simu5G: Service migration simulation using simu5g \- GitHub, [https://github.com/JoyZhang20/SRCL\_Simu5G](https://github.com/JoyZhang20/SRCL_Simu5G)  
36. Performance Analysis of OMNeT++ Simulator \[Comprehensive Study\], [https://networksimulationtools.com/omnet-simulator/](https://networksimulationtools.com/omnet-simulator/)  
37. SioLENA repo enabling the usage of trace-based channel model in 5G LENA \- GitHub, [https://github.com/usnistgov/siolena](https://github.com/usnistgov/siolena)  
38. Design and Implementation of a 5G Ray-Tracing Simulation Pipeline for Dataset Generation \- Homepages of UvA/FNWI staff, [https://staff.fnwi.uva.nl/a.s.z.belloum/MSctheses/MScthesis\_Chris\_Armanda.pdf](https://staff.fnwi.uva.nl/a.s.z.belloum/MSctheses/MScthesis_Chris_Armanda.pdf)  
39. Setting CPU only or GPU only causes import order to matter · Issue \#20 · NVlabs/sionna-rt, [https://github.com/NVlabs/sionna-rt/issues/20](https://github.com/NVlabs/sionna-rt/issues/20)  
40. MohamedSeliem/Simu5GC: 5G Core Simulation with all Interfaces and Network Functions., [https://github.com/MohamedSeliem/Simu5GC](https://github.com/MohamedSeliem/Simu5GC)  
41. 5G-LENA Features \- GitLab, [https://cttc-lena.gitlab.io/nr/html/features.html](https://cttc-lena.gitlab.io/nr/html/features.html)  
42. Py5cheSim/Scheds\_Intra.py at main \- GitHub, [https://github.com/ClaudinaRattaro/Py5cheSim/blob/main/Scheds\_Intra.py](https://github.com/ClaudinaRattaro/Py5cheSim/blob/main/Scheds_Intra.py)  
43. Validation of 3GPP TR 38.901 Indoor Hotspot Path Loss Model Based on Measurements Conducted at 6.75, 16.95, 28, and 73 GHz for 6G and Beyond \- arXiv, [https://arxiv.org/html/2504.15589v1](https://arxiv.org/html/2504.15589v1)

[image1]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAwAAAAbCAYAAABIpm7EAAAA1ElEQVR4XmNgGAXDAswG4gVoYrlAfBJNDAxYgPgLEE9EEz8BxNvRxMDAHIj/A3EokhgXEP8C4nokMTgoY4BokEASc4CKuSGJwQHJGrYA8W00sVog/gfE/GjiDExA/J4BM4R2AvEVKNsSWUKfAWJ1M5IYyNRPDJCgZgbifUhyDDkMEA1roXweIF4PxD+BuAmIfYG4AioHBquA+A0QH2eARNJ+IHYG4iQGiL+2MkAMgYNnQLwCWQAfUGaAOCcbXQIXiGOAaNBBl8AFCoD4DBAzoksMVwAAhOgqRM26O90AAAAASUVORK5CYII=>