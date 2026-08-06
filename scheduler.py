"""
scheduler.py
------------------------------------------------

This Scheduler module answers the question "who takes which route?".
It runs once, before the clock starts: it collects the routes the map
offers and spreads the fleet over them so that no route finishes much
later than the others. It never takes part in the turn loop; waiting is
not scheduled here, it emerges when the simulation denies a move.
"""


from pathfinder import PathFinder


class Scheduler:
    """:class::Scheduler hands every drone the route it will follow."""

    def __init__(self,
                 pf: PathFinder,
                 nb_drones: int,
                 start: str,
                 end: str,
                 ) -> None:
        self.pf = pf
        self.nb_drones = nb_drones
        self.start = start
        self.end = end

    def find_all_disjoint(self) -> list[list[str]]:
        """
        Keeps looping through all different paths in the graph.

        Every edge a route uses is banned before the next search, in
        both directions since connections are bidirectional, so the
        following route cannot reuse it. The edges leaving the start
        zone and entering the end zone are left alone because every
        route needs them.

        Returns:
            A list of different disjoint paths.
        """
        excluded: set[tuple[str, str]] = set()
        paths: list[list[str]] = []

        while True:
            path = self.pf.solve_excluding(self.start, self.end, excluded)
            if not path:
                break
            for i in range(len(path) - 1):
                a, b = path[i], path[i + 1]
                if a == self.start or b == self.end:
                    continue
                excluded.add((a, b))
                excluded.add((b, a))
            paths.append(path)

        if not paths:
            raise ValueError(
                f"No route found from {self.start} - {self.end}"
            )
        return paths

    @staticmethod
    def min_index(arr: list[int]) -> int:
        """
        Find the minimum value indice

        Args:
            arr: the values to search.

        Returns:
            The index of the smallest value, the first one on a tie.
        """
        min_i = arr.index(min(arr))
        return min_i

    def distributes_drones(self, paths: list[list[str]]) -> list[int]:
        """
        After we have different disjoint paths, we have now to
        disribute the drones on these paths.

        Drones on the same route travel in single file, so a drone
        joining a route finishes at the cost of that route plus one turn
        per drone already queued on it. Each drone is given the route
        with the smallest such estimate, which fills the cheap routes
        first and starts using the longer ones once the cheap ones are
        congested.

        Args:
            paths: the routes to spread the fleet over.

        Returns:
            A list of best indices.
        """
        cost = [self.pf.path_cost(p) for p in paths]
        load = [0] * len(paths)
        assignment = []

        for _ in range(self.nb_drones):
            finish_times = [cost[j] + load[j] for j in range(len(paths))]
            best = self.min_index(finish_times)
            load[best] += 1
            assignment.append(best)

        return assignment

    def assign(self) -> tuple[dict[int, str],
                              dict[int, list[str]], dict[int, int], str, str]:
        """
        Run once and never enter the turn loops.

        Assign the required fields for the refree (simulation) and return:
        - positions
        - paths
        - paths_index
        - start, end

        Returns:
            The five values the :class::Simulation is built with.
        """
        paths = self.find_all_disjoint()
        assignment = self.distributes_drones(paths)
        drone_paths: dict[int, list[str]] = {}
        positions: dict[int, str] = {}
        paths_index: dict[int, int] = {}

        for drone_id in range(1, self.nb_drones + 1):
            chosen = paths[assignment[drone_id - 1]]
            # every drone gets its own list: a shared one would let a
            # future change to one drone's route hit all of them
            drone_paths[drone_id] = list(chosen)
            positions[drone_id] = self.start
            paths_index[drone_id] = 0

        return (positions, drone_paths, paths_index, self.start, self.end)


if __name__ == "__main__":
    from zone import Zone
    from connection import Connection
    from graph import Graph

    g = Graph()

    # a map with two real routes: one cheap and narrow, one longer
    zone_data = [
        ("start", 0, 0, None, 1, "normal"),
        ("fast1", 1, 0, None, 1, "normal"),
        ("fast2", 2, 0, None, 1, "normal"),
        ("slow1", 1, 1, None, 1, "normal"),
        ("slow2", 2, 1, None, 1, "normal"),
        ("slow3", 3, 1, None, 1, "normal"),
        ("goal", 4, 0, None, 1, "normal"),
    ]
    for name, x, y, color, cap, ztype in zone_data:
        g.add_zone(Zone(name, x, y, color, cap, ztype))

    edge_data = [
        ("start", "fast1"), ("fast1", "fast2"), ("fast2", "goal"),
        ("start", "slow1"), ("slow1", "slow2"), ("slow2", "slow3"),
        ("slow3", "goal"),
    ]
    for a, b in edge_data:
        g.add_edge(a, b, Connection(a, b, 1))

    sched = Scheduler(PathFinder(g), 5, "start", "goal")

    routes = sched.find_all_disjoint()
    print("routes found:", len(routes))
    for r in routes:
        print("  ", r, "cost", sched.pf.path_cost(r))

    print("\nassignment:", sched.distributes_drones(routes))

    positions, drone_paths, paths_index, start, end = sched.assign()
    print("\nper drone:")
    for drone_id in sorted(drone_paths):
        print(f"  D{drone_id}: {drone_paths[drone_id]}")
