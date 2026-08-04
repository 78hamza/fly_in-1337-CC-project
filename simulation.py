from graph import Graph


class Simulation:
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
        return "|".join(sorted([here, target]))

    @staticmethod
    def conn_label(origin: str, dest: str) -> str:
        return "_".join([origin, dest])

    def run_one_turn(self) -> str:
        print(f"T{self.turns_count} pos={self.positions} transit={self.transit} idx={self.paths_index}")
        # landing every transit drone
        landed: dict[int, str] = {}
        for d, (origin, dest) in self.transit.items():
            landed[d] = dest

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

        link_usage: dict[str, int] = {}
        for d, (origin, dest) in self.transit.items():
            k = self.link_key(origin, dest)
            link_usage[k] = link_usage.get(k, 0) + 1

        accepted: dict[int, str] = {}
        took_off: dict[int, str] = {}
        for d in sorted(intended):
            here = self.positions[d]
            target = intended[d]
            zone = self.graph.zones[target]

            k = self.link_key(here, target)
            conn = self.graph.adjacency[here][target]
            if link_usage.get(k, 0) + 1 > conn.max_link_capacity:
                occupency[here] = occupency.get(here, 0) + 1
                continue  # link is full continue

            zone_max_drones = zone.get_max_drones()
            if occupency.get(target, 0) + 1 > zone_max_drones:
                occupency[here] = occupency.get(here, 0) + 1
                continue

            link_usage[k] = link_usage.get(k, 0) + 1
            occupency[target] = occupency.get(target, 0) + 1

            # now we check the zone type, for restricted zone we have 2 turns
            if zone._zone_type.lower() == "restricted":
                took_off[d] = self.conn_label(here, target)
                self.transit[d] = (here, target)
            else:
                accepted[d] = target

        print(f"  intended={intended} accepted={accepted} took_off={took_off} occ={occupency}")

        # apply
        for d, dest in landed.items():
            self.positions[d] = dest
            self.paths_index[d] += 1
            del self.transit[d]

        for d, zone_name in accepted.items():
            self.positions[d] = zone_name
            self.paths_index[d] += 1

        # drone in took_off
        parts: list[str] = []
        accepted_keys = [k for k in accepted.keys()]
        landed_keys = [k for k in landed]
        transit_keys = [k for k in self.transit.keys()]

        movers: list[int] = sorted(
            accepted_keys + landed_keys + transit_keys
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
        if len(self.transit) > 0:
            return False
        for d in self.positions:
            if self.positions[d] != self.end:
                return False
        return True

    def run(self) -> list[str]:
        while not self.all_delivered:
            if self.turns_count >= self.max_turns_bare:
                raise ValueError(
                    "Exceed max turns - likely deadlock."
                )
            part = self.run_one_turn()
            self.turns_line.append(part)
            self.turns_count += 1
        return self.turns_line
