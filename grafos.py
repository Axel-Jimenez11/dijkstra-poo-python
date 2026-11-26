"""Título: Proyecto 1: Algoritmo de Dijkstra con POO
Nombre del autor: Axel Salvador Jimenez Lopez
Fecha: 13 de octubre del 2026
Descripción: Clases Nodo, Conexion y Grafo con Dijkstra recursivo."""


class Nodo:
    """Nodo del grafo con su nombre y su lista de vecinos."""

    def __init__(self, nombre: str) -> None:
        """Crea un nodo sin vecinos."""
        self.nombre = nombre
        self.vecinos: list[Conexion] = []


class Conexion:
    """Conexión con peso entre dos nodos."""

    def __init__(self, origen: Nodo, destino: Nodo, peso: float) -> None:
        """Crea una conexión con origen, destino y peso."""
        self.origen = origen
        self.destino = destino
        self.peso = peso


class Grafo:
    """Grafo ponderado no dirigido con el algoritmo de Dijkstra."""

    def __init__(self, conexiones: list[tuple[str, str, float]]) -> None:
        """Construye el grafo a partir de una lista de conexiones."""
        self.nodos: dict[str, Nodo] = {}

        for origen, destino, peso in conexiones:
            self.agregar_conexion(origen, destino, peso)

    def agregar_nodo(self, nombre: str) -> Nodo:
        """Crea el nodo si no existe y lo regresa."""
        if nombre not in self.nodos:
            self.nodos[nombre] = Nodo(nombre)

        return self.nodos[nombre]

    def agregar_conexion(
        self, nombre_origen: str, nombre_destino: str, peso: float
    ) -> None:
        """Agrega una conexión en los dos sentidos."""
        nodo_origen = self.agregar_nodo(nombre_origen)
        nodo_destino = self.agregar_nodo(nombre_destino)

        nodo_origen.vecinos.append(Conexion(nodo_origen, nodo_destino, peso))
        nodo_destino.vecinos.append(Conexion(nodo_destino, nodo_origen, peso))

    def buscar_nodo_mas_cercano(
        self,
        distancias: dict[str, float],
        visitados: list[str],
        posicion: int = 0,
    ) -> str | None:
        """Busca recursivamente el nodo no visitado con menor distancia."""
        nombres = list(self.nodos)

        if posicion == len(nombres):
            return None

        nombre_actual = nombres[posicion]
        siguiente_nodo = self.buscar_nodo_mas_cercano(
            distancias, visitados, posicion + 1
        )

        if nombre_actual in visitados:
            return siguiente_nodo

        if siguiente_nodo is None:
            return nombre_actual

        if distancias[nombre_actual] < distancias[siguiente_nodo]:
            return nombre_actual

        return siguiente_nodo

    def buscar_ruta(
        self,
        destino: str,
        distancias: dict[str, float],
        anteriores: dict[str, str | None],
        visitados: list[str],
    ) -> None:
        """Reemplaza el ciclo principal de Dijkstra por recursividad."""
        nombre_actual = self.buscar_nodo_mas_cercano(distancias, visitados)

        if nombre_actual is None:
            return

        if distancias[nombre_actual] == float("inf"):
            return

        if nombre_actual == destino:
            return

        visitados.append(nombre_actual)

        for conexion in self.nodos[nombre_actual].vecinos:
            nombre_vecino = conexion.destino.nombre
            nueva_distancia = distancias[nombre_actual] + conexion.peso

            if nueva_distancia < distancias[nombre_vecino]:
                distancias[nombre_vecino] = nueva_distancia
                anteriores[nombre_vecino] = nombre_actual

        self.buscar_ruta(destino, distancias, anteriores, visitados)

    def construir_camino(
        self,
        anteriores: dict[str, str | None],
        actual: str | None,
        camino: list[str],
    ) -> list[str]:
        """Construye recursivamente la ruta del origen al destino."""
        if actual is None:
            camino.reverse()
            return camino

        camino.append(actual)

        return self.construir_camino(anteriores, anteriores[actual], camino)

    def dijkstra(self, inicio: str, destino: str) -> tuple[float, list[str]]:
        """Regresa la distancia mínima y la ruta completa entre dos nodos."""
        if inicio not in self.nodos:
            raise ValueError(f"El nodo '{inicio}' no existe.")

        if destino not in self.nodos:
            raise ValueError(f"El nodo '{destino}' no existe.")

        distancias: dict[str, float] = {}
        anteriores: dict[str, str | None] = {}
        visitados: list[str] = []

        for nombre in self.nodos:
            distancias[nombre] = float("inf")
            anteriores[nombre] = None

        distancias[inicio] = 0

        self.buscar_ruta(destino, distancias, anteriores, visitados)

        if distancias[destino] == float("inf"):
            return float("inf"), []

        camino = self.construir_camino(anteriores, destino, [])

        return distancias[destino], camino
