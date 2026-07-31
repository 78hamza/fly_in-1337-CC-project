from zone import Zone


class Simulation:
    def __init__(self, zones: dict[str, Zone]) -> None:
        self.zones = zones

    def run_one_turn(self,
                     positions: dict[int, str],
                     paths: dict[int, list[str]],
                     path_index: dict[int, int],
                     start: str,
                     end: str
                     ) -> list[str]:

        # collect intended moves
        intended: dict[int, str] = {}
        for d in positions.keys():
            if positions[d] == end:
                continue
            i = path_index[d]
            if i < len(paths[d]):
                next_zone = paths[d][i + 1]
                intended[d] = next_zone

        # compute resulting occupancy
        tentative: dict[int, str] = {}
        for d in positions.keys():
            if d in intended:
                tentative[d] = intended[d]
            else:
                tentative[d] = positions[d]

        # count how mnay drones occupy one zone
        occupency: dict[str, int] = {}
        for d_id, zone in tentative.items():
            occupency[zone] = occupency.get(zone, 0) + 1

        # validate, reject overflowing moves
        accpeted: dict[int, str] = {}
        for d in intended:
            target = intended[d]
            target_max_droness = self.zones[zone].get_max_drones()
            if target == start or target == end:
                accpeted[d] = target
            elif occupency[zone] <= target_max_droness:
                accpeted[d] = target
            else:
                occupency[target] = occupency[target] - 1

        # apply accepted moves
        for d, zone in accpeted.items():
            positions[d] = zone
            path_index[d] = path_index[d] + 1
 
        line_parts = []
        for d in accpeted:
            line_parts.append("D" + d + "-" + accpeted[d])
        return " ".join(line_parts)