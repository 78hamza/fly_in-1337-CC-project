"""
benchmark.py
------------
Runs every provided map through the simulation and compares the turn
count against the reference targets from the subject (VII.7).

Usage:
    python benchmark.py

Dev tool: not part of the graded deliverable.
"""

import io
import sys
import time
import contextlib

from map_parser import Parser
from graph import Graph
from pathfinder import PathFinder
from scheduler import Scheduler
from simulation import Simulation


# map path -> (label, target turns).  target None = no official target
TARGETS: dict[str, tuple[str, int | None]] = {
    "maps/easy/01_linear_path.txt":          ("Linear path", 6),
    "maps/easy/02_simple_fork.txt":          ("Simple fork", 8),
    "maps/easy/03_basic_capacity.txt":       ("Basic capacity", 6),
    "maps/medium/01_dead_end_trap.txt":      ("Dead end trap", 12),
    "maps/medium/02_circular_loop.txt":      ("Circular loop", 15),
    "maps/medium/03_priority_puzzle.txt":    ("Priority puzzle", 12),
    "maps/hard/01_maze_nightmare.txt":       ("Maze nightmare", 30),
    "maps/hard/02_capacity_hell.txt":        ("Capacity hell", 35),
    "maps/hard/03_ultimate_challenge.txt":   ("Ultimate challenge", 45),
    "maps/challenger/01_the_impossible_dream.txt": ("The Impossible Dream", 45),
}


def build_graph(parsed) -> Graph:
    """ParsedMap -> Graph. Blocked zones get no connections."""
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


def run_map(path: str) -> tuple[int, int, int, float]:
    """Run one map.

    Returns:
        (nb_drones, nb_paths, turns, seconds)
    """
    started = time.perf_counter()

    parsed = Parser(path).load_parse_map()
    graph = build_graph(parsed)
    finder = PathFinder(graph)

    scheduler = Scheduler(
        finder, parsed.nb_drones, parsed.start_zone, parsed.end,
    )
    nb_paths = len(scheduler.find_all_disjoint())

    positions, paths, idx, start, end = scheduler.assign()
    sim = Simulation(graph, positions, paths, idx, start, end)

    # swallow any stray prints from the modules under test
    with contextlib.redirect_stdout(io.StringIO()):
        sim.run()

    elapsed = time.perf_counter() - started
    return parsed.nb_drones, nb_paths, sim.turns_count, elapsed


def main() -> int:
    header = (
        f"{'map':<24}{'drones':>7}{'paths':>7}"
        f"{'turns':>7}{'target':>8}{'result':>9}{'time':>8}"
    )
    print(header)
    print("-" * len(header))

    passed = 0
    total = 0

    for path, (label, target) in TARGETS.items():
        try:
            drones, nb_paths, turns, elapsed = run_map(path)
        except FileNotFoundError:
            print(f"{label:<24}{'— file not found —':>46}")
            continue
        except Exception as err:                       # noqa: BLE001
            print(f"{label:<24}{'ERROR: ' + str(err)[:40]:>46}")
            continue

        total += 1
        if target is None:
            verdict = "n/a"
        elif turns <= target:
            verdict = "PASS"
            passed += 1
        else:
            verdict = f"OVER +{turns - target}"

        print(
            f"{label:<24}{drones:>7}{nb_paths:>7}"
            f"{turns:>7}{target if target else '-':>8}"
            f"{verdict:>9}{elapsed:>7.2f}s"
        )

    print("-" * len(header))
    print(f"{passed}/{total} maps at or under target")
    return 0


if __name__ == "__main__":
    sys.exit(main())
