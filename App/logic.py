import csv
import os
import time
import math

from DataStructures.Queue import queue as q
from DataStructures.Graph import prim
from DataStructures.List import array_list as al
from DataStructures.Map import map_linear_probing as mp
from DataStructures.Graph import digraph as G
from DataStructures.Graph import edge as E
from DataStructures.Graph import bfs
from DataStructures.Graph import dijsktra as dijkstra
from DataStructures.Stack import stack as st

csv.field_size_limit(2147483647)

data_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Data", "Data")

# Numero esperado de vertices (el archivo 100% tiene 59311 nodos)
GRAPH_ORDER = 60000


def new_logic():
    """
    Crea el catalogo para almacenar las estructuras de datos

    - directed: grafo dirigido, un arco por cada fila de edges (respeta sentidos)
    - undirected: grafo "no dirigido": ademas de los arcos del archivo, agrega
      el arco inverso de las vias de un solo sentido (las de doble sentido ya
      vienen en ambas direcciones en el archivo)
    - nodes / edges: listas con la informacion de cada nodo y arco
    """
    catalog = {
        "directed": G.new_graph(GRAPH_ORDER),
        "undirected": G.new_graph(GRAPH_ORDER),
        "nodes": al.new_list(),
        "edges": al.new_list(),
        "traffic_signals": 0,
        "oneway_edges": 0,
        "max_time_edge": None,
        "max_distance_edge": None,
    }
    return catalog


# Funciones para la carga de datos

def load_data(catalog, size):
    """
    Carga los datos del reto para el tamaño dado ("05", "25", "50", "75", "100")
    y retorna un diccionario con el reporte de la carga.
    """
    start = get_time()
    load_nodes(catalog, os.path.join(data_dir, "nodes-" + size + ".csv"))
    load_edges(catalog, os.path.join(data_dir, "edges-" + size + ".csv"))
    al.merge_sort(catalog["nodes"], sort_by_node_id)
    al.merge_sort(catalog["edges"], sort_by_edge_id)
    end = get_time()

    report = {
        "time_ms": delta_time(start, end),
        "num_nodes": G.order(catalog["directed"]),
        "num_edges_directed": G.size(catalog["directed"]),
        "num_edges_undirected": G.size(catalog["undirected"]),
        "max_time_edge": catalog["max_time_edge"],
        "max_distance_edge": catalog["max_distance_edge"],
        "traffic_signals": catalog["traffic_signals"],
        "oneway_edges": catalog["oneway_edges"],
        "first_nodes": first_n(catalog["nodes"], 5),
        "last_nodes": last_n(catalog["nodes"], 5),
        "first_edges": first_n(catalog["edges"], 5),
        "last_edges": last_n(catalog["edges"], 5),
    }
    return report


def load_nodes(catalog, filename):
    """
    Lee el archivo de nodos e inserta cada nodo como vertice en ambos grafos
    """
    with open(filename, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            node = {
                "node_id": int(row["node_id"]),
                "latitude": float(row["latitude"]),
                "longitude": float(row["longitude"]),
                "traffic_signal": row["traffic_signal"] == "True",
            }
            G.insert_vertex(catalog["directed"], node["node_id"], node)
            G.insert_vertex(catalog["undirected"], node["node_id"], node)
            al.add_last(catalog["nodes"], node)
            if node["traffic_signal"]:
                catalog["traffic_signals"] += 1


def load_edges(catalog, filename):
    """
    Lee el archivo de arcos y los agrega a los grafos.
    El peso de cada arco es el diccionario con toda su informacion.
    """
    with open(filename, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            edge = {
                "edge_id": int(row["edge_id"]),
                "source": int(row["source"]),
                "target": int(row["target"]),
                "distance_m": float(row["distance_m"]),
                "speed_kph": float(row["speed_kph"]),
                "travel_time_s": float(row["travel_time_s"]),
                "highway": row["highway"],
                "oneway": row["oneway"] == "True",
                "name": row["name"],
            }
            source = edge["source"]
            target = edge["target"]
            G.add_edge(catalog["directed"], source, target, edge)
            G.add_edge(catalog["undirected"], source, target, edge)
            if edge["oneway"]:
                G.add_edge(catalog["undirected"], target, source, edge)
                catalog["oneway_edges"] += 1
            al.add_last(catalog["edges"], edge)
            update_max_edges(catalog, edge)


def update_max_edges(catalog, edge):
    """
    Actualiza el arco de mayor tiempo de viaje (empate: menor edge_id)
    y el de mayor distancia (empate: mayor edge_id)
    """
    best = catalog["max_time_edge"]
    if (best is None
            or edge["travel_time_s"] > best["travel_time_s"]
            or (edge["travel_time_s"] == best["travel_time_s"]
                and edge["edge_id"] < best["edge_id"])):
        catalog["max_time_edge"] = edge

    best = catalog["max_distance_edge"]
    if (best is None
            or edge["distance_m"] > best["distance_m"]
            or (edge["distance_m"] == best["distance_m"]
                and edge["edge_id"] > best["edge_id"])):
        catalog["max_distance_edge"] = edge


def sort_by_node_id(node_a, node_b):
    return node_a["node_id"] < node_b["node_id"]


def sort_by_edge_id(edge_a, edge_b):
    return edge_a["edge_id"] < edge_b["edge_id"]


def first_n(my_list, n):
    """
    Retorna una lista con los primeros n elementos (o todos si hay menos)
    """
    size = min(n, al.size(my_list))
    if size == 0:
        return al.new_list()
    return al.sub_list(my_list, 0, size)


def last_n(my_list, n):
    """
    Retorna una lista con los ultimos n elementos (o todos si hay menos)
    """
    size = min(n, al.size(my_list))
    if size == 0:
        return al.new_list()
    return al.sub_list(my_list, al.size(my_list) - size, size)


def first_last(my_list, n):
    """
    Retorna una lista con los primeros n y los ultimos n elementos
    (o todos si hay 2n o menos)
    """
    result = al.new_list()
    size = al.size(my_list)
    if size <= 2 * n:
        for i in range(size):
            al.add_last(result, al.get_element(my_list, i))
    else:
        for i in range(n):
            al.add_last(result, al.get_element(my_list, i))
        for i in range(size - n, size):
            al.add_last(result, al.get_element(my_list, i))
    return result

# Funciones de consulta sobre el catálogo


def req_1(catalog, origin, destination):
    """
    Ruta entre dos intersecciones con el menor numero de segmentos.

    Usa BFS sobre el grafo dirigido: BFS recorre por niveles, asi que el
    primer camino que encuentra hasta cada vertice es el de menos arcos.

    Complejidad: O(V + E)

    Retorna un diccionario con:
    - time_ms: tiempo de ejecucion
    - error: mensaje si algun nodo no existe o no hay ruta (None si hay ruta)
    - num_nodes, num_edges, total_distance, total_time
    - nodes: lista (array_list) con la info de los nodos en orden origen -> destino
    - edges: lista (array_list) con la info de los arcos en orden origen -> destino
    """
    start = get_time()
    graph = catalog["directed"]

    error = validate_nodes(graph, origin, destination)
    if error is not None:
        return {"time_ms": delta_time(start, get_time()), "error": error}

    visited = bfs.bfs(graph, origin)
    path = bfs.path_to(destination, visited)
    if path is None:
        return {"time_ms": delta_time(start, get_time()),
                "error": "No existe una ruta desde el nodo " + str(origin)
                         + " hasta el nodo " + str(destination) + "."}

    route = path_to_route(graph, stack_to_list(path))
    route["time_ms"] = delta_time(start, get_time())
    route["error"] = None
    return route


def validate_nodes(graph, origin, destination):
    """
    Retorna un mensaje de error si el origen o el destino no existen en el grafo
    """
    if not G.contains_vertex(graph, origin):
        return "El nodo de origen " + str(origin) + " no existe."
    if not G.contains_vertex(graph, destination):
        return "El nodo de destino " + str(destination) + " no existe."
    return None


def stack_to_list(path):
    """
    Vacia una pila de vertices en una lista, en el orden en que salen
    (del tope hacia el fondo).
    """
    keys = al.new_list()
    while not st.is_empty(path):
        al.add_last(keys, st.pop(path))
    return keys


def reverse_list(my_list):
    """
    Retorna una lista nueva con los elementos en orden inverso
    """
    result = al.new_list()
    for i in range(al.size(my_list) - 1, -1, -1):
        al.add_last(result, al.get_element(my_list, i))
    return result


def path_to_route(graph, keys):
    """
    Recibe la lista de vertices del camino en orden origen -> destino y arma
    las listas de nodos y arcos, acumulando distancia y tiempo de viaje.
    Tambien cuenta los semaforos de los nodos intermedios (sin origen ni destino).
    """
    nodes = al.new_list()
    edges = al.new_list()
    total_distance = 0.0
    total_time = 0.0
    signals = 0
    size = al.size(keys)

    previous = None
    for i in range(size):
        current = al.get_element(keys, i)
        node = G.get_vertex_information(graph, current)
        al.add_last(nodes, node)
        if 0 < i < size - 1 and node["traffic_signal"]:
            signals += 1
        if previous is not None:
            edge = E.weight(G.get_edge(graph, previous, current))
            al.add_last(edges, edge)
            total_distance += edge["distance_m"]
            total_time += edge["travel_time_s"]
        previous = current

    return {
        "num_nodes": al.size(nodes),
        "num_edges": al.size(edges),
        "total_distance": total_distance,
        "total_time": total_time,
        "signals": signals,
        "nodes": nodes,
        "edges": edges,
    }


def req_2(catalog, origin, destination, max_time):
    """
    Retorna el resultado del requerimiento 2: Encontrar la ruta de tiempo mínimo entre dos intersecciones dentro de un límite de tiempo
    """
    start = get_time()
    graph = catalog["directed"]

    error = validate_nodes(graph, origin, destination)
    if error is not None:
        return {"time_ms": delta_time(start, get_time()), "error": error}

    search = dijkstra.dijkstra(graph, origin, "travel_time_s", None, destination)
    if not dijkstra.has_path_to(destination, search):
        return {"time_ms": delta_time(start, get_time()),
                "error": "No existe una ruta desde el nodo " + str(origin)
                         + " hasta el nodo " + str(destination) + "."}

    route = path_to_route(graph, dijkstra_path_keys(search, destination))
    route["max_time"] = max_time
    route["within_limit"] = route["total_time"] <= max_time
    route["first_nodes"] = first_n(route["nodes"], 5)
    route["last_nodes"] = last_n(route["nodes"], 5)
    route["time_ms"] = delta_time(start, get_time())
    route["error"] = None
    return route


def req_3(catalog, origin, destination):
    """
    Ruta de menor distancia entre dos intersecciones.

    Usa Dijkstra sobre el grafo dirigido con costo distance_m (todos los
    pesos son positivos). Se detiene apenas marca el destino (target).

    Retorna un diccionario con:
    - time_ms: tiempo de ejecucion
    - error: mensaje si algun nodo no existe o no hay ruta (None si hay ruta)
    - num_nodes, num_edges, total_distance, total_time
    - first_nodes / last_nodes: 5 primeros y 5 ultimos nodos de la ruta
    - edges: lista (array_list) con la info de los arcos en orden de la ruta
    """
    start = get_time()
    graph = catalog["directed"]

    error = validate_nodes(graph, origin, destination)
    if error is not None:
        return {"time_ms": delta_time(start, get_time()), "error": error}

    search = dijkstra.dijkstra(graph, origin, "distance_m", None, destination)
    if not dijkstra.has_path_to(destination, search):
        return {"time_ms": delta_time(start, get_time()),
                "error": "No existe una ruta desde el nodo " + str(origin)
                         + " hasta el nodo " + str(destination)}

    route = path_to_route(graph, dijkstra_path_keys(search, destination))
    route["first_nodes"] = first_n(route["nodes"], 5)
    route["last_nodes"] = last_n(route["nodes"], 5)
    route["time_ms"] = delta_time(start, get_time())
    route["error"] = None
    return route


def req_4(catalog, origin):
    """
    Compara, para cada intersección alcanzable desde origin, la ruta de
    tiempo mínimo (travel_time_s) y la ruta de distancia mínima (distance_m).

    Usa dos Dijkstra completos (sin target) sobre el grafo dirigido.
    Los nodos alcanzables son los que quedan marcados en la busqueda.

    Retorna un diccionario con:
    - time_ms, error (None si el nodo existe)
    - reachable / unreachable: total de nodos alcanzables (incluye origin) y no alcanzables
    - farthest_time / farthest_distance: {"node_id", "value"} del nodo más lejano
      (empate: menor id)
    - nodes: lista (array_list) ordenada por id con, para cada nodo alcanzable,
      time_nodes, min_time, distance_nodes y min_distance
    """
    start = get_time()
    graph = catalog["directed"]

    if not G.contains_vertex(graph, origin):
        return {"time_ms": delta_time(start, get_time()),
                "error": "El nodo inicial " + str(origin) + " no existe en la red vial"}

    time_search = dijkstra.dijkstra(graph, origin, "travel_time_s")
    distance_search = dijkstra.dijkstra(graph, origin, "distance_m")

    time_counts = path_node_counts(graph, time_search)
    distance_counts = path_node_counts(graph, distance_search)

    nodes = al.new_list()
    farthest_time = None
    farthest_distance = None
    vertices = G.vertices(graph)
    for i in range(al.size(vertices)):
        v = al.get_element(vertices, i)
        if dijkstra.has_path_to(v, time_search):
            record = {
                "node_id": v,
                "time_nodes": mp.get(time_counts, v),
                "min_time": dijkstra.dist_to(v, time_search),
                "distance_nodes": mp.get(distance_counts, v),
                "min_distance": dijkstra.dist_to(v, distance_search),
            }
            al.add_last(nodes, record)
            farthest_time = farther(farthest_time, v, record["min_time"])
            farthest_distance = farther(farthest_distance, v, record["min_distance"])

    al.merge_sort(nodes, sort_by_node_id)
    reachable = al.size(nodes)

    return {
        "time_ms": delta_time(start, get_time()),
        "error": None,
        "reachable": reachable,
        "unreachable": G.order(graph) - reachable,
        "farthest_time": farthest_time,
        "farthest_distance": farthest_distance,
        "nodes": nodes,
    }


def farther(best, node_id, value):
    """
    Retorna el más lejano entre best y (node_id, value).
    Empate en el valor: gana el de menor id.
    """
    if (best is None or value > best["value"]
            or (value == best["value"] and node_id < best["node_id"])):
        return {"node_id": node_id, "value": value}
    return best


def path_node_counts(graph, search):
    """
    Calcula, para cada vertice alcanzable en una busqueda de Dijkstra, el
    numero de nodos de su ruta minima desde el origen (el origen cuenta 1).

    Usa memorizacion: count(v) = count(edge_from(v)) + 1. Cada vertice se
    resuelve una sola vez, asi que el costo total es O(V) en lugar de
    reconstruir un camino por vertice (O(V * L)).
    """
    visited = search["visited"]
    counts = mp.new_map(G.order(graph), 0.5)
    mp.put(counts, search["source"], 1)

    vertices = G.vertices(graph)
    for i in range(al.size(vertices)):
        v = al.get_element(vertices, i)
        if dijkstra.has_path_to(v, search) and not mp.contains(counts, v):
            pending = st.new_stack()
            current = v
            while not mp.contains(counts, current):
                st.push(pending, current)
                current = mp.get(visited, current)["edge_from"]
            count = mp.get(counts, current)
            while not st.is_empty(pending):
                count += 1
                mp.put(counts, st.pop(pending), count)
    return counts

EARTH_RADIUS_KM = 6371.0

def req_5(catalog, origin, radius_km):
    """
    Retorna el resultado del requerimiento 5: Construir una red vial mínima para conectar una zona circular
    """
    graph = catalog["undirected"]

    if not G.contains_vertex(graph, origin):
        return {"error": "El nodo inicial " + str(origin) + " no existe."}

    zone = zone_graph(graph, origin, radius_km)
    search = prim.prim_mst(zone, origin)
    mst_edges = prim.edges_mst(zone, search)

    connections = al.new_list()
    total_cost = 0.0
    for i in range(al.size(mst_edges)):
        mst_edge = al.get_element(mst_edges, i)
        u = mst_edge["edge_from"]
        v = mst_edge["to"]
        edge = E.weight(G.get_edge(graph, u, v))
        total_cost += edge["distance_m"]
        al.add_last(connections, {
            "edge_id": edge["edge_id"],
            "source": u,
            "target": v,
            "name": edge["name"],
            "distance_m": edge["distance_m"],
            "low": min(u, v),
            "high": max(u, v),
        })
    al.merge_sort(connections, sort_crit_req_5)

    signals = 0
    vertices = G.vertices(zone)
    for i in range(al.size(vertices)):
        if G.get_vertex_information(zone, al.get_element(vertices, i))["traffic_signal"]:
            signals += 1

    return { 
        "error": None,
        "num_nodes": G.order(zone),
        "num_edges": al.size(connections),
        "total_cost": total_cost,
        "signals": signals,
        "connections": connections,
    }
    

def haversine(lat1, lon1, lat2, lon2):
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)
    a = (math.sin(d_phi / 2) ** 2
         + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2)
    return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(a))


def zone_graph(graph, origin, radius_km):
    center = G.get_vertex_information(graph, origin)
    zone = G.new_graph(1000)
    in_zone = mp.new_map(1000, 0.5)

    G.insert_vertex(zone, origin, center)
    mp.put(in_zone, origin, True)
    queue = q.new_queue()
    q.enqueue(queue, origin)

    while not q.is_empty(queue):
        vertex = q.dequeue(queue)
        edges = G.edges_vertex(graph, vertex)
        for i in range(al.size(edges)):
            edge = al.get_element(edges, i)
            w = E.to(edge)
            inside = mp.get(in_zone, w)
            if inside is None:
                node = G.get_vertex_information(graph, w)
                inside = haversine(center["latitude"], center["longitude"],
                                   node["latitude"], node["longitude"]) <= radius_km
                mp.put(in_zone, w, inside)
                if inside:
                    G.insert_vertex(zone, w, node)
                    q.enqueue(queue, w)
            if inside:
                G.add_edge(zone, vertex, w, E.weight(edge)["distance_m"])
    return zone


def sort_crit_req_5(conn_a, conn_b):
    if conn_a["low"] != conn_b["low"]:
        return conn_a["low"] < conn_b["low"]
    return conn_a["high"] < conn_b["high"]

SIGNAL_WAIT_S = 30


def req_6(catalog, origin, destination):
    """
    Ruta "circular": ida origen -> destino de tiempo minimo y regreso
    destino -> origen con el menor numero de segmentos (grafo dirigido).

    Cada nodo intermedio con semaforo suma SIGNAL_WAIT_S segundos.
    - Ida: Dijkstra con costo travel_time_s del arco + 30 s si el vertice al
      que se llega tiene semaforo y no es el destino (el origen nunca se
      vuelve a alcanzar porque es el primero en marcarse).
    - Regreso: BFS desde el destino (menos arcos) y luego se suman los
      semaforos de sus nodos intermedios.

    Complejidad: O((V + E) log V)

    Retorna time_ms, error (None si hay ambas rutas), outbound y inbound,
    cada una con num_edges, total_distance, travel_time, signals,
    signal_time, total_time y edges.
    """
    start = get_time()
    graph = catalog["directed"]

    error = validate_nodes(graph, origin, destination)
    if error is not None:
        return {"time_ms": delta_time(start, get_time()), "error": error}

    def signal_cost(vertex):
        if vertex == destination:
            return 0
        if G.get_vertex_information(graph, vertex)["traffic_signal"]:
            return SIGNAL_WAIT_S
        return 0

    # Ida: tiempo minimo con penalizacion por semaforo
    search = dijkstra.dijkstra(graph, origin, "travel_time_s", signal_cost)
    if not dijkstra.has_path_to(destination, search):
        return {"time_ms": delta_time(start, get_time()),
                "error": "No existe una ruta de ida desde el nodo " + str(origin)
                         + " hasta el nodo " + str(destination) + "."}
    outbound = circular_leg(graph, dijkstra_path_keys(search, destination))

    # Regreso: menor numero de segmentos
    visited = bfs.bfs(graph, destination)
    path = bfs.path_to(origin, visited)
    if path is None:
        return {"time_ms": delta_time(start, get_time()),
                "error": "No existe una ruta de regreso desde el nodo " + str(destination)
                         + " hasta el nodo " + str(origin) + "."}
    inbound = circular_leg(graph, stack_to_list(path))

    return {"time_ms": delta_time(start, get_time()), "error": None,
            "outbound": outbound, "inbound": inbound}


def dijkstra_path_keys(search, destination):
    """
    Reconstruye el camino de Dijkstra en orden origen -> destino siguiendo
    edge_from desde el destino (O(L), L = vertices del camino).
    """
    keys = al.new_list()
    current = destination
    while current is not None:
        al.add_last(keys, current)
        current = mp.get(search["visited"], current)["edge_from"]
    return reverse_list(keys)


def circular_leg(graph, keys):
    """
    Arma un tramo del req 6 y agrega el tiempo detenido en semaforos
    """
    leg = path_to_route(graph, keys)
    leg["travel_time"] = leg["total_time"]
    leg["signal_time"] = leg["signals"] * SIGNAL_WAIT_S
    leg["total_time"] = leg["travel_time"] + leg["signal_time"]
    return leg


# Funciones para medir tiempos de ejecucion

def get_time():
    """
    devuelve el instante tiempo de procesamiento en milisegundos
    """
    return float(time.perf_counter()*1000)


def delta_time(start, end):
    """
    devuelve la diferencia entre tiempos de procesamiento muestreados
    """
    elapsed = float(end - start)
    return elapsed
