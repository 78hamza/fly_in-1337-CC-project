"""
graph.py
------------------------------------------------

This Graph module is representing the fly-in prject world,
it is a network of zones, connections and drones
"""


from zone import Zone
from connection import Connection
from drone import Drone


class Graph:
    def __init__(self,
        zones: list[Zone],
        connections: list[Connection],
        drones: list[Drone]
    ) -> None:
        self.zones = zones
        self.connections = connections
        self.drones = drones
        self.graph: dict[str, dict[str, int]] = {}

    def add_zone(self,
        zone_name: str,
        x: int,
        y: int,
        color: str,
        zone_type: str,
        max_drones: int
    ) -> None:
        pass


    def add_edge(self,
        zone_a: str,
        zone_b: str,
        max_link_capacity: int
    ) -> Connection:
        pass

    def neighbors(self, zone_name: str) -> list[Zone]:
        pass
