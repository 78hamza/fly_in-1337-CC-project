"""
graph.py
------------------------------------------------

This Graph module is representing the fly-in prject world,
it is a network of zones, connections and drones
"""


from zone import Zone
from connection import Connection


class Graph:
    def __init__(self,
        zones: list[Zone],
        connections: list[Connection],
    ) -> None:
        self.zones = zones
        self.connections = connections
        self.adjacency: dict[str, dict[str, Connection]] = {}

    def add_zone(self,
        zone_name: str,
        x: int,
        y: int,
        color: str,
        zone_type: str,
        max_drones: int
    ) -> None:
        """
        Add a zone into the graph dict.

        Here we can check if the zone_name is already in the graph,
        but i think i prefer to let the parser check it.
        Args:
            zone_name: str
            x: int
            y: int
            color: str
            zone_type: str,
            max_drones: int

        Returns:
            None
        """
        self.adjacency[zone_name] = {}

    def add_edge(self,
        zone_a: str,
        zone_b: str,
        max_link_capacity: int
    ) -> None:
        if zone_a in self.adjacency.keys():
            conn = Connection(zone_a, zone_b, max_link_capacity)
            self.adjacency[zone_a].update(
                {zone_b: conn}
            )
        elif zone_b in self.adjacency.keys():
            conn = Connection(zone_b, zone_a, max_link_capacity)
            self.adjacency[zone_b].update(
                {zone_a: conn}
            )
        else:
            return None
    def neighbors(self,
        zone_name: str) -> dict[str, Connection] | None:
        if zone_name not in self.adjacency.keys():
            return {}
        return self.adjacency[zone_name]

if __name__ == "__main__":
    zone_data = [
        ("hub", 0, 0, "green", "normal", 1),
        ("goal", 10, 10, "yellow", "normal", 1),
        ("roof1", 3, 4, "red", "restricted", 1),
        ("roof2", 6, 2, "blue", "normal", 1),
        ("corridorA", 4, 3, "green", "priority", 2),
        ("tunnelB", 7, 4, "red", "normal", 1),
        ("obstacleX", 5, 5, "gray", "blocked", 1),
    ]
    edge_data = [
        ("hub", "roof1", 1), ("hub", "corridorA", 2), ("roof1", "roof2", 1),
        ("roof2", "goal", 1), ("corridorA", "tunnelB", 1), ("tunnelB", "goal", 1),
    ]

    g = Graph([], [])

    for name, x, y, color, ztype, cap in zone_data:
        g.add_zone(name, x, y, color, ztype, cap)
    for a, b, z in edge_data:
        g.add_edge(a, b, z)

    # exit()
    print("=== adjacency ===")
    for zname, nbrs in g.adjacency.items():
        print(f"{zname}: {list(nbrs.keys())}")

    print("\n=== checks ===")
    print("roof1 in hub's neighbors:", "roof1" in g.neighbors("hub"))
    print("hub in roof1's neighbors:", "hub" in g.neighbors("roof1"))
    print("unknown zone:", g.neighbors("nope"))

    print("=========================================================")
    # prints the whole graph with max_link_capa att
    while (True):
        zone = str(input("enter the zone: "))

        zone_conn = []
        for conn in g.adjacency[zone].values():
            zone_conn.append(conn.max_link_capacity)

        print(
            f"Zone: {zone} - neghbors: {[n for n in g.neighbors(zone).keys()]} | conn {zone_conn}"
        )
        is_exist = str(input("keep ? (yes/no): "))

        if is_exist == "yes":
            continue
        elif is_exist == "no":
            exit(0)
