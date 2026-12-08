# Declaración de uso de IA

Se declara el uso de inteligencia artificial generativa como herramienta de apoyo durante el desarrollo del Hito 3, bajo supervision y verificacion independiente del autor:

- Herramienta: Google Gemini (asistente conversacional).
- Fecha: 2026-12-07.
- Consulta / proposito:
  1. Apoyo en la traduccion y estructuracion de comandos nativos de ANSYS APDL (PLANE182, KEYOPT(1)=2, KEYOPT(3)=3, cargas nodales consistentes y consultas *GET) hacia su equivalente en PyMAPDL.
  2. Formulacion y estructuracion de la referencia analitica independiente de Euler-Bernoulli para vigas compuestas madera-hormigon.
  3. Automatizacion del script de postproceso para consolidar metricas, calcular errores relativos y exportar graficos en PDF.
  4. Redaccion tecnica y estructuracion en formato LaTeX del informe final y de la documentacion de trazabilidad del repositorio.
- Contenido incorporado:
  * Implementacion de comandos en apdl/modelo_base.mac.
  * Funciones analiticas seccion() y referencia() en src/referencia.py.
  * Metodos de modelacion, condiciones de borde y extraccion en src/modelo.py.
  * Flujo de auditoria y generacion de figuras en src/postproceso.py.
  * Estructura de tablas, ecuaciones y discusion fisica en informe/main.tex y README.md.
- Comprobacion independiente:
  Todo el codigo y los resultados numericos fueron ejecutados localmente en ANSYS Mechanical APDL y validados de forma independiente mediante cuatro controles objetivos registrados en salidas/verificacion.csv:
  1. Pruebas unitarias automatizadas con pytest sobre la referencia analitica (5 pruebas aprobadas).
  2. Equilibrio estatico global de reacciones verticales (RAy + RBy = qL) con error relativo eR <= 8.02e-8% (tolerancia exigida <= 0.1%).
  3. Equivalencia numerica exacta (0.00% de diferencia relativa, tolerancia <= 0.0001%) entre la ejecucion nativa en APDL y la automatizacion en PyMAPDL para la malla M1.
  4. Estudio de convergencia espacial (variacion M2 -> M3 de 0.394% en flecha y < 0.03% en tensiones) y linealidad elastica |uc|/q constante (error <= 6.19e-14%).
- Decision:
  Se acepto e integro el material generado tras verificar de manera independiente que el 100 % de las pruebas de verificacion cumplen con las tolerancias establecidas y que los resultados son fisicamente consistentes.