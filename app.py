"""Título: Proyecto 4: Interfaz Streamlit con base de datos relacional
Nombre del autor: Axel Salvador Jimenez Lopez
Fecha: 25 de noviembre del 2026
Descripción: App que guarda conexiones en la base de datos y calcula rutas."""

from itertools import pairwise
from pathlib import Path

import streamlit as st

from db_handler import (
    Arista,
    ErrorAcceso,
    ErrorDatos,
    TablaConexiones,
    agregar_conexion,
    convertir_aristas,
    crear_bd,
    leer_conexiones,
)
from grafos import Grafo

RUTA_PORTADA = Path(__file__).parent / "portada.png"

PASOS = [
    ("1. Agrega", "Captura origen, destino y peso de cada conexión."),
    ("2. Se guarda", "Cada dato válido se inserta en la base de datos."),
    ("3. Calcula", "Elige inicio y destino para ver la ruta más corta."),
]

ESTILOS = """
<style>
.block-container {padding-top: 2.5rem; max-width: 1300px;}
h1 {font-weight: 800; letter-spacing: -0.02em;}
.etiqueta {color: #FBBF24; font-weight: 700; font-size: 0.85rem;
    letter-spacing: 0.1em;}
.paso {background: #132624; border: 1px solid #1F4A46;
    border-top: 4px solid #FBBF24; border-radius: 12px;
    padding: 14px 16px; height: 100%;}
.paso b {color: #2DD4BF;}
.paso span {color: #B7D4CF; font-size: 0.95rem;}
button[kind="primary"], button[kind="primaryFormSubmit"] {
    background-color: #0F766E; color: #FFFFFF; border: 0;}
button[kind="primary"]:hover, button[kind="primaryFormSubmit"]:hover {
    background-color: #0D9488; color: #FFFFFF;}
</style>
"""

ESTILO_NODO = (
    'node [shape=circle, style=filled, fillcolor="#E3F1EE", '
    'color="#0F766E", fontcolor="#0B2B2A"];'
)
ESTILO_ARISTA = 'edge [color="#5E9A94", fontcolor="#CFE3DF"];'
ESTILO_RUTA = 'color="#F59E0B", penwidth=3'


def formatear_peso(peso: float) -> str:
    """Regresa el peso sin decimales cuando es un número entero."""
    if peso.is_integer():
        return str(int(peso))

    return str(peso)


def recargar_estado() -> None:
    """Lee la base de datos y actualiza el grafo y la tabla en memoria."""
    tabla = leer_conexiones()
    aristas = convertir_aristas(tabla)
    st.session_state["tabla"] = tabla
    st.session_state["aristas"] = aristas
    st.session_state["grafo"] = Grafo(aristas)


def iniciar_estado() -> None:
    """Crea la base de datos y carga el grafo en memoria una sola vez."""
    if "grafo" in st.session_state:
        return

    try:
        crear_bd()
        recargar_estado()
    except ErrorAcceso as error:
        # No se pudo abrir la base de datos.
        st.error(f"No se pudo abrir la base de datos: {error}")
        st.stop()
    except ErrorDatos as error:
        # El archivo está dañado o las tablas no se pueden consultar.
        st.error(f"Hay un problema con los datos: {error}")
        st.stop()


def aplicar_estilos() -> None:
    """Aplica los estilos personalizados de la página."""
    st.markdown(ESTILOS, unsafe_allow_html=True)


def mostrar_portada() -> None:
    """Muestra el título, la imagen y los pasos de uso del proyecto."""
    columna_texto, columna_imagen = st.columns(
        [3, 2], gap="large", vertical_alignment="center"
    )

    with columna_texto:
        st.markdown(
            '<div class="etiqueta">PROGRAMACIÓN III · PROYECTO 4</div>',
            unsafe_allow_html=True,
        )
        st.title("Rutas más cortas con Dijkstra")
        st.write(
            "Guarda las conexiones de una red en una base de datos "
            "y calcula el camino de menor costo entre dos nodos."
        )

    with columna_imagen:
        if RUTA_PORTADA.exists():
            st.image(str(RUTA_PORTADA))

    for columna, (titulo, texto) in zip(st.columns(3), PASOS):
        columna.markdown(
            f'<div class="paso"><b>{titulo}</b><br><span>{texto}</span></div>',
            unsafe_allow_html=True,
        )


def comillas(nombre: str) -> str:
    """Escapa las comillas de un nombre para usarlo dentro del código DOT."""
    return '"' + nombre.replace('"', '\\"') + '"'


def construir_dot(aristas: list[Arista], camino: list[str]) -> str:
    """Construye el código DOT del grafo y resalta la ruta indicada."""
    tramos = {frozenset(par) for par in pairwise(camino)}
    lineas = ["graph G {", "bgcolor=transparent;", ESTILO_NODO, ESTILO_ARISTA]

    for nombre in camino:
        lineas.append(
            f'{comillas(nombre)} [fillcolor="#FBBF24", color="#B45309"];'
        )

    for origen, destino, peso in aristas:
        atributos = f'label="{formatear_peso(peso)}"'

        if frozenset((origen, destino)) in tramos:
            atributos += ", " + ESTILO_RUTA

        lineas.append(
            f"{comillas(origen)} -- {comillas(destino)} [{atributos}];"
        )

    lineas.append("}")

    return "\n".join(lineas)


def guardar_desde_formulario() -> None:
    """Inserta la conexión en la base de datos y sincroniza la memoria."""
    try:
        agregar_conexion(
            st.session_state["campo_origen"],
            st.session_state["campo_destino"],
            st.session_state["campo_peso"],
        )
        recargar_estado()
    except ValueError as error:
        # Nombre vacío, nodos iguales, peso inválido o conexión repetida.
        st.session_state["mensaje"] = ("error", f"Dato inválido: {error}")
        return
    except ErrorAcceso as error:
        # La base de datos está bloqueada o no se puede escribir.
        st.session_state["mensaje"] = ("error", str(error))
        return
    except ErrorDatos as error:
        # La base de datos está dañada o la consulta falló.
        st.session_state["mensaje"] = ("error", str(error))
        return

    origen = st.session_state["campo_origen"].strip()
    destino = st.session_state["campo_destino"].strip()
    peso = formatear_peso(st.session_state["campo_peso"])
    st.session_state["mensaje"] = (
        "exito",
        f"Conexión guardada: {origen} - {destino} ({peso})",
    )
    st.session_state["campo_origen"] = ""
    st.session_state["campo_destino"] = ""
    st.session_state["campo_peso"] = 1.0


def mostrar_mensaje() -> None:
    """Muestra el resultado del último intento de guardado."""
    mensaje: tuple[str, str] | None = st.session_state.pop("mensaje", None)

    if mensaje is None:
        return

    tipo, texto = mensaje

    if tipo == "exito":
        st.success(texto)
    else:
        st.error(texto)


def mostrar_formulario() -> None:
    """Dibuja el formulario para agregar una conexión nueva."""
    st.session_state.setdefault("campo_peso", 1.0)

    with st.form("formulario_conexion", border=False):
        columnas = st.columns(3)
        columnas[0].text_input("Nodo origen", key="campo_origen")
        columnas[1].text_input("Nodo destino", key="campo_destino")
        columnas[2].number_input(
            "Peso", min_value=0.01, step=1.0, key="campo_peso"
        )
        st.form_submit_button(
            "Guardar conexión",
            type="primary",
            on_click=guardar_desde_formulario,
        )

    mostrar_mensaje()


def mostrar_calculo(grafo: Grafo, aristas: list[Arista]) -> None:
    """Muestra los selectores de nodos y la ruta más corta entre ellos."""
    nombres = sorted(grafo.nodos)

    if len(nombres) < 2:
        st.info("Agrega al menos una conexión para calcular rutas.")
        return

    columnas = st.columns(2)
    inicio = columnas[0].selectbox("Nodo de inicio", nombres)
    destino = columnas[1].selectbox(
        "Nodo de destino", nombres, index=len(nombres) - 1
    )

    if inicio is None or destino is None:
        return

    costo, camino = grafo.dijkstra(inicio, destino)

    if not camino:
        st.warning(f"No existe una ruta de {inicio} a {destino}.")
        return

    resultado = st.columns(2)
    resultado[0].metric("Costo total", formatear_peso(costo))
    resultado[1].metric("Nodos en la ruta", len(camino))
    st.success("Camino mínimo: " + " -> ".join(camino))
    st.graphviz_chart(construir_dot(aristas, camino))


def mostrar_tabla(
    grafo: Grafo, tabla: TablaConexiones, aristas: list[Arista]
) -> None:
    """Muestra la tabla de conexiones y sus totales."""
    st.subheader("Nodos y conexiones")

    totales = st.columns(2)
    totales[0].metric("Nodos", len(grafo.nodos))
    totales[1].metric("Conexiones", len(tabla))

    st.dataframe(
        tabla,
        hide_index=True,
        column_config={"Peso": st.column_config.NumberColumn(format="%g")},
    )
    st.caption("Datos leídos de la base con JOIN. Lo nuevo aparece arriba.")

    if aristas:
        with st.expander("Ver grafo completo"):
            st.graphviz_chart(construir_dot(aristas, []))


def main() -> None:
    """Arma la página: portada, pestañas y tabla lateral derecha."""
    st.set_page_config(page_title="Dijkstra con Streamlit", layout="wide")
    iniciar_estado()
    aplicar_estilos()
    mostrar_portada()

    grafo: Grafo = st.session_state["grafo"]
    tabla: TablaConexiones = st.session_state["tabla"]
    aristas: list[Arista] = st.session_state["aristas"]
    columna_izquierda, columna_derecha = st.columns([3, 2], gap="large")

    with columna_izquierda:
        pestana_agregar, pestana_ruta = st.tabs(
            ["Agregar conexión", "Calcular ruta más corta"]
        )

        with pestana_agregar:
            mostrar_formulario()

        with pestana_ruta:
            mostrar_calculo(grafo, aristas)

    with columna_derecha:
        mostrar_tabla(grafo, tabla, aristas)


if __name__ == "__main__":
    main()
