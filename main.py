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

        # print('\n', "=" * 5, " Result of the parsing ", '=' * 5, '\n')

        # print(f"nb_drones: {nb_drones}")
        # print(f"start: {start_zone}, end = {end_zone}")

        # print("zones detail")

        # for k, v in zones.items():
        #     print(f"key {k} -> ")
        #     print(f"name: {v.name},", end=" ")
        #     print(f"x: {v.x},", end=" ")
        #     print(f"y: {v.y},", end=" ")
        #     print(f"color: {v.color},", end=" ")
        #     print(f"zone_type: {v.zone_type},", end=" ")
        #     print(f"max_droens: {v.max_drones},")
        #     print("\n")

        # print("connections: ")
        # for c in conn:
        #     print(f"zone1 {c.zone_a}")
        #     print(f"zone2 {c.zone_b}")
        #     print(f"max_link_capacity {c.max_link_capacity}")
        #     print('\n')

        # graph building
        graph = Graph()

        zones_list = [z for z in zones.values()]


        # let's add zones
        for z in zones_list:
            graph.add_zone(
                z.name,
                z.x,
                z.y,
                z.color,
                z.max_drones,
                z.zone_type
            )

        # let's add edges now
        for c in conn:
            graph.add_edge(
                c.zone_a,
                c.zone_b,
                c.max_link_capacity
            )

        print("\n=== adjacency ===")
        for z, nbrs in graph.adjacency.items():
            print(f"{z.name}: {[n.name for n in nbrs.keys()]}")

    except Exception as e:
        print(e)


if __name__ == "__main__":
    main()
