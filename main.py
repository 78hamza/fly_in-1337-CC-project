# """
# main.py
# -------
# Entry point: parse a map file, build the world, schedule the drones,
# run the simulation, print the turn-by-turn output.
# """

import sys

from map_parser import Parser, ParserError
from graph import Graph
from pathfinder import PathFinder
from scheduler import Scheduler
from simulation import Simulation


def build_graph(parsed) -> Graph:
    """Turn parsed data into a Graph.

    Blocked zones are registered but get no connections: a blocked zone
    is not a road, so no path can ever pass through it.
    """
    graph = Graph()
    for zone in parsed.zones.values():
        graph.add_zone(zone)
    for conn in parsed.connections:
        a = parsed.zones[conn.zone_a]
        b = parsed.zones[conn.zone_b]
        if a._zone_type == "blocked" or b._zone_type == "blocked":
            continue
        graph.add_edge(conn.zone_a, conn.zone_b, conn)
    return graph


# def main() -> int:
#     if len(sys.argv) != 2:
#         print("usage: python main.py <map_file>")
#         return 1

#     try:
#         parsed = Parser(sys.argv[1]).load_parse_map()
#         graph = build_graph(parsed)

#         scheduler = Scheduler(
#             PathFinder(graph),
#             parsed.nb_drones,
#             parsed.start_zone,
#             parsed.end,
#         )
#         positions, paths, paths_index, start, end = scheduler.assign()

#         sim = Simulation(graph.zones, positions, paths,
#                          paths_index, start, end)
#         for line in sim.run():
#             print(line)

#         print(f"\nTotal turns: {sim.count_turns}")
#         return 0

#     except ParserError as e:
#         print(f"parsing error: {e}")
#         return 1
#     except (ValueError, KeyError, FileNotFoundError) as e:
#         print(f"error: {e}")
#         return 1


# if __name__ == "__main__":
#     sys.exit(main())
def main_2():
    parsed = Parser(sys.argv[1]).load_parse_map()
    graph = build_graph(parsed)
    pf = PathFinder(graph)
    scheduler = Scheduler(pf,
                          parsed.nb_drones,
                          parsed.start_zone,
                          parsed.end
                          )
    positions, paths, paths_index, start, end = scheduler.assign()

    intended = Simulation(
        graph,
        start,
        end,
        positions,
        paths,
        paths_index
    ).run_one_turn()
    print(intended)


main_2()
