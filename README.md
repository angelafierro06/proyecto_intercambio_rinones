# proyecto_intercambio_riñones

Ángela Lucía Fierro Aponte - Maria Ángel Ruíz Muñoz - Javier Andrés Serna Cruz 

PROGRAMA DE INTERCAMBIO DE RIÑONES: ¿NACIONAL O REGIONAL?  (Microeconomía II)
================================================================================

Qué hace el código
  Simula parejas paciente-donante incompatibles (modelo de Roth, Sönmez y Ünver, 2004)
  y calcula el máximo de trasplantes con ciclos de 2 y de hasta 3 parejas en dos
  escenarios: un programa nacional y programas regionales (una coordinación regional
  del INS no intercambia con las demás). La diferencia son los trasplantes perdidos.

Requisitos
  Python 3.9 o superior y los paquetes:  numpy  scipy  pandas  matplotlib  networkx
  Instalación:  pip install numpy scipy pandas matplotlib networkx
  Se necesita networkx 3.1 o más reciente (usa simple_cycles con length_bound).
  Las cifras del documento se obtuvieron con: Python 3.13, numpy 2.5.3, scipy 1.18.1,
  pandas 3.0.5, networkx 3.7, matplotlib 3.11.2.

Orden de ejecución (desde esta carpeta)
  1) python 01_datos.py
       Transcribe las cifras oficiales del INS (2024), revisa que sumen lo que dice el
       informe, calcula el número de parejas incompatibles y guarda tres archivos en datos/.
  2) python 02_simulacion.py
       Corre las simulaciones (semilla fija 2012). Tarda entre 5 y 10 minutos en un
       computador con 2 núcleos; usa todos los núcleos disponibles.
       Para una prueba rápida de que todo funciona:  python 02_simulacion.py --rapido
       (la prueba rápida guarda archivos con sufijo _rapido y NO sirve para el documento).
  3) python 03_figuras.py
       Genera la Tabla 1, las Figuras 1 a 3 (carpeta figuras/) y las tablas de apoyo (datos/).

Archivos
  modelo.py          Funciones del modelo (compatibilidad ABO, grafo, programación entera).
                     No se ejecuta solo; lo importan los scripts 02 y 03.
  datos/             Datos de entrada y resultados (CSV).
  figuras/           Figuras del documento (PNG).

Fuentes de los datos (INS, 2024)
  Frecuencias de grupo sanguíneo: Informe Nacional de Bancos de Sangre 2024, Tabla 7, fila Nacional.
    https://www.ins.gov.co/BibliotecaDigital/informe-nacional-bancos-de-sangre-2024.pdf
  Trasplantes de riñón por regional y tipo de donante (Tabla 1), trasplantes por órgano (Tabla 5)
  y lista de espera (Tabla 7): Informe Ejecutivo Red Nacional de Donación y Trasplantes 2024.
    https://www.ins.gov.co/BibliotecaDigital/informe-ejecutivo-red-nacional-de-donacion-y-trasplantes-2024-anual.pdf
  Probabilidad de prueba cruzada positiva (5 %, 11 % y 21 %): 11 % es el valor del código del curso;
  5 % y 21 % salen de Saidman, Roth, Sönmez, Ünver y Delmonico (2006), Transplantation.

Reproducibilidad
  Con las mismas versiones de los paquetes, dos corridas dan archivos idénticos.
  Los totales de trasplantes no dependen del solucionador; la composición por grupo y por
  región (Figura 3) puede variar si cambia la versión de scipy, porque hay varias soluciones óptimas.

Supuestos que NO son datos observados (se declaran en el documento)
  - Número de parejas incompatibles por año: 108, estimado a partir de los 199 trasplantes de
    donante vivo (ver 01_datos.py). También se prueba con la mitad (54) y el doble (216).
  - Probabilidad de prueba cruzada positiva: 11 % (con 5 % y 21 % como variaciones).
  - Las parejas se reparten entre regionales como los donantes vivos de la Tabla 1.
  - Las frecuencias de grupo sanguíneo de donantes de sangre se usan como las de toda la población.
  - No hay cadenas con donante altruista, ni compatibilidad HLA, ni cirugías que fallan.

Uso de inteligencia artificial
  Declarar en el documento cómo se usó (el código se escribió con ayuda de un asistente de IA
  y fue revisado por el grupo).
