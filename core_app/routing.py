from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp

def calculate_optimized_route(distance_matrix):
    """
    distance_matrix: వివిధ లొకేషన్ల మధ్య ఉన్న దూరాల 2D Array (Matrix)
    உదాహరణకు: [[0, 10, 20], [10, 0, 15], [20, 15, 0]]
    """
    if not distance_matrix or len(distance_matrix) <= 1:
        return [0]

    # Routing Index Manager మరియు Model క్రియేషన్
    manager = pywrapcp.RoutingIndexManager(len(distance_matrix), 1, 0) # 1 Delivery Agent
    routing = pywrapcp.RoutingModel(manager)

    def distance_callback(from_index, to_index):
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return distance_matrix[from_node][to_node]

    transit_callback_index = routing.RegisterTransitCallback(distance_callback)
    routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)

    # Search parameters సెట్ చేయడం
    search_parameters = pywrapcp.DefaultRoutingSearchParameters()
    search_parameters.first_solution_strategy = (
        routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    )

    # రూట్ కనుగొనడం
    solution = routing.SolveWithParameters(search_parameters)

    if solution:
        index = routing.Start(0)
        route = []
        while not routing.IsEnd(index):
            route.append(manager.IndexToNode(index))
            index = solution.Value(routing.NextVar(index))
        return route
    return []