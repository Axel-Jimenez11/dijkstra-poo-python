# Proyecto 4: Rutas más cortas con base de datos

**Materia:** Programación III, CUGDL, Universidad de Guadalajara
**Autor:** Axel Salvador Jimenez Lopez

## ¿De qué trata el proyecto?

Imagina una red de lugares unidos por tramos, donde cada tramo tiene una distancia o un costo. Este programa guarda esa red en una base de datos y, al elegir un lugar de inicio y uno de destino, te dice cuál es el camino más barato y cuánto cuesta en total. Para encontrarlo usa el algoritmo de Dijkstra.

Es la continuación de los proyectos anteriores: primero hice el algoritmo en consola, luego guardé los datos en un archivo CSV, después le puse una pantalla web con Streamlit y ahora cambié el archivo CSV por una base de datos de verdad.

## ¿Cómo funciona?

1. Al abrir la aplicación, el programa revisa si existe la base de datos `nodos.db`. Si no existe, la crea. Después lee todas las conexiones guardadas y arma la red en la memoria, una sola vez por sesión.
2. En la pestaña **Agregar conexión** escribes el nodo de origen, el de destino y el peso. Antes de guardar, el programa quita espacios sobrantes y revisa que no haya campos vacíos, que los nodos sean distintos y que el peso sea mayor que cero. Si algo está mal, muestra un mensaje claro y no guarda nada.
3. En la pestaña **Calcular ruta más corta** eliges los nodos de inicio y destino de una lista. La lista siempre muestra los nodos que existen, así que no hay errores de escritura. El programa muestra el costo total, el recorrido y un dibujo de la red con la ruta resaltada.
4. A la derecha siempre se ve una tabla con todas las conexiones guardadas. Cuando agrego una nueva, la tabla y la red se actualizan solas.

### La base de datos

Tiene dos tablas relacionadas:

- **nodos:** la lista de lugares. Cada uno tiene un número único (`id_nodo`) y su nombre, que no se puede repetir.
- **conexiones:** los tramos. Cada uno tiene su propio número (`id_conexion`), el nodo de origen, el nodo de destino y el peso, que debe ser mayor que cero. El origen y el destino apuntan a la tabla de nodos, así los nombres se guardan una sola vez y no se repiten.

Para mostrar los nombres en la tabla, el programa une las dos tablas con una consulta `JOIN`.

## Herramientas utilizadas

- Python 3.13
- Streamlit (la pantalla web)
- SQLite con el módulo `sqlite3` (la base de datos)
- pandas (para convertir la consulta en tabla)
- DBeaver (para revisar las tablas, las llaves foráneas y los registros)
- flake8 (para cuidar el estilo del código)
- Visual Studio Code, Git y GitHub

## Cómo ejecutarlo

```
pip install -r requirements.txt
streamlit run app.py
```

En Windows también funciona con `py -m pip install -r requirements.txt` y `py -m streamlit run app.py`.

## Archivos del proyecto

```
.
├── app.py             # Pantalla web (Streamlit)
├── db_handler.py      # Todo lo de la base de datos (sqlite3 y pandas)
├── grafos.py          # Clases del grafo y algoritmo de Dijkstra
├── nodos.db           # Base de datos con registros de prueba
├── requirements.txt   # Librerías con su versión
└── README.md
```

La carpeta `.streamlit` guarda los colores de la aplicación y `portada.png` es la imagen de la pantalla principal.

## Conclusión del curso

Esta materia me ayudó a reforzar mucho mi conocimiento de Python. El hecho de tener el apoyo del profesor haciendo coding a la par, para ir construyendo el código poco a poco y entendiendo sobre la marcha, fue clave para comprender los temas.

Lo que más me gustó fue ver cómo un mismo proyecto fue creciendo en cada unidad: empecé con programación orientada a objetos y el algoritmo de Dijkstra, después aprendí a manejar excepciones y archivos, luego a crear una interfaz web con Streamlit y al final a usar una base de datos relacional con SQLite. Todas las herramientas sugeridas por la materia fueron de utilidad para este proyecto final.

Apegarme a las buenas prácticas, como los encabezados, los tipos de datos, la separación del código en módulos y la revisión con flake8, me hizo tener organización y buen criterio. Trabajar con una herramienta tan utilizada en la industria como GitHub, con ramas y merge, me permitió complementar lo que ya sabía de programación e ir más allá.

Como área de mejora, me gustaría practicar más por mi cuenta, por ejemplo escribiendo pruebas para mi código y repasando bases de datos, para tener todavía más seguridad al construir proyectos nuevos.
