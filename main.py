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
        if a.zone_type == "blocked" or b.zone_type == "blocked":
            continue
        graph.add_edge(conn.zone_a, conn.zone_b, conn)
    return graph


def main() -> int:
    use_gui = "--gui" in sys.argv
    args = [a for a in sys.argv[1:] if a != "--gui"]
    if len(args) != 1:
        print("usage: python main.py <map_file> [--gui]")
        return 1
    map_path = args[0]

    try:
        parsed = Parser(map_path).load_parse_map()
        graph = build_graph(parsed)

        scheduler = Scheduler(
            PathFinder(graph),
            parsed.nb_drones,
            parsed.start_zone,
            parsed.end,
        )
        positions, paths, paths_index, start, end = scheduler.assign()

        sim = Simulation(graph, positions, paths,
                         paths_index, start, end)

        if use_gui:
            from display_gui import SimulationGUI
            SimulationGUI(graph, sim, map_path).show()
        else:
            for line in sim.run():
                print(line)
            print(f"\nTotal turns: {sim.turns_count}")
        return 0
    except ParserError as e:
        print(f"parsing error: {e}")
        return 1
    except (ValueError, KeyError, FileNotFoundError) as e:
        print(f"error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
# def main_2():
#     parsed = Parser(sys.argv[1]).load_parse_map()
#     graph = build_graph(parsed)
#     pf = PathFinder(graph)
#     scheduler = Scheduler(pf,
#                           parsed.nb_drones,
#                           parsed.start_zone,
#                           parsed.end
#                           )
#     positions, paths, paths_index, start, end = scheduler.assign()

#     intended = Simulation(
#         graph,
#         start,
#         end,
#         positions,
#         paths,
#         paths_index
#     ).run_one_turn()
#     print(intended)


# main_2()
