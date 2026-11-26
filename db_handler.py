"""Título: Proyecto 4: Persistencia relacional con SQLite
Nombre del autor: Axel Salvador Jimenez Lopez
Fecha: 25 de noviembre del 2026
Descripción: Esquema normalizado, JOIN e inserciones en nodos.db."""

import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

RUTA_BD = Path(__file__).parent / "nodos.db"

Arista = tuple[str, str, float]
TablaConexiones = pd.DataFrame

ESQUEMA = """
CREATE TABLE IF NOT EXISTS nodos (
    id_nodo INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS conexiones (
    id_conexion INTEGER PRIMARY KEY AUTOINCREMENT,
    id_origen INTEGER NOT NULL,
    id_destino INTEGER NOT NULL,
    peso REAL NOT NULL CHECK (peso > 0),
    CHECK (id_origen <> id_destino),
    UNIQUE (id_origen, id_destino),
    FOREIGN KEY (id_origen) REFERENCES nodos (id_nodo),
    FOREIGN KEY (id_destino) REFERENCES nodos (id_nodo)
);
"""

CONSULTA_JOIN = """
SELECT c.id_conexion AS ID, o.nombre AS Origen, d.nombre AS Destino,
       c.peso AS Peso
FROM conexiones AS c
JOIN nodos AS o ON c.id_origen = o.id_nodo
JOIN nodos AS d ON c.id_destino = d.id_nodo
ORDER BY c.id_conexion DESC
"""


class ErrorAcceso(Exception):
    """No se pudo abrir o escribir en la base de datos."""


class ErrorDatos(Exception):
    """El archivo de la base de datos está dañado o la consulta falló."""


def conectar(ruta: Path = RUTA_BD) -> sqlite3.Connection:
    """Abre la base de datos con las llaves foráneas activadas."""
    conexion = sqlite3.connect(ruta)
    conexion.execute("PRAGMA foreign_keys = ON")

    return conexion


def crear_bd(ruta: Path = RUTA_BD) -> None:
    """Crea la base de datos y sus dos tablas si todavía no existen."""
    try:
        with closing(conectar(ruta)) as conexion:
            conexion.executescript(ESQUEMA)
    except sqlite3.OperationalError as error:
        # No se pudo abrir el archivo o la carpeta no tiene permisos.
        raise ErrorAcceso(f"No se pudo abrir {ruta.name}: {error}") from error
    except sqlite3.DatabaseError as error:
        # El archivo existe pero no es una base de datos válida.
        raise ErrorDatos(f"{ruta.name} está dañado: {error}") from error


def limpiar_nombre(texto: str) -> str:
    """Quita espacios sobrantes y rechaza nombres vacíos."""
    nombre = texto.strip()

    if not nombre:
        raise ValueError("El nombre del nodo no puede estar vacío.")

    return nombre


def obtener_id_nodo(conexion: sqlite3.Connection, nombre: str) -> int:
    """Regresa el id del nodo y lo crea si todavía no existe."""
    conexion.execute(
        "INSERT OR IGNORE INTO nodos (nombre) VALUES (?)", (nombre,)
    )
    fila = conexion.execute(
        "SELECT id_nodo FROM nodos WHERE nombre = ?", (nombre,)
    ).fetchone()

    return int(fila[0])


def agregar_conexion(
    origen: str, destino: str, peso: float, ruta: Path = RUTA_BD
) -> None:
    """Valida los datos e inserta la conexión con sus dos nodos."""
    nombre_origen = limpiar_nombre(origen)
    nombre_destino = limpiar_nombre(destino)

    if nombre_origen == nombre_destino:
        raise ValueError("El origen y el destino deben ser nodos distintos.")

    if peso <= 0:
        raise ValueError("El peso debe ser mayor que 0.")

    try:
        with closing(conectar(ruta)) as conexion, conexion:
            id_origen = obtener_id_nodo(conexion, nombre_origen)
            id_destino = obtener_id_nodo(conexion, nombre_destino)
            conexion.execute(
                "INSERT INTO conexiones (id_origen, id_destino, peso) "
                "VALUES (?, ?, ?)",
                (id_origen, id_destino, peso),
            )
    except sqlite3.IntegrityError as error:
        # La conexión ya existe o no cumple las restricciones de la tabla.
        raise ValueError("Esa conexión ya existe o no es válida.") from error
    except sqlite3.OperationalError as error:
        # La base de datos está bloqueada o no se puede escribir.
        raise ErrorAcceso(f"No se pudo guardar: {error}") from error


def leer_conexiones(ruta: Path = RUTA_BD) -> TablaConexiones:
    """Consulta las conexiones con JOIN y las regresa como tabla."""
    try:
        with closing(conectar(ruta)) as conexion:
            return pd.read_sql_query(CONSULTA_JOIN, conexion)
    except sqlite3.OperationalError as error:
        # No se pudo abrir el archivo de la base de datos.
        raise ErrorAcceso(f"No se pudo abrir {ruta.name}: {error}") from error
    except pd.errors.DatabaseError as error:
        # Las tablas no existen o el archivo está dañado.
        raise ErrorDatos(f"No se pudo consultar: {error}") from error


def convertir_aristas(tabla: TablaConexiones) -> list[Arista]:
    """Convierte la tabla en una lista de (origen, destino, peso)."""
    return [
        (str(origen), str(destino), float(peso))
        for origen, destino, peso in zip(
            tabla["Origen"], tabla["Destino"], tabla["Peso"]
        )
    ]
