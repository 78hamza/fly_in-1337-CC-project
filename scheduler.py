from pathfinder import PathFinder


class Scheduler:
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

        Returns:
            A list of different disjoint paths.
        """
        excluded = set()
        paths = []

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
        """ Find the minimum value indice """
        min_i = arr.index(min(arr))
        return min_i

    def distributes_drones(self, paths: list[list[str]]) -> list[int]:
        """
        After we have different disjoint paths, we have now to
        disribute the drones on these paths.
        Returns:
            A list of best indices.
        """
        cost = [len(p) - 1 for p in paths]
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
        """
        paths = self.find_all_disjoint()
        assignment = self.distributes_drones(paths)
        drone_paths: dict[int, list[str]] = {}
        positions: dict[int, str] = {}
        paths_index: dict[int, int] = {}

        for drone_id in range(1, self.nb_drones + 1):
            chosen = paths[assignment[drone_id - 1]]
            drone_paths[drone_id] = chosen
            positions[drone_id] = self.start
            paths_index[drone_id] = 0

        return (positions, drone_paths, paths_index, self.start, self.end)
