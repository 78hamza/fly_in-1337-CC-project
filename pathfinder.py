"""
pathfinder.py
------------------------------------------------

This PathFinder module answers the question "which way?".
It runs Dijkstra over the graph, where the cost of a move is the entry
cost of the destination zone, and it can be told to ignore a set of
edges so the scheduler can look for alternative routes.
"""


from graph import Graph
import heapq


class PathFinder:
    """:class::PathFinder finds the cheapest route between two zones."""

    def __init__(self, graph: Graph) -> None:
        self.graph: Graph = graph

    def reconstruct(self, parent: dict[str, str], start: str,
                    end: str) -> list[str]:
        """
        Takes the parent dict and tries to restruct it.

        Args:
            parent: each zone mapped to the zone it was discovered from.
            start: the first zone of the route.
            end: the last zone of the route.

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

        Args:
            start: the zone to leave from.
            end: the zone to reach.
            exclude_set: edges the search must pretend do not exist.

        Returns:
            The zone names of the cheapest route, empty when there is
            no route at all.
        """
        if start not in self.graph.zones or end not in self.graph.zones:
            return []

        dist: dict[str, int] = {start: 0}
        pq: list[tuple[int, str]] = [(0, start)]
        parent: dict[str, str] = {}

        while len(pq) > 0:
            cost, current = heapq.heappop(pq)
            if current == end:
                return self.reconstruct(parent, start, end)
            # a zone can be pushed twice, only the cheapest pop counts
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

        Args:
            start: the zone to leave from.
            end: the zone to reach.

        Returns:
            The zone names of the cheapest route, empty when there is
            no route at all.
        """
        return self.solve_excluding(start, end, set())

    def path_cost(self, path: list[str]) -> int:
        """
        Give the cost in turns of a whole route.

        The first zone is skipped because a drone does not pay to be
        where it already is.

        Args:
            path: the zone names of the route.

        Returns:
            The sum of the entry costs along the route.
        """
        return sum(self.graph.zones[z].entry_cost() for z in path[1:])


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

    edge_data = [
        ("hub", "roof1"), ("hub", "corridorA"), ("roof1", "roof2"),
        ("roof2", "goal"), ("corridorA", "tunnelB"), ("tunnelB", "goal"),
    ]
    for a, b in edge_data:
        g.add_edge(a, b, Connection(a, b, 1))

    pf = PathFinder(g)

    print("TEST 1 — subject map, hub -> goal")
    print("  expected: ['hub', 'corridorA', 'tunnelB', 'goal'] cost 3")
    path = pf.solve("hub", "goal")
    print("  actual:  ", path, "cost", pf.path_cost(path))

    print("TEST 2 — same zone, hub -> hub")
    print("  expected: ['hub']")
    print("  actual:  ", pf.solve("hub", "hub"))

    print("TEST 3 — unreachable")
    g.add_zone(Zone("island", 0, 0, None, 1, "normal"))
    print("  expected: []")
    print("  actual:  ", pf.solve("hub", "island"))

    print("TEST 4 — reverse direction, goal -> hub")
    print("  expected: ['goal', 'tunnelB', 'corridorA', 'hub']")
    print("  actual:  ", pf.solve("goal", "hub"))

    print("TEST 5 — zone that was never defined")
    print("  expected: []")
    print("  actual:  ", pf.solve("hub", "ghost"))

    print("TEST 6 — excluding the cheap route forces the slow one")
    excluded = {("hub", "corridorA"), ("corridorA", "hub")}
    forced = pf.solve_excluding("hub", "goal", excluded)
    print("  expected: ['hub', 'roof1', 'roof2', 'goal'] cost 4")
    print("  actual:  ", forced, "cost", pf.path_cost(forced))
