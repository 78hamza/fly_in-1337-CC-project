from zone import Zone
from graph import Graph
from map_parser import Parser


def main():
    """
    ok now in this example we will test just by
    providing a file pathes.
    """
    print("="*50, "\n")

    try:
        file_path = input("Enter the file path: ")

        parser = Parser(file_path)
        parse_map = parser.load_parse_map()

        # let's check the data
        nb_drones = parse_map.nb_drones
        start_zone, end_zone = parse_map.start_zone, parse_map.end
        zones = parse_map.zones
        conn = parse_map.connections
        graph = Graph()


        # let's add zones
        for z in zones.values():
            graph.add_zone(z)

        # let's add edges now
        for c in conn:
            graph.add_edge(
                c.zone_a,
                c.zone_b,
                c
            )

        print("\n=== adjacency ===")
        for z, nbrs in graph.adjacency.items():
            print(f"{z}: {[n for n in nbrs.keys()]}")

        # here let's check some of values

        # 1. start/end resolve to real zones
        print("\n=== start/end ===")
        print(f"start: {start_zone} -> exists: {start_zone in zones}")
        print(f"end:   {end_zone} -> exists: {end_zone in zones}")

        # 2. bidirectionality: every edge stored both ways
        print("\n=== bidirectional check ===")
        ok = True
        for c in conn:
            a_has_b = c.zone_b in graph.adjacency.get(c.zone_a, {})
            b_has_a = c.zone_a in graph.adjacency.get(c.zone_b, {})
            if not (a_has_b and b_has_a):
                print(f"MISSING DIRECTION: {c.zone_a}-{c.zone_b}")
                ok = False
        print("all edges bidirectional:", ok)

        # 3. name-keyed lookup works (the old P1 question, string edition)
        print("\n=== lookup by name ===")
        print(f"neighbors of start: {list(graph.neighbors(start_zone).keys())}")
        print("unknown zone gives:", graph.neighbors("zzz_nope"))

        # 4. entry costs visible per zone (pathfinder's future diet)
        print("\n=== entry costs ===")
        for name, z in zones.items():
            print(f"{name}: type={z.zone_type}, cost={z.entry_cost()}")

        # 5. connection capacities survived the trip
        print("\n=== link capacities ===")
        for c in conn:
            print(f"{c.zone_a}-{c.zone_b}: {c.max_link_capacity}")

    except Exception as e:
        print(e)


if __name__ == "__main__":
    main()
