"""
simulation.py
------------------------------------------------

This Simulation module is the referee and the clock of the project.
It advances the world one turn at a time: it asks every drone where it
wants to go, checks those intentions against the zone and connection
capacities, applies only the moves that are legal, and writes the line
of output for that turn.

Waiting is never scheduled anywhere in the project. A drone waits
because this module denied its move.
"""


from graph import Graph


class Simulation:
    """:class::Simulation runs the turns and enforces the movement rules."""

    def __init__(self,
                 graph: Graph,
                 positions: dict[int, str],
                 paths: dict[int, list[str]],
                 paths_index: dict[int, int],
                 start: str,
                 end: str,
                 ) -> None:
        self.graph = graph
        self.start = start
        self.end = end
        self.positions = positions
        self.paths = paths
        self.paths_index = paths_index
        self.turns_count: int = 0
        self.turns_line: list[str] = []
        self.max_turns_bare: int = 1000
        self.transit: dict[int, tuple[str, str]] = {}

    @staticmethod
    def link_key(here: str, target: str) -> str:
        """
        Give one key for a connection whatever way it is travelled.

        Connections are bidirectional, so a drone going here to target
        and a drone going target to here are on the same physical link
        and must share one counter. Sorting the pair before joining is
        what makes both directions collide on the same key.

        Args:
            here: the zone the drone leaves.
            target: the zone the drone heads to.

        Returns:
            The canonical key of that connection.
        """
        return "|".join(sorted([here, target]))

    @staticmethod
    def conn_label(origin: str, dest: str) -> str:
        """
        Name a connection for the output line.

        The map format does not name connections, so one is built from
        the two zone names. An underscore is used because a dash is the
        separator of the map file itself.

        Args:
            origin: the zone the drone left.
            dest: the zone the drone is heading to.

        Returns:
            The label shown for a drone still in flight.
        """
        return "_".join([origin, dest])

    def run_one_turn(self) -> str:
        """
        Play exactly one simulation turn.

        Returns:
            The line of output for that turn: the drones that moved,
            space separated, waiting and delivered drones omitted.
        """
        # landing every transit drone
        # a drone in flight towards a restricted zone must arrive now,
        # it is not allowed to wait on the connection, and its slot was
        # already reserved when it took off
        landed: dict[int, str] = {}
        for d, (origin, dest) in self.transit.items():
            landed[d] = dest

        # where does every drone want to go next
        intended: dict[int, str] = {}
        for d in self.positions:
            if self.positions[d] == self.end:
                continue
            if d in self.transit:
                continue
            current_i = self.paths_index[d]
            if current_i + 1 < len(self.paths[d]):
                next_zone = self.paths[d][current_i + 1]
                intended[d] = next_zone

        # count the drones that are certain to sit in a zone when the
        # turn ends: the ones staying put and the ones landing. A drone
        # that intends to move is deliberately not counted where it is,
        # which is how leaving a zone frees its capacity for that turn.
        occupency: dict[str, int] = {}
        for d in self.positions:
            if d in self.transit:
                continue
            if d not in intended:
                z = self.positions[d]
                occupency[z] = occupency.get(z, 0) + 1

        for d in landed.keys():
            z = landed[d]
            occupency[z] = occupency.get(z, 0) + 1

        # a drone in flight occupies its connection for that turn
        link_usage: dict[str, int] = {}
        for d, (origin, dest) in self.transit.items():
            k = self.link_key(origin, dest)
            link_usage[k] = link_usage.get(k, 0) + 1

        # decide every intention, lowest drone id first so the
        # tie break is always the same
        accepted: dict[int, str] = {}
        took_off: dict[int, str] = {}
        for d in sorted(intended):
            here = self.positions[d]
            target = intended[d]

            if target not in self.graph.neighbors(here):
                raise ValueError(
                    f"drone {d} is routed from {here} to {target} "
                    "but there is no connection between them"
                )

            zone = self.graph.zones[target]

            k = self.link_key(here, target)
            conn = self.graph.adjacency[here][target]
            if link_usage.get(k, 0) + 1 > conn.max_link_capacity:
                occupency[here] = occupency.get(here, 0) + 1
                continue  # link is full continue

            # the start and the end zones have no capacity limit
            if target != self.start and target != self.end:
                zone_max_drones = zone.get_max_drones()
                if occupency.get(target, 0) + 1 > zone_max_drones:
                    occupency[here] = occupency.get(here, 0) + 1
                    continue

            link_usage[k] = link_usage.get(k, 0) + 1
            occupency[target] = occupency.get(target, 0) + 1

            # now we check the zone type, for restricted zone we have 2 turns
            if zone.zone_type.lower() == "restricted":
                took_off[d] = self.conn_label(here, target)
                self.transit[d] = (here, target)
            else:
                accepted[d] = target

        # apply
        # nothing moved before this point, the two loops above only
        # booked slots
        for d, dest in landed.items():
            self.positions[d] = dest
            self.paths_index[d] += 1
            del self.transit[d]

        for d, zone_name in accepted.items():
            self.positions[d] = zone_name
            self.paths_index[d] += 1

        # drone in took_off keep their position and their index, they
        # have not arrived anywhere yet
        parts: list[str] = []
        accepted_keys = [k for k in accepted.keys()]
        landed_keys = [k for k in landed]
        took_off_keys = [k for k in took_off.keys()]

        movers: list[int] = sorted(
            accepted_keys + landed_keys + took_off_keys
            )
        for mover in movers:
            if mover in accepted.keys():
                raw = f"D{mover}-{accepted[mover]}"
                parts.append(raw)
            elif mover in landed.keys():
                raw = f"D{mover}-{landed[mover]}"
                parts.append(raw)
            else:
                raw = f"D{mover}-{took_off[mover]}"
                parts.append(raw)

        return " ".join(parts)

    @property
    def all_delivered(self) -> bool:
        """
        Say whether the simulation is over.

        A drone in flight is not delivered even if its destination is
        the end zone, so the transit list is checked first.

        Returns:
            True when every drone sits in the end zone.
        """
        if len(self.transit) > 0:
            return False
        for d in self.positions:
            if self.positions[d] != self.end:
                return False
        return True

    def run(self) -> list[str]:
        """
        Play turns until every drone has been delivered.

        Returns:
            One line of output per turn.
        """
        while not self.all_delivered:
            if self.turns_count >= self.max_turns_bare:
                raise ValueError(
                    "Exceed max turns - likely deadlock."
                )
            part = self.run_one_turn()
            self.turns_line.append(part)
            self.turns_count += 1
        return self.turns_line


if __name__ == "__main__":
    from zone import Zone
    from connection import Connection

    def build(mid_cap: int = 1, link_cap: int = 1,
              mid_type: str = "normal") -> Graph:
        """Small start-mid-goal map used by the tests below."""
        g = Graph()
        g.add_zone(Zone("start", 0, 0, None, 1, "normal"))
        g.add_zone(Zone("mid", 1, 0, None, mid_cap, mid_type))
        g.add_zone(Zone("goal", 2, 0, None, 1, "normal"))
        g.add_edge("start", "mid", Connection("start", "mid", link_cap))
        g.add_edge("mid", "goal", Connection("mid", "goal", link_cap))
        return g

    P = ["start", "mid", "goal"]

    print("A — two drones, capacity 1: lowest id wins")
    sim = Simulation(build(), {1: "start", 2: "start"},
                     {1: list(P), 2: list(P)}, {1: 0, 2: 0},
                     "start", "goal")
    print("  expected: 'D1-mid'")
    print("  actual:  ", repr(sim.run_one_turn()), sim.positions)

    print("B — moving out frees space")
    sim = Simulation(build(), {1: "mid", 2: "start"},
                     {1: list(P), 2: list(P)}, {1: 1, 2: 0},
                     "start", "goal")
    print("  expected: 'D1-goal D2-mid'")
    print("  actual:  ", repr(sim.run_one_turn()), sim.positions)

    print("C — zone has room but the link does not")
    sim = Simulation(build(mid_cap=2, link_cap=1),
                     {1: "start", 2: "start"},
                     {1: list(P), 2: list(P)}, {1: 0, 2: 0},
                     "start", "goal")
    print("  expected: 'D1-mid' only, link capacity is 1")
    print("  actual:  ", repr(sim.run_one_turn()), sim.positions)

    print("D — restricted zone costs two turns")
    sim = Simulation(build(mid_type="restricted"), {1: "start"},
                     {1: list(P)}, {1: 0}, "start", "goal")
    print("  expected: ['D1-start_mid', 'D1-mid', 'D1-goal']")
    print("  actual:  ", sim.run())

    print("E — five drones share the start zone despite capacity 1")
    sim = Simulation(build(), {i: "start" for i in range(1, 6)},
                     {i: list(P) for i in range(1, 6)},
                     {i: 0 for i in range(1, 6)}, "start", "goal")
    lines = sim.run()
    print("  expected: 6 turns")
    print("  actual:  ", sim.turns_count, "turns", lines)
