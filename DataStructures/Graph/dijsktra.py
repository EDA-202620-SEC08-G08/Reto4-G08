import math

from DataStructures.Map import map_linear_probing as mp
from DataStructures.List import array_list as al
from DataStructures.Priority_queue import priority_queue as pq
from DataStructures.Stack import stack as st
from DataStructures.Graph import digraph as G
from DataStructures.Graph import edge as E
from DataStructures.Graph import dijsktra_structure as ds


def dijkstra(my_graph, source, weight_key=None, node_cost=None, target=None):
    """
    Calcula los caminos de costo minimo desde source.

    :param weight_key: si el peso de los arcos es un diccionario, nombre del
        campo a usar como costo (ej. "distance_m" o "travel_time_s").
        Si es None, el peso del arco se usa directamente como numero.
    :param node_cost: funcion opcional node_cost(w) que retorna un costo
        adicional por llegar al vertice w (ej. tiempo de espera en semaforo).
    """
    structure = ds.new_dijsktra_structure(source, G.order(my_graph))
    visited = structure["visited"]
    heap = structure["pq"]

    vertices = G.vertices(my_graph)
    for i in range(al.size(vertices)):
        v = al.get_element(vertices, i)
        mp.put(visited, v, {"marked": False, "edge_from": None, "dist_to": math.inf})

    mp.get(visited, source)["dist_to"] = 0
    pq.insert(heap, 0, source)

    while not pq.is_empty(heap):
        vertex = pq.remove(heap)
        info = mp.get(visited, vertex)
        if info["marked"]:
            continue
        info["marked"] = True
        if target is not None and vertex == target:
            break

        edges = G.edges_vertex(my_graph, vertex)
        for i in range(al.size(edges)):
            edge = al.get_element(edges, i)
            w = E.to(edge)
            info_w = mp.get(visited, w)
            cost = E.weight(edge)
            if weight_key is not None:
                cost = cost[weight_key]
            if node_cost is not None:
                cost += node_cost(w)
            new_dist = info["dist_to"] + cost
            if not info_w["marked"] and new_dist < info_w["dist_to"]:
                info_w["dist_to"] = new_dist
                info_w["edge_from"] = vertex
                pq.insert(heap, new_dist, w)
    return structure


def dist_to(key_v, aux_structure):
    info = mp.get(aux_structure["visited"], key_v)
    if info is None:
        return math.inf
    return info["dist_to"]


def has_path_to(key_v, aux_structure):
    info = mp.get(aux_structure["visited"], key_v)
    return info is not None and info["marked"]


def path_to(key_v, aux_structure):
    if not has_path_to(key_v, aux_structure):
        return None
    vertices = al.new_list()
    current = key_v
    while current is not None:
        al.add_first(vertices, current)
        current = mp.get(aux_structure["visited"], current)["edge_from"]
    path = st.new_stack()
    for i in range(al.size(vertices)):
        st.push(path, al.get_element(vertices, i))
    return path