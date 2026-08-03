from graph import Graph
import heapq


class PathFinder:
    def __init__(self, graph: Graph) -> None:
        self.graph: Graph = graph

    def reconstruct(self, parent: dict[str, str], start: str,
                    end: str) -> list[str]:
        """
        Takes the parent dict and tries to restruct it.

        Returns:
            list of zone names chain representation.
        """
        res: list[str] = [end]

        n = end
        while True:
            if n == start:
                break
            res.append(parent[n])
            n = parent[n]
        res.reverse()
        return res

    def solve_excluding(self, start: str, end: str,
                        exclude_set: set[tuple[str, str]]) -> list[str]:
        """
        The brain of the pathfinder module for fly-in project.

        It is based on the Dijkstra's pathfinder algorithm,
        where we take a consideration of the cost between
        two nodes.
        """
        dist: dict[str, int] = {start: 0}
        pq = [(0, start)]
        parent: dict[str, str] = {}

        while len(pq) > 0:
            cost, current = heapq.heappop(pq)
            if current == end:
                return self.reconstruct(parent, start, end)

            if cost > dist[current]:
                continue

            for n in self.graph.neighbors(current).keys():
                edge = (current, n)
                if edge in exclude_set:
                    continue
                w = self.graph.zones[n].entry_cost()
                new_cost = cost + w
                if n not in dist.keys() or new_cost < dist[n]:
                    dist[n] = new_cost
                    parent[n] = current
                    heapq.heappush(pq, (new_cost, n))
        return []

    def solve(self, start: str, end: str) -> list[str]:
        """
        Wrapper method for the solve_excluding method
        for empty excluded set.
        """
        return self.solve_excluding(start, end, set())


if __name__ == "__main__":
    from zone import Zone
    from connection import Connection

    g = Graph()

    zone_data = [
        ("hub", 0, 0, None, 1, "normal"),
        ("goal", 10, 10, None, 1, "normal"),
        ("roof1", 3, 4, None, 1, "restricted"),
        ("roof2", 6, 2, None, 1, "normal"),
        ("corridorA", 4, 3, None, 2, "priority"),
        ("tunnelB", 7, 4, None, 1, "normal"),
    ]
    for name, x, y, color, cap, ztype in zone_data:
        g.add_zone(Zone(name, x, y, color, cap, ztype))
        # ^ if your add_zone still takes 6 loose params instead of a Zone,
        #   adapt this line to your signature — not the test's fault.

    edge_data = [
        ("hub", "roof1"), ("hub", "corridorA"), ("roof1", "roof2"),
        ("roof2", "goal"), ("corridorA", "tunnelB"), ("tunnelB", "goal"),
    ]
    for a, b in edge_data:
        g.add_edge(a, b, Connection(a, b, 1))

    pf = PathFinder(g)

    print("TEST 1 — subject map, hub -> goal")
    print("  expected: ['hub', 'corridorA', 'tunnelB', 'goal']")
    print("  actual:  ", pf.solve("hub", "goal"))

    print("TEST 2 — same zone, hub -> hub")
    print("  expected: ['hub']   (or your documented contract)")
    print("  actual:  ", pf.solve("hub", "hub"))

    print("TEST 3 — unreachable")
    g.add_zone(Zone("island", 0, 0, None, 1, "normal"))
    print("  expected: []  (your contract: empty = no path)")
    print("  actual:  ", pf.solve("hub", "island"))

    print("TEST 4 — reverse direction, goal -> hub")
    print("  expected: ['goal', 'tunnelB', 'corridorA', 'hub']")
    print("  actual:  ", pf.solve("goal", "hub"))
