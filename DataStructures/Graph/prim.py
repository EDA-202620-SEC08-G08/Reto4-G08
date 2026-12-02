import math

from DataStructures.Map import map_linear_probing as mp
from DataStructures.List import array_list as al
from DataStructures.Priority_queue import priority_queue as pq
from DataStructures.Graph import digraph as G
from DataStructures.Graph import edge as E
from DataStructures.Graph import prim_structure as ps


def prim_mst(my_graph, source):
    structure = ps.new_prim_structure(source, G.order(my_graph))
    if not G.contains_vertex(my_graph, source):
        return structure

    vertices = G.vertices(my_graph)
    for i in range(al.size(vertices)):
        v = al.get_element(vertices, i)
        mp.put(structure["dist_to"], v, math.inf)
        mp.put(structure["edge_from"], v, None)
        mp.put(structure["marked"], v, False)

    mp.put(structure["dist_to"], source, 0.0)
    pq.insert(structure["pq"], 0.0, source)

    while not pq.is_empty(structure["pq"]):
        v = pq.remove(structure["pq"])
        if mp.get(structure["marked"], v):
            continue
        mp.put(structure["marked"], v, True)

        edges = G.edges_vertex(my_graph, v)
        for i in range(al.size(edges)):
            edge = al.get_element(edges, i)
            w = E.to(edge)
            cost = E.weight(edge)
            if not mp.get(structure["marked"], w) and cost < mp.get(structure["dist_to"], w):
                mp.put(structure["dist_to"], w, cost)
                mp.put(structure["edge_from"], w, v)
                pq.insert(structure["pq"], cost, w)
    return structure


def edges_mst(my_graph, prim_structure):
    edges = al.new_list()
    vertices = G.vertices(my_graph)
    for i in range(al.size(vertices)):
        vert = al.get_element(vertices, i)
        marked = mp.get(prim_structure["marked"], vert)
        origin = mp.get(prim_structure["edge_from"], vert)
        if marked is True and origin is not None:
            al.add_last(edges, {"edge_from": origin, "to": vert,
                                "dist_to": mp.get(prim_structure["dist_to"], vert)})
    return edges


def weight_mst(my_graph, prim_structure):
    weight = 0.0
    vertices = G.vertices(my_graph)
    for i in range(al.size(vertices)):
        vert = al.get_element(vertices, i)
        marked = mp.get(prim_structure["marked"], vert)
        origin = mp.get(prim_structure["edge_from"], vert)
        if marked is True and origin is not None:
            weight += mp.get(prim_structure["dist_to"], vert)
    return weight