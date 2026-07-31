from pathfinder import PathFinder


class Scheduler:
    def __init__(self,
                 pf: PathFinder,
                 nb_drones: int,
                 start: str,
                 end: str
                 ) -> None:
        self.pf = pf
        self.nb_drones = nb_drones
        self.start = start
        self.end = end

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
        pf: list[str] = self.pf.solve(self.start, self.end)
        if not pf:
            raise ValueError(
                f"No route found from {self.start} to {self.end}."
            )
        paths: dict[int, list[str]] = {}
        positions: dict[int, str] = {}
        paths_index: dict[int, int] = {}

        for drone_id in range(1, self.nb_drones + 1):
            positions[drone_id] = self.start
            paths[drone_id] = pf
            paths_index[drone_id] = 0

        return (positions, paths, paths_index, self.start, self.end)
