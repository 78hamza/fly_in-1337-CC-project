from graph import Graph


class Simulation:
    def __init__(self,
                 graph: Graph,
                 start: str,
                 end: str,
                 positions: dict[int, str],
                 paths: dict[int, list[str]],
                 paths_index: dict[int, int],
                 ) -> None:
        self.graph = graph
        self.start = start
        self.end = end
        self.positions = positions
        self.paths = paths
        self.paths_index = paths_index
        self.turns_count: int = 0
        self.turns_line: list[str] = []
        self.transit: dict[int, tuple[str, str]] = {}

    def run_one_turn(self):
        intended: dict[int, str] = {}
        for d in self.positions:
            if self.positions[d] == self.end:
                continue
            current_i = self.paths_index[d]
            if current_i + 1 >= len(self.paths[d]):
                continue
            next_zone = self.paths[d][current_i + 1]
            intended[d] = next_zone
        print(self.paths)
        return intended
