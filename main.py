"""
main.py
-------

Entry point: parse a map file, build the world, schedule the drones,
run the simulation, print the turn-by-turn output.

Without --gui the turns are printed to the terminal in the format the
subject asks for, each destination coloured after the zone it names.
With --gui the same simulation is played back in a window instead.
"""


import sys

from colorama import Fore, Style, init

from map_parser import Parser, ParserError, ParseMap
from graph import Graph
from pathfinder import PathFinder
from scheduler import Scheduler
from simulation import Simulation


# the map format allows any single word as a colour, so the names it
# does use are mapped here and anything else falls back on the zone type
NAMED_COLORS: dict[str, str] = {
    "red": Fore.RED,
    "green": Fore.GREEN,
    "blue": Fore.BLUE,
    "yellow": Fore.YELLOW,
    "cyan": Fore.CYAN,
    "magenta": Fore.MAGENTA,
    "white": Fore.WHITE,
    "black": Fore.LIGHTBLACK_EX,
    "gray": Fore.LIGHTBLACK_EX,
    "grey": Fore.LIGHTBLACK_EX,
    "orange": Fore.LIGHTYELLOW_EX,
    "purple": Fore.LIGHTMAGENTA_EX,
    "brown": Fore.LIGHTRED_EX,
    "lime": Fore.LIGHTGREEN_EX,
    "gold": Fore.LIGHTYELLOW_EX,
}

TYPE_COLORS: dict[str, str] = {
    "normal": Fore.WHITE,
    "priority": Fore.CYAN,
    "restricted": Fore.RED,
    "blocked": Fore.LIGHTBLACK_EX,
}


def build_graph(parsed: ParseMap) -> Graph:
    """Turn parsed data into a Graph.

    Blocked zones are registered but get no connections: a blocked zone
    is not a road, so no path can ever pass through it.

    Args:
        parsed: the data read from the map file.

    Returns:
        The graph the pathfinder and the simulation work on.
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


def colorize(piece: str, graph: Graph) -> str:
    """Colour one movement of a turn line after its destination zone.

    A piece looks like D1-corridorA, or D1-hub_roof1 when the drone is
    still in flight towards a restricted zone. Only a real zone name can
    be coloured, so a connection label is left plain.

    Args:
        piece: one space separated item of the turn line.
        graph: the graph, used to look the destination zone up.

    Returns:
        The same piece wrapped in the colour of its destination.
    """
    _, _, target = piece.partition("-")
    zone = graph.zones.get(target)
    if zone is None:
        return piece

    color = None
    if zone.color:
        color = NAMED_COLORS.get(zone.color.lower())
    if color is None:
        color = TYPE_COLORS.get(zone.zone_type, Fore.WHITE)
    return f"{color}{piece}{Style.RESET_ALL}"


def print_turn(number: int, line: str, graph: Graph) -> None:
    """Print one turn of the simulation.

    Args:
        number: the turn number, starting at one.
        line: the raw turn line produced by the simulation.
        graph: the graph, used to colour the destinations.
    """
    if not line:
        print(f"{Style.DIM}turn {number}: (nobody moved){Style.RESET_ALL}")
        return
    pieces = [colorize(p, graph) for p in line.split(" ")]
    print(f"{Style.DIM}turn {number}:{Style.RESET_ALL} " + " ".join(pieces))


def main() -> int:
    """Run the program.

    Returns:
        0 when the simulation completed, 1 on any error.
    """
    init(autoreset=True)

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
            for number, line in enumerate(sim.run(), 1):
                print_turn(number, line, graph)
            print(f"\n{Style.BRIGHT}Total turns: "
                  f"{sim.turns_count}{Style.RESET_ALL}")
        return 0

    except ParserError as e:
        print(f"parsing error: {e}")
        return 1
    except (ValueError, KeyError, OSError) as e:
        print(f"error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
