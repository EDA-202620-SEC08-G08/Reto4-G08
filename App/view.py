import sys
from App import logic
from DataStructures.List import array_list as al

# Opciones del menu de carga -> porcentaje del archivo
DATA_FILES = {
    "1": "05",
    "2": "25",
    "3": "50",
    "4": "75",
    "5": "100",
}

# Recomendado por el enunciado para evitar RecursionError
default_limit = 1000
sys.setrecursionlimit(default_limit * 10)


def new_logic():
    """
        Se crea una instancia del controlador
    """
    return logic.new_logic()

def print_menu():
    print("Bienvenido")
    print("0- Cargar información")
    print("1- Ejecutar Requerimiento 1")
    print("2- Ejecutar Requerimiento 2")
    print("3- Ejecutar Requerimiento 3")
    print("4- Ejecutar Requerimiento 4")
    print("5- Ejecutar Requerimiento 5")
    print("6- Ejecutar Requerimiento 6")
    print("7- Salir")


# ---------------------------------------------------------------------------
# Carga de datos
# ---------------------------------------------------------------------------

NODE_FIELDS = [
    ("node_id", "Id del nodo"),
    ("latitude", "Latitud"),
    ("longitude", "Longitud"),
    ("traffic_signal", "Semáforo"),
]

EDGE_FIELDS = [
    ("edge_id", "Id del arco"),
    ("source", "Nodo origen"),
    ("target", "Nodo destino"),
    ("distance_m", "Distancia (m)"),
    ("speed_kph", "Velocidad (km/h)"),
    ("travel_time_s", "Tiempo estimado (s)"),
    ("highway", "Clasificación de vía"),
]


def load_data(control):
    """
    Carga los datos
    """
    print("\nArchivos disponibles:")
    print("1- 5%")
    print("2- 25%")
    print("3- 50%")
    print("4- 75%")
    print("5- 100%")
    option = input("Seleccione el tamaño del archivo: ").strip()
    size = DATA_FILES.get(option)
    if size is None:
        print("Opción incorrecta\n")
        return control

    # Se crea un catálogo nuevo para no mezclar cargas anteriores
    control.clear()
    control.update(logic.new_logic())
    print("Cargando información de los archivos ....")
    result = logic.load_data(control, size)

    print(f"\nArchivos cargados: nodes-{size}.csv y edges-{size}.csv")
    print(f"Tiempo de carga: {result['time_ms']:.2f} milisegundos")
    print(f"Total de nodos cargados: {result['num_nodes']}")
    print(f"Total de arcos del grafo dirigido: {result['num_edges_directed']}")
    print(f"Total de arcos del grafo no dirigido: {result['num_edges_undirected']}")
    print(f"Nodos con semáforo: {result['traffic_signals']}")
    print(f"Arcos de vías de un solo sentido: {result['oneway_edges']}")

    print("\nARCO CON MAYOR TIEMPO ESTIMADO")
    print_record(result["max_time_edge"], [
        ("edge_id", "Id del arco"),
        ("travel_time_s", "Tiempo estimado (s)"),
    ])

    print("\nARCO CON MAYOR DISTANCIA")
    print_record(result["max_distance_edge"], [
        ("edge_id", "Id del arco"),
        ("distance_m", "Distancia (m)"),
    ])

    print_records("\nPRIMEROS CINCO NODOS", "Nodo", result["first_nodes"], NODE_FIELDS)
    print_records("\nÚLTIMOS CINCO NODOS", "Nodo", result["last_nodes"], NODE_FIELDS)
    print_records("\nPRIMEROS CINCO ARCOS", "Arco", result["first_edges"], EDGE_FIELDS)
    print_records("\nÚLTIMOS CINCO ARCOS", "Arco", result["last_edges"], EDGE_FIELDS)
    print()
    return control


def print_records(title, label, records, fields):
    """
    Imprime un titulo y cada registro de la lista numerado
    """
    print(title)
    for i in range(al.size(records)):
        print(f"\n{label} {i + 1}")
        print_record(al.get_element(records, i), fields)


def print_record(record, fields):
    """
    Imprime un registro en formato 'Campo: valor', un campo por línea.
    """
    for key, label in fields:
        value = record[key]
        if isinstance(value, bool):
            value = "Sí" if value else "No"
        elif isinstance(value, float) and key not in ("latitude", "longitude"):
            value = f"{value:.2f}"
        print(f"{label}: {value}")


def print_data(control, id):
    """
        Función que imprime un dato dado su ID
    """
    #TODO: Realizar la función para imprimir un elemento
    pass

def read_int(message):
    """
    Pide un entero hasta que el usuario ingrese uno valido
    """
    while True:
        try:
            return int(input(message).strip())
        except ValueError:
            print("Valor inválido, ingrese un número entero.")
            
def read_float(message):
    """
    Pide un número hasta que el usuario ingrese uno valido
    """
    while True:
        try:
            return float(input(message).strip().replace(",", "."))
        except ValueError:
            print("Valor inválido, ingrese un número.")




def is_loaded(control):
    """
    Verifica que ya se hayan cargado los datos
    """
    if al.size(control["nodes"]) == 0:
        print("\nPrimero debe cargar la información (opción 0).\n")
        return False
    return True


def print_first_last(title, label, records, fields, n):
    """
    Imprime los registros de la lista; si hay mas de 2n, solo los n primeros
    y los n ultimos. Cada registro se numera con su posicion en la lista.
    """
    size = al.size(records)
    print(title)
    if size > 2 * n:
        print(f"Se muestran los {n} primeros y los {n} últimos")
        positions = list(range(n)) + list(range(size - n, size))
    else:
        positions = list(range(size))
    for pos in positions:
        print(f"\n{label} {pos + 1}")
        print_record(al.get_element(records, pos), fields)


def street_name(edge):
    """
    Nombre de la via o 'Vía sin nombre' si no tiene
    """
    name = edge["name"].strip() if edge["name"] else ""
    return name if name != "" else "Vía sin nombre"


def print_req_1(control):
    """
        Función que imprime la solución del Requerimiento 1 en consola
    """
    if not is_loaded(control):
        return
    print("\nREQUERIMIENTO 1: Ruta con el menor número de segmentos")
    origin = read_int("Identificador del nodo de origen: ")
    destination = read_int("Identificador del nodo de destino: ")

    result = logic.req_1(control, origin, destination)

    print(f"\nTiempo de ejecución: {result['time_ms']:.2f} milisegundos")
    if result["error"] is not None:
        print(result["error"] + "\n")
        return

    print(f"Total de nodos de la ruta: {result['num_nodes']}")
    print(f"Total de segmentos de la ruta: {result['num_edges']}")
    print(f"Distancia total: {result['total_distance']:.2f} metros")
    print(f"Tiempo estimado total: {result['total_time']:.2f} segundos")

    print_first_last("\nNODOS DE LA RUTA", "Nodo", result["nodes"], [
        ("node_id", "Id del nodo"),
        ("latitude", "Latitud"),
        ("longitude", "Longitud"),
    ], 5)

    edges = al.new_list()
    for i in range(al.size(result["edges"])):
        edge = al.get_element(result["edges"], i)
        al.add_last(edges, {"edge_id": edge["edge_id"],
                            "name": street_name(edge),
                            "speed_kph": edge["speed_kph"]})
    print_first_last("\nSEGMENTOS DE LA RUTA", "Segmento", edges, [
        ("edge_id", "Id del arco"),
        ("name", "Nombre de la vía"),
        ("speed_kph", "Velocidad estimada (km/h)"),
    ], 5)
    print()


def print_req_2(control):
    """
        Función que imprime la solución del Requerimiento 2 en consola
    """
    if not is_loaded(control):
        return
    print("\nREQUERIMIENTO 2: Ruta de tiempo mínimo dentro de un límite de tiempo")
    origin = read_int("Identificador del nodo de origen: ")
    destination = read_int("Identificador del nodo de destino: ")
    max_time = read_float("Tiempo máximo permitido (segundos): ")

    result = logic.req_2(control, origin, destination, max_time)

    print(f"\nTiempo de ejecución: {result['time_ms']:.2f} milisegundos")
    if result["error"] is not None:
        print(result["error"] + "\n")
        return

    if result["within_limit"]:
        print(f"El destino SÍ se alcanza dentro del límite de {max_time:.2f} segundos")
    else:
        print(f"El destino NO se alcanza dentro del límite de {max_time:.2f} segundos")
    print(f"Tiempo total de la ruta mínima: {result['total_time']:.2f} segundos")
    print(f"Distancia total de la ruta: {result['total_distance']:.2f} metros")
    print(f"Número de nodos: {result['num_nodes']}")
    print(f"Número de arcos: {result['num_edges']}")

    node_fields = [
        ("node_id", "Id del nodo"),
        ("latitude", "Latitud"),
        ("longitude", "Longitud"),
    ]
    print_records("\nPRIMEROS CINCO NODOS DE LA RUTA", "Nodo", result["first_nodes"], node_fields)
    print_records("\nÚLTIMOS CINCO NODOS DE LA RUTA", "Nodo", result["last_nodes"], node_fields)

    edges = al.new_list()
    for i in range(al.size(result["edges"])):
        edge = al.get_element(result["edges"], i)
        al.add_last(edges, {"edge_id": edge["edge_id"],
                            "name": street_name(edge),
                            "travel_time_s": edge["travel_time_s"]})
    print_first_last("\nARCOS DE LA RUTA", "Arco", edges, [
        ("edge_id", "Id del arco"),
        ("name", "Nombre de la vía"),
        ("travel_time_s", "Tiempo estimado de viaje (s)"),
    ], 10)
    print()


def print_req_3(control):
    """
        Función que imprime la solución del Requerimiento 3 en consola
    """
    if not is_loaded(control):
        return
    print("\nREQUERIMIENTO 3: Ruta de menor distancia entre dos intersecciones")
    origin = read_int("Identificador del nodo de origen: ")
    destination = read_int("Identificador del nodo de destino: ")

    result = logic.req_3(control, origin, destination)

    print(f"\nTiempo de ejecución: {result['time_ms']:.2f} milisegundos")
    if result["error"] is not None:
        print(result["error"] + "\n")
        return

    print(f"Distancia total de la ruta: {result['total_distance']:.2f} metros")
    print(f"Tiempo estimado total de viaje: {result['total_time']:.2f} segundos")
    print(f"Número de nodos: {result['num_nodes']}")
    print(f"Número de segmentos: {result['num_edges']}")

    node_fields = [
        ("node_id", "Id del nodo"),
        ("latitude", "Latitud"),
        ("longitude", "Longitud"),
    ]
    print_records("\nPRIMEROS CINCO NODOS DE LA RUTA", "Nodo", result["first_nodes"], node_fields)
    print_records("\nÚLTIMOS CINCO NODOS DE LA RUTA", "Nodo", result["last_nodes"], node_fields)

    edges = al.new_list()
    for i in range(al.size(result["edges"])):
        edge = al.get_element(result["edges"], i)
        al.add_last(edges, {"edge_id": edge["edge_id"],
                            "name": street_name(edge),
                            "distance_m": edge["distance_m"]})
    print_first_last("\nARCOS DE LA RUTA", "Arco", edges, [
        ("edge_id", "Id del arco"),
        ("name", "Nombre de la vía"),
        ("distance_m", "Longitud estimada del segmento (m)"),
    ], 10)
    print()


def print_req_4(control):
    """
        Función que imprime la solución del Requerimiento 4 en consola
    """
    if not is_loaded(control):
        return
    print("\nREQUERIMIENTO 4: Tiempos mínimos y distancias mínimas desde una intersección")
    origin = read_int("Identificador del nodo inicial: ")

    result = logic.req_4(control, origin)

    print(f"\nTiempo de ejecución: {result['time_ms']:.2f} milisegundos")
    if result["error"] is not None:
        print(result["error"] + "\n")
        return

    print(f"Total de nodos alcanzables (incluye el nodo inicial): {result['reachable']}")
    print(f"Total de nodos NO alcanzables: {result['unreachable']}")
    print(f"Nodo alcanzable más lejano en tiempo: {result['farthest_time']['node_id']} "
          f"({result['farthest_time']['value']:.2f} segundos)")
    print(f"Nodo alcanzable más lejano en distancia: {result['farthest_distance']['node_id']} "
          f"({result['farthest_distance']['value']:.2f} metros)")

    print_first_last("\nNODOS ALCANZABLES (ordenados por Id)", "Nodo", result["nodes"], [
        ("node_id", "Id del nodo"),
        ("time_nodes", "Nodos de la ruta de tiempo mínimo"),
        ("min_time", "Tiempo total mínimo (s)"),
        ("distance_nodes", "Nodos de la ruta de distancia mínima"),
        ("min_distance", "Distancia total mínima (m)"),
    ], 10)
    print()


def print_req_5(control):
    """
        Función que imprime la solución del Requerimiento 5 en consola
    """
    if not is_loaded(control):
        return
    print("\nREQUERIMIENTO 5: Red vial mínima para una zona circular")
    origin = read_int("Identificador del nodo inicial: ")
    radius = read_float("Radio de la zona (kilómetros): ")

    result = logic.req_5(control, origin, radius)

    if result["error"] is not None:
        print("\n" + result["error"] + "\n")
        return

    print(f"\nNúmero total de nodos de la red: {result['num_nodes']}")
    print(f"Número total de arcos de la red: {result['num_edges']}")
    print(f"Costo total (distancia) de la red: {result['total_cost']:.2f} metros")
    print(f"Número de semáforos en la red: {result['signals']}")

    connections = al.new_list()
    for i in range(al.size(result["connections"])):
        conn = al.get_element(result["connections"], i)
        al.add_last(connections, {"edge_id": conn["edge_id"],
                                  "source": conn["source"],
                                  "target": conn["target"],
                                  "name": street_name(conn),
                                  "distance_m": conn["distance_m"]})
    print_first_last("\nCONEXIONES DE LA RED", "Conexión", connections, [
        ("edge_id", "Id del arco"),
        ("source", "Id del nodo origen"),
        ("target", "Id del nodo destino"),
        ("name", "Nombre de la vía"),
        ("distance_m", "Distancia (m)"),
    ], 10)
    print()


def print_req_6(control):
    """
        Función que imprime la solución del Requerimiento 6 en consola
    """
    if not is_loaded(control):
        return
    print("\nREQUERIMIENTO 6: Ruta circular (ida y vuelta)")
    origin = read_int("Identificador del nodo de origen: ")
    destination = read_int("Identificador del nodo de destino: ")

    result = logic.req_6(control, origin, destination)

    print(f"\nTiempo de ejecución: {result['time_ms']:.2f} milisegundos")
    if result["error"] is not None:
        print(result["error"] + "\n")
        return

    print_circular_leg("\nRUTA DE IDA (menor tiempo)", result["outbound"])
    print_circular_leg("\nRUTA DE REGRESO (menor número de segmentos)", result["inbound"])
    print()


def print_circular_leg(title, leg):
    """
    Imprime un tramo (ida o regreso) del requerimiento 6
    """
    print(title)
    print(f"Distancia total: {leg['total_distance']:.2f} metros")
    print(f"Tiempo total (con semáforos): {leg['total_time']:.2f} segundos")
    print(f"Tiempo detenido en semáforos: {leg['signal_time']:.2f} segundos "
          f"({leg['signals']} semáforos)")
    print(f"Número de arcos: {leg['num_edges']}")

    edges = al.new_list()
    for i in range(al.size(leg["edges"])):
        edge = al.get_element(leg["edges"], i)
        al.add_last(edges, {"edge_id": edge["edge_id"],
                            "name": street_name(edge),
                            "travel_time_s": edge["travel_time_s"],
                            "distance_m": edge["distance_m"]})
    print_first_last("\nArcos de la ruta:", "Arco", edges, [
        ("edge_id", "Id del arco"),
        ("name", "Nombre de la vía"),
        ("travel_time_s", "Tiempo estimado de viaje (s)"),
        ("distance_m", "Longitud (m)"),
    ], 10)

# Se crea la lógica asociado a la vista
control = new_logic()

# main del ejercicio
def main():
    """
    Menu principal
    """
    working = True
    #ciclo del menu
    while working:
        print_menu()
        inputs = input('Seleccione una opción para continuar\n')
        if int(inputs) == 0:
            data = load_data(control)
        elif int(inputs) == 1:
            print_req_1(control)

        elif int(inputs) == 2:
            print_req_2(control)

        elif int(inputs) == 3:
            print_req_3(control)

        elif int(inputs) == 4:
            print_req_4(control)

        elif int(inputs) == 5:
            print_req_5(control)

        elif int(inputs) == 6:
            print_req_6(control)

        elif int(inputs) == 7:
            working = False
            print("\nGracias por utilizar el programa") 
        else:
            print("Opción errónea, vuelva a elegir.\n")
    sys.exit(0)
