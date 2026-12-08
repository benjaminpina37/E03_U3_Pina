================================================================================
HITO 3: MODELO AUTOMATIZADO Y VERIFICABLE DE VIGA COMPUESTA MADERA-HORMIGON
================================================================================

Autor: Benjamin Pina
Fecha de cierre: 07/12/2026
Sistema de unidades consistente: N - mm - MPa (Fuerza en N, Longitud en mm, Tension en MPa)

--------------------------------------------------------------------------------
1. DESCRIPCION DEL PROBLEMA Y OBJETIVO
--------------------------------------------------------------------------------
Este proyecto implementa y verifica un flujo automatizado en ANSYS Mechanical APDL
y PyMAPDL para analizar una viga bicapa simplemente apoyada de luz L = 5000 mm y
ancho b = 200 mm, sometida a una carga vertical distribuida uniforme q hacia abajo (-Y):

- Capa inferior (Madera): altura hm = 300 mm, modulo de elasticidad Em = 10000 MPa,
  coeficiente de Poisson nu_m = 0.30.
- Capa superior (Hormigon): altura hc = 100 mm, modulo de elasticidad variable
  Ec en {24000, 30000, 36000} MPa, coeficiente de Poisson nu_c = 0.20.
- Condiciones de borde y modelacion:
  * Apoyo izquierdo en (0, 0): restringido en UX = 0 y UY = 0 (nodo 1).
  * Apoyo derecho en (L, 0): restringido en UY = 0 (nodo NROD).
  * Interfaz madera-hormigon en y = hm: adherencia perfecta (nodos compartidos).
  * Elemento finito: PLANE182 (cuadrilatero lineal 2D de 4 nodos) con tension plana
    con espesor (KEYOPT(3) = 3, constante real R1 = b = 200 mm) y formulacion de
    deformacion mejorada (KEYOPT(1) = 2) para evitar bloqueo por cortante.
  * Regimen: elasticidad lineal isotropa, pequenas deformaciones (NLGEOM,OFF) y
    peso propio nulo (ACEL,0,0,0).
  * Carga: aplicada como fuerzas nodales consistentes en el borde superior
    (y = hm + hc = 400 mm) con resultante total igual a -q * L.

Objetivos especificos verificados:
1. Demostrar equivalencia numerica exacta (error 0.00%) entre el script clasico
   en APDL (apdl/modelo_base.mac) y la automatizacion en PyMAPDL (src/modelo.py)
   en el caso base (malla M1, q = 8.0 N/mm, Ec = 30000 MPa).
2. Ejecutar un estudio de convergencia espacial en tres mallas (M1, M2, M3) para
   comprobar independencia de malla bajo las tolerancias exigidas.
3. Realizar un barrido parametrico de 3 x 3 (9 casos: P11 a P33) variando q en
   {6.4, 8.0, 9.6} N/mm y Ec en {24000, 30000, 36000} MPa sobre la malla M2,
   contrastando todos los resultados con la teoria analitica de Euler-Bernoulli.

--------------------------------------------------------------------------------
2. ESTRUCTURA DE CARPETAS Y ARCHIVOS DEL PROYECTO
--------------------------------------------------------------------------------
.
|-- apdl/
|   |-- modelo_base.mac          -> Script nativo ANSYS APDL para el caso base (M1)
|-- informe/
|   |-- figures/
|   |   |-- convergencia.pdf     -> Grafico de convergencia de flecha central (M1-M3)
|   |   |-- sensibilidad.pdf     -> Grafico parametrico 3x3 (MEF vs Euler-Bernoulli)
|   |-- main.tex                 -> Codigo fuente LaTeX del informe (3 paginas)
|   |-- referencias.bib          -> Bibliografia BibTeX utilizada en el informe
|-- salidas/
|   |-- apdl_<timestamp>/        -> Salida JSON y log (.out) de la corrida APDL
|   |-- convergencia_<timestamp>/-> Tabla resultados.csv y logs de CONV_M1, M2, M3
|   |-- parametrico_<timestamp>/ -> Tabla resultados.csv y logs de P11 a P33
|   |-- verificacion.csv         -> Auditoria consolidada con todas las pruebas
|-- src/
|   |-- ejecutar_apdl_base.py    -> Ejecuta apdl/modelo_base.mac en ANSYS MAPDL
|   |-- estudio.py               -> Orquestador de fases: convergencia y parametrico
|   |-- modelo.py                -> Modelacion parametrica y extraccion en PyMAPDL
|   |-- postproceso.py           -> Auditoria, generacion de verificacion.csv y graficos
|   |-- referencia.py            -> Solucion analitica exacta de Euler-Bernoulli
|-- tests/
|   |-- test_referencia.py       -> Pruebas unitarias automatizadas (pytest)
|-- BITACORA.md                  -> Registro cronologico de decisiones y evidencias
|-- entrega.json                 -> Metadatos del integrante, repositorio y commit
|-- README.md                    -> Esta guia completa de reproduccion
|-- requirements-lock.txt        -> Versiones exactas de paquetes Python instalados
|-- USO_IA.md                    -> Declaracion transparente de uso de IA
|-- verificar_entrega.py         -> Script de auditoria estructural de la entrega

--------------------------------------------------------------------------------
3. REQUISITOS DEL SISTEMA PARA REPRODUCIR DESDE CERO
--------------------------------------------------------------------------------
- Sistema operativo: Windows 10 o Windows 11 (64 bits).
- Software de elementos finitos: ANSYS Mechanical APDL instalado localmente
  (version 2023 R1 o superior con licencia valida).
- Interprete Python: Python 3.10 o superior (probado en Python 3.12).
- Compilador LaTeX (solo si se desea recompilar main.tex): Overleaf o MiKTeX /
  TeX Live con pdflatex y bibtex.

--------------------------------------------------------------------------------
4. GUIA PASO A PASO PARA EJECUTAR TODO DESDE CERO (A PRUEBA DE ERRORES)
--------------------------------------------------------------------------------
Abra una terminal PowerShell en la carpeta raiz del proyecto y ejecute cada paso
en el orden exacto indicado a continuacion:

PASO 1: Crear el entorno virtual de Python
  python -m venv .venv

  Nota: En Windows PowerShell no es necesario activar el entorno si se invoca
  directamente el ejecutable ".\.venv\Scripts\python.exe", evitando bloqueos por
  politicas de ejecucion de scripts.

PASO 2: Instalar las librerias exactas del proyecto
  .\.venv\Scripts\python.exe -m pip install --upgrade pip
  .\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt

  Verificacion del Paso 2: El comando finaliza sin errores en rojo e instala
  ansys-mapdl-core, numpy, pandas, matplotlib y pytest.

PASO 3: Ejecutar las pruebas unitarias de la referencia analitica (sin abrir ANSYS)
  .\.venv\Scripts\python.exe -m pytest -v

  Verificacion del Paso 3: Debe mostrar "5 passed" en verde, confirmando que
  las ecuaciones de eje neutro, rigidez equivalente D, flecha y tensiones en
  src/referencia.py son exactas.

PASO 4: Ejecutar el modelo clasico en APDL (Caso Base en Malla M1)
  .\.venv\Scripts\python.exe src\ejecutar_apdl_base.py

  Verificacion del Paso 4: Se crea una carpeta salidas\apdl_<fecha_hora>\ que
  contiene resultados_apdl.json con:
  u_c = -3.93083 mm, RAy = 20000 N, RBy = 20000 N, sx_m = 1.46394 MPa, sx_c = -4.40131 MPa.

PASO 5: Ejecutar el estudio de convergencia de malla (M1, M2 y M3)
  .\.venv\Scripts\python.exe src\estudio.py --fase convergencia

  Verificacion del Paso 5: Se crea salidas\convergencia_<fecha_hora>\resultados.csv
  con los resultados de CONV_M1 (320 elem.), CONV_M2 (1280 elem.) y CONV_M3 (5120 elem.).

PASO 6: Ejecutar el barrido parametrico 3 x 3 (9 casos: P11 a P33) en malla M2
  .\.venv\Scripts\python.exe src\estudio.py --fase parametrico --malla M2

  Verificacion del Paso 6: Se crea salidas\parametrico_<fecha_hora>\resultados.csv
  con las 9 combinaciones de carga q y modulo Ec.

PASO 7: Ejecutar el postproceso, generar verificacion.csv y exportar figuras
  .\.venv\Scripts\python.exe src\postproceso.py

  Verificacion del Paso 7:
  1. Genera/actualiza salidas\verificacion.csv con 24 pruebas auditadas (todas con
     valor "SI" en la columna "cumple").
  2. Guarda informe\figures\convergencia.pdf e informe\figures\sensibilidad.pdf.

PASO 8: Ejecutar el script auditor de la entrega
  .\.venv\Scripts\python.exe verificar_entrega.py .

  Verificacion del Paso 8: Aprueba la estructura de carpetas, archivos CSV,
  fuentes LaTeX, bitacora y metadatos sin errores criticos.

--------------------------------------------------------------------------------
5. RESULTADOS NUMERICOS REALES OBTENIDOS Y AUDITORIA DE VERIFICACION
--------------------------------------------------------------------------------
A. Estudio de Convergencia (Caso Base: q = 8.0 N/mm, Ec = 30000 MPa)
--------------------------------------------------------------------------------
Caso / Malla   | Elem | Nodos | uc [mm]  | RAy=RBy [N] | sx_m [MPa] | sx_c [MPa]
--------------------------------------------------------------------------------
APDL (M1)      |  320 |   369 | -3.93083 |   20000.00  |   1.46394  |  -4.40131
CONV_M1 (M1)   |  320 |   369 | -3.93083 |   20000.00  |   1.46394  |  -4.40131
CONV_M2 (M2)   | 1280 |  1377 | -3.94855 |   20000.00  |   1.46551  |  -4.40595
CONV_M3 (M3)   | 5120 |  5313 | -3.96416 |   20000.00  |   1.46590  |  -4.40712
Analitica EB   |  --- |   --- | -3.82972 |   20000.00  |   1.47059  |  -4.41176
--------------------------------------------------------------------------------

B. Estudio Parametrico 3 x 3 en Malla M2 (1280 elementos, 1377 nodos)
--------------------------------------------------------------------------------
Caso | q [N/mm] | Ec [MPa] | |uc| MEF [mm] | w_EB [mm] | Disc. [%] | sx_m [MPa] | sx_c [MPa]
--------------------------------------------------------------------------------
P11  |   6.4    |  24000   |    3.4416     |  3.3458   |   2.86    |   1.1382   |  -3.4220
P12  |   6.4    |  30000   |    3.1588     |  3.0637   |   3.10    |   1.1724   |  -3.5248
P13  |   6.4    |  36000   |    2.9577     |  2.8632   |   3.30    |   1.1951   |  -3.5931
P21  |   8.0    |  24000   |    4.3020     |  4.1823   |   2.86    |   1.4228   |  -4.2775
P22  |   8.0    |  30000   |    3.9485     |  3.8297   |   3.10    |   1.4655   |  -4.4060
P23  |   8.0    |  36000   |    3.6971     |  3.5789   |   3.30    |   1.4939   |  -4.4913
P31  |   9.6    |  24000   |    5.1624     |  5.0187   |   2.86    |   1.7073   |  -5.1330
P32  |   9.6    |  30000   |    4.7383     |  4.5956   |   3.10    |   1.7586   |  -5.2871
P33  |   9.6    |  36000   |    4.4365     |  4.2947   |   3.30    |   1.7927   |  -5.3896
--------------------------------------------------------------------------------

C. Resumen de Criterios de Verificacion (salidas/verificacion.csv)
--------------------------------------------------------------------------------
1. Equivalencia APDL <-> PyMAPDL (M1): 0.00% de diferencia relativa (tolerancia <= 0.0001%).
2. Equilibrio vertical global (RAy + RBy = qL): error eR <= 8.02e-8% (tolerancia <= 0.1%).
3. Convergencia de flecha M2 -> M3: variacion de 0.394% (tolerancia <= 2.0%).
4. Convergencia de tensiones M2 -> M3: 0.0268% en madera y 0.0264% en hormigon (<= 5.0%).
5. Linealidad elastica |uc|/q constante: variacion <= 6.19e-14% (tolerancia <= 0.001%).
6. Contraste con Euler-Bernoulli: flecha MEF 2.86% a 3.51% mayor debido a deformacion
   por corte transversal capturada en 2D (L/h = 12.5) y omitida en Euler-Bernoulli.

--------------------------------------------------------------------------------
6. COMPILACION DEL INFORME LATEX (informe/main.tex)
--------------------------------------------------------------------------------
El informe tecnico esta escrito en formato articulo A4, 11 pt, margenes de 2.4 cm
y cumple el limite maximo de 3 paginas. Para compilarlo localmente desde informe/:

  cd informe
  pdflatex main.tex
  bibtex main
  pdflatex main.tex
  pdflatex main.tex

Tambien puede compilarse subiendo main.tex, referencias.bib y la carpeta figures/
a Overleaf (compilador pdfLaTeX).
================================================================================