CLASS Simulation:

    __init__(graph, positions, paths, path_index, start, end):
        self.graph       = graph            # needs .zones AND .adjacency
        self.positions   = positions        # drone_id -> zone name
        self.paths       = paths            # drone_id -> list of zone names
        self.path_index  = path_index       # drone_id -> index into its path
        self.start       = start
        self.end         = end
        self.transit     = {}               # drone_id -> (origin, destination)
        self.turn_lines  = []
        self.count_turns = 0
        self.max_turns   = 1000

    # ---------------------------------------------------------------
    STATIC FUNCTION link_key(a, b):
        RETURN "|".join(sorted([a, b]))          # bidirectional canonical id

    STATIC FUNCTION conn_label(a, b):
        RETURN a + "_" + b                       # output name for in-flight drones

    # ---------------------------------------------------------------
    FUNCTION run_one_turn() -> str:

        # ===== STEP 0: forced landings =====
        landed = {}
        FOR drone_id, (origin, dest) IN self.transit:
            landed[drone_id] = dest

        # ===== STEP 1: intended moves =====
        intended = {}
        FOR drone_id IN self.positions:
            IF drone_id IN self.transit:            CONTINUE   # airborne
            IF self.positions[drone_id] == self.end: CONTINUE   # delivered
            i = self.path_index[drone_id]
            IF i + 1 < len(self.paths[drone_id]):
                intended[drone_id] = self.paths[drone_id][i + 1]

        # ===== STEP 2: baseline occupancy =====
        occupancy = {}
        FOR drone_id IN self.positions:
            IF drone_id IN self.transit:  CONTINUE      # in a zone: no
            IF drone_id NOT IN intended:
                z = self.positions[drone_id]
                occupancy[z] = occupancy.get(z, 0) + 1
        FOR drone_id, dest IN landed:
            occupancy[dest] = occupancy.get(dest, 0) + 1

        # ===== STEP 2b: baseline link usage =====
        link_usage = {}
        FOR drone_id, (origin, dest) IN self.transit:
            k = link_key(origin, dest)
            link_usage[k] = link_usage.get(k, 0) + 1

        # ===== STEP 3: validate =====
        accepted   = {}          # drone_id -> zone (normal move, arrives now)
        took_off   = {}          # drone_id -> connection label (restricted, 2 turns)

        FOR drone_id IN sorted(intended):
            here   = self.positions[drone_id]
            target = intended[drone_id]
            zone   = self.graph.zones[target]

            # --- link capacity ---
            k    = link_key(here, target)
            conn = self.graph.adjacency[here][target]
            IF link_usage.get(k, 0) + 1 > conn.max_link_capacity:
                CONTINUE                                  # link full -> wait

            # --- zone capacity (start/end exempt) ---
            IF target != self.start AND target != self.end:
                IF occupancy.get(target, 0) + 1 > zone.max_drones:
                    CONTINUE                              # zone full -> wait

            # --- claim both resources ---
            link_usage[k]     = link_usage.get(k, 0) + 1
            occupancy[target] = occupancy.get(target, 0) + 1

            # --- restricted destinations take 2 turns ---
            IF zone.zone_type == "restricted":
                took_off[drone_id]     = conn_label(here, target)
                self.transit[drone_id] = (here, target)
            ELSE:
                accepted[drone_id] = target

        # ===== STEP 4: apply =====
        FOR drone_id, dest IN landed:
            self.positions[drone_id]  = dest
            self.path_index[drone_id] += 1
            DELETE self.transit[drone_id]

        FOR drone_id, zone_name IN accepted:
            self.positions[drone_id]  = zone_name
            self.path_index[drone_id] += 1

        # drones in took_off: position and index UNCHANGED (not arrived yet)

        # ===== STEP 5: build output line =====
        parts = []
        movers = sorted(keys of landed + accepted + took_off)
        FOR drone_id IN movers:
            IF   drone_id IN landed:    parts.append("D{id}-{landed[id]}")
            ELIF drone_id IN accepted:  parts.append("D{id}-{accepted[id]}")
            ELSE:                       parts.append("D{id}-{took_off[id]}")
        RETURN " ".join(parts)

    # ---------------------------------------------------------------
    PROPERTY all_delivered -> bool:
        IF self.transit is not empty: RETURN False       # someone still flying
        FOR zone IN self.positions.values():
            IF zone != self.end: RETURN False
        RETURN True

    FUNCTION run() -> list[str]:
        WHILE NOT self.all_delivered:
            IF self.count_turns >= self.max_turns:
                RAISE Error("exceeded max turns — likely deadlock")
            self.turn_lines.append(self.run_one_turn())
            self.count_turns += 1
        RETURN self.turn_lines