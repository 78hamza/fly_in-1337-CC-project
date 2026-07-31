from zone import Zone


class Simulation:
    def __init__(self,
                 zones: dict[str, Zone],
                 positions: dict[int, str],
                 paths: dict[int, list[str]],
                 paths_index: dict[int, int],
                 start: str,
                 end: str
                 ) -> None:
        self.zones = zones
        self.positions = positions
        self.paths = paths
        self.paths_index = paths_index
        self.start = start
        self.end = end
        self.max_turns = 1000
        self.turns_line: list[str] = []
        self.count_turns: int = 0

    def run_one_turn(self) -> str:
        """
        Run one turn per call, needs:
        - position: dict drone_id -> current zone name.
        - paths: dict drone_id -> list of zone names (its full route).
        - path_index: dict -> how far along its path it currently is.
        - start, end: zone names.

        Returns:
            raw of drone id and drone name.
        """
        # collect intended moves
        intended: dict[int, str] = {}
        for d in self.positions.keys():
            if self.positions[d] == self.end:
                continue
            i = self.paths_index[d]
            if i + 1 < len(self.paths[d]):
                next_zone = self.paths[d][i + 1]
                intended[d] = next_zone

        # compute resulting occupancy
        tentative: dict[int, str] = {}
        for d in self.positions.keys():
            if d in intended:
                tentative[d] = intended[d]
            else:
                tentative[d] = self.positions[d]

        # count how mnay drones occupy one zone
        occupency: dict[str, int] = {}
        for d in self.positions.keys():
            if d not in intended.keys():
                z = self.positions[d]
                occupency[z] = occupency.get(z, 0) + 1

        # validate, reject overflowing moves
        accepted: dict[int, str] = {}
        for d in sorted(intended):
            target = intended[d]
            if target == self.start or target == self.end:
                accepted[d] = target
            else:
                target_max_droness = self.zones[target].get_max_drones()
                if occupency.get(target, 0) + 1 <= target_max_droness:
                    accepted[d] = target
                    occupency[target] = occupency.get(target, 0) + 1
        # apply accepted moves
        for d, zone in accepted.items():
            self.positions[d] = zone
            self.paths_index[d] = self.paths_index[d] + 1
        line_parts = []
        for d in accepted:
            line_parts.append("D" + str(d) + "-" + accepted[d])
        return " ".join(line_parts)

    @property
    def all_delivered(self) -> bool:
        for zone in self.positions.values():
            if zone != self.end:
                return False
        return True

    def run(self) -> list[str]:
        """
        Loops until all the drones delivered, using the helper
        function property:all_delivered -> bool.

        Returns:
            A list of raw data for each turn run.
        """
        while not self.all_delivered:
            if self.count_turns >= self.max_turns:
                raise ValueError(
                    f"Turn: {self.count_turns} exceed the max turns. Likely"
                    "deadlock."
                )
            self.turns_line.append(self.run_one_turn())
            self.count_turns += 1
        return self.turns_line


if __name__ == "__main__":
    def mk_zones(mid_cap: int = 1) -> dict[str, Zone]:
        return {
            "start": Zone("start", 0, 0, None, 1, "normal"),
            "mid":   Zone("mid",   1, 0, None, mid_cap, "normal"),
            "goal":  Zone("goal",  2, 0, None, 1, "normal"),
        }

    P = ["start", "mid", "goal"]

    # ---------- single-turn cases (the four that already passed) ----------
    print("A — two drones, capacity 1: lowest id wins")
    sim = Simulation(mk_zones(), {1: "start", 2: "start"},
                     {1: P, 2: P}, {1: 0, 2: 0}, "start", "goal")
    print("  expected: 'D1-mid' | {1:'mid', 2:'start'}")
    print("  actual:  ", repr(sim.run_one_turn()), "|", sim.positions)

    print("B — moving out frees space")
    sim = Simulation(mk_zones(), {1: "mid", 2: "start"},
                     {1: P, 2: P}, {1: 1, 2: 0}, "start", "goal")
    print("  expected: 'D1-goal D2-mid' | {1:'goal', 2:'mid'}")
    print("  actual:  ", repr(sim.run_one_turn()), "|", sim.positions)

    print("C — capacity 2: both fit")
    sim = Simulation(mk_zones(2), {1: "start", 2: "start"},
                     {1: P, 2: P}, {1: 0, 2: 0}, "start", "goal")
    print("  expected: 'D1-mid D2-mid' | both at mid")
    print("  actual:  ", repr(sim.run_one_turn()), "|", sim.positions)

    print("D — delivered drone ignored")
    sim = Simulation(mk_zones(), {1: "goal", 2: "start"},
                     {1: P, 2: P}, {1: 2, 2: 0}, "start", "goal")
    print("  expected: 'D2-mid' | {1:'goal', 2:'mid'}")
    print("  actual:  ", repr(sim.run_one_turn()), "|", sim.positions)

    # ---------- full-run cases (the new wrapper) ----------
    print("\nE — one drone, 2 moves")
    sim = Simulation(mk_zones(), {1: "start"}, {1: P}, {1: 0}, "start", "goal")
    lines = sim.run()
    print("  expected: ['D1-mid', 'D1-goal']  (2 turns)")
    print("  actual:  ", lines)

    print("F — three drones single-file, capacity 1")
    sim = Simulation(mk_zones(), {1: "start", 2: "start", 3: "start"},
                     {1: P, 2: P, 3: P}, {1: 0, 2: 0, 3: 0}, "start", "goal")
    lines = sim.run()
    print("  expected: 4 turns, pipe arithmetic = 2 moves + (3-1)")
    print("  actual:  ", len(lines), "turns")
    for i, ln in enumerate(lines, 1):
        print(f"    turn {i}: {ln}")

    print("\nG — start capacity exemption: 5 drones all begin at start")
    sim = Simulation(mk_zones(), {i: "start" for i in range(1, 6)},
                     {i: P for i in range(1, 6)},
                     {i: 0 for i in range(1, 6)}, "start", "goal")
    lines = sim.run()
    print("  expected: completes without error (start holds 5 despite cap 1)")
    print("  actual:  ", len(lines), "turns —", lines)

    print("\nH — end capacity exemption: all drones pile into goal")
    print("  (covered by G finishing; goal cap is 1 but 5 drones deliver)")
