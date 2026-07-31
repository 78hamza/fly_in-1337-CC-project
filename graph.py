"""
graph.py
------------------------------------------------

This Graph module is representing the fly-in prject world,
it is a network of zones, connections and drones
"""


from zone import Zone
from connection import Connection
import logging


logger = logging.getLogger(__name__)


class Graph:
    def __init__(self) -> None:
        self.zones: dict[str, Zone] = {}
        self.adjacency: dict[str, dict[str, Connection]] = {}

    def add_zone(self, zone: Zone) -> None:
        """
        Add a zone into the graph dict.

        Here we can check if the zone_name is already in the graph,
        but i think i prefer to let the parser check it.
        Args:
            zone: :class::Zone

        Returns:
            None
        """
        self.adjacency.update({zone.name: {}})
        self.zones[zone.name] = zone

    def add_edge(self,
                 zone_a: str,
                 zone_b: str,
                 conn: Connection
                 ) -> None:
        # here we checks the zones if its is blocked we skip
        if self.zones[zone_a]._zone_type == "blocked":
            pass
        if self.zones[zone_b]._zone_type == "blocked":
            pass
        # first let's check if the two zones are created or not.
        if zone_a not in self.adjacency:
            logger.error(f"zone {zone_a} does not created yet!")
        elif zone_b not in self.adjacency:
            logger.error(f"zone {zone_b} does not created yet!")
            return None

        self.adjacency[zone_a].update({zone_b: conn})
        self.adjacency[zone_b].update({zone_a: conn})

    def neighbors(self,
                  zone: str
                  ) -> dict[str, Connection]:
        return self.adjacency.get(zone, {})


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

        g = Graph()

        for name, x, y, color, cap, ztype in zone_data:
            g.add_zone(name, x, y, color, cap, ztype)

        for a, b, cap in edge_data:
            zone_a = [z for z in g.zones if z.name == a]
            zone_b = [z for z in g.zones if z.name == b]
            g.add_edge(zone_a[0], zone_b[0], cap)

        print("=== adjacency ===")
        for z, nbrs in g.adjacency.items():
            print(f"{z.name}: {[n.name for n in nbrs.keys()]}")
