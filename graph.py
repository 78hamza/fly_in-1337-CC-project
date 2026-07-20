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
        connections: list[Connection],
    ) -> None:
        self.zones = []
        self.connections = connections
        self.adjacency: dict[Zone, dict[Zone, Connection]] = {}

    def add_zone(self,
        zone_name: str,
        x: int,
        y: int,
        color: str,
        max_drones: int,
        zone_type: str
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
        zone = Zone(
            zone_name,
            x,
            y,
            color,
            max_drones,
            zone_type
        )
        self.adjacency.update({zone: {}})
        self.zones.append(zone)

    def add_edge(self,
        zone_a: Zone,
        zone_b: Zone,
        max_link_capacity: int
    ) -> None:
        if zone_a.name in [z.name for z in self.adjacency.keys()]:
            conn = Connection(zone_a.name, zone_b.name, max_link_capacity)
            self.adjacency[zone_a].update(
                {zone_b: conn}
            )

        elif zone_b.name in [z.name for z in self.adjacency.keys()]:
            conn = Connection(zone_b.name, zone_a.name, max_link_capacity)
            self.adjacency[zone_b].update(
                {zone_a: conn}
            )
            # print(f"{self.adjacency[zone_b]} edged with {self.adjacency[zone_a]}")
        else:
            print("something wrong happened !")
            return None

    def neighbors(self,
                  zone: Zone
                  ) -> dict[Zone, Connection] | None:
            for z in self.adjacency.keys():
                if z.name == zone.name:
                    return self.adjacency[z]
            return {}

if __name__ == "__main__":
    if __name__ == "__main__":
        zone_data = [
            ("hub", 0, 0, "green", 1, "normal"),
            ("goal", 10, 10, "yellow", 1, "normal"),
            ("roof1", 3, 4, "red", 1, "restricted"),
            ("roof2", 6, 2, "blue", 1, "normal"),
            ("corridorA", 4, 3, "green", 2, "priority"),
            ("tunnelB", 7, 4, "red", 1, "normal"),
            ("obstacleX", 5, 5, "gray", 1, "blocked"),
        ]
        edge_data = [
            ("hub", "roof1", 1), ("hub", "corridorA", 1), ("roof1", "roof2", 1),
            ("roof2", "goal", 1), ("corridorA", "tunnelB", 2), ("tunnelB", "goal", 1),
        ]

        g = Graph([])

        for name, x, y, color, cap, ztype in zone_data:
            g.add_zone(name, x, y, color, cap, ztype)

        # # your add_edge wants Zone objects; make lookalikes by name
        # def find(name: str) -> Zone:
        #     return Zone(name, 0, 0, "none", 1, "normal")

        for a, b, cap in edge_data:
            zone_a = [z for z in g.zones if z.name == a]
            zone_b = [z for z in g.zones if z.name == b]
            g.add_edge(zone_a[0], zone_b[0], cap)

        print("=== adjacency ===")
        for z, nbrs in g.adjacency.items():
            print(f"{z.name}: {[n.name for n in nbrs.keys()]}")

        # print(list(g.adjacency.keys())[0].name)

        # print("\n=== checks ===")
        # # hub_nbrs = g.neighbors(find("hub"))
        # print("hub neighbors:", [n.name for n in hub_nbrs.keys()])
        # print("roof1 neighbors:", [n.name for n in g.neighbors(find("roof1")).keys()])
        # print("unknown zone:", g.neighbors(find("nope")))
