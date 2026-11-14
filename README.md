# Proyecto 3: Interfaz web con Streamlit

**Materia:** Programación III — CUGDL, Universidad de Guadalajara
**Autor:** Axel Salvador Jimenez Lopez

## Descripción

Aplicación web en Python 3.10 o superior que funciona como interfaz gráfica del motor de grafos (Proyecto 1) y de la persistencia en CSV (Proyecto 2). Permite agregar conexiones a `nodos.csv`, ver la red en una tabla y calcular la ruta más corta entre dos nodos con el algoritmo de Dijkstra.

## Estructura

```
.
├── .streamlit/
│   └── config.toml    # Colores y tema de la aplicación
├── app.py             # Interfaz visual Streamlit
├── main.py            # Versión de consola (Proyecto 2)
├── grafo.py           # Clases Nodo, Conexion y Grafo (Dijkstra)
├── io_handler.py      # Lectura, escritura y validación del CSV
├── nodos.csv          # Conexiones de la red
├── portada.png        # Imagen de portada
├── requirements.txt   # Dependencias
└── README.md
```

## Ejecución

```powershell
py -m pip install -r requirements.txt
py -m streamlit run app.py
```

La versión de consola del Proyecto 2 sigue disponible:

```powershell
py main.py
```

## Cómo funciona

- **Estado en memoria:** el grafo se carga desde `nodos.csv` una sola vez por sesión y se guarda en `st.session_state`. Cada conexión nueva se escribe en el CSV y se agrega al grafo en memoria.
- **Pestaña Agregar conexión:** formulario con origen, destino y peso. Si el peso es texto, está vacío o es negativo, muestra el error sin guardar nada.
- **Pestaña Calcular ruta más corta:** campos de texto para el nodo de inicio y el de destino. Muestra el costo total, la secuencia de nodos y el grafo con la ruta resaltada. Avisa si un nodo no existe o si no hay ruta.
- **Panel derecho:** tabla de conexiones (con pandas) y totales siempre visibles. Las conexiones nuevas aparecen arriba. Si una fila del CSV está dañada, se omite y se avisa.

## Formato de `nodos.csv`

```
Origen,Destino,Peso
A,B,4
A,C,2
```

## Calidad de código

```powershell
py -m flake8 .
py -m ruff check
py -m mypy --strict app.py main.py grafo.py io_handler.py
```

Los tres comandos deben terminar sin advertencias.
