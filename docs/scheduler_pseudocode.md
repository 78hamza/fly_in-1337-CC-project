### 1. PathFinder — add solve_excluding, refactor solve to use it

```python
FUNCTION solve_excluding(start, end, exclude_set):
    dist = {start: 0}
    parent = {}
    pq = [(0, start)]
    WHILE pq not empty:
        cost, current = heappop(pq)
        IF current == end:
            RETURN reconstruct(parent, start, end)
        IF cost > dist[current]: CONTINUE
        FOR n in graph.neighbors(current):
            IF n in exclude_set: CONTINUE        # <-- only new line
            w = graph.zones[n].entry_cost()
            new_cost = cost + w
            IF n not in dist OR new_cost < dist[n]:
                dist[n] = new_cost
                parent[n] = current
                heappush(pq, (new_cost, n))
    RETURN []

FUNCTION solve(start, end):
    RETURN solve_excluding(start, end, set())
```



### 2. Scheduler — find all disjoint paths
```python
FUNCTION find_all_disjoint_paths(pathfinder, start, end):
    paths = []
    excluded = set()
    LOOP:
        path = pathfinder.solve_excluding(start, end, excluded)
        IF path is empty: BREAK
        paths.append(path)
        FOR zone in path:
            IF zone != start AND zone != end:
                excluded.add(zone)
    IF paths is empty:
        RAISE "no route"
    RETURN paths
```


### 3. Scheduler — distribute drones across paths
```python
FUNCTION distribute_drones(paths, nb_drones):
    costs = [len(p) - 1 FOR p in paths]     # moves per path
    load  = [0] * len(paths)
    assignment = []
    FOR i FROM 0 TO nb_drones - 1:
        finish_times = [costs[j] + load[j] FOR j in range(len(paths))]
        best = index_of_min(finish_times)
        assignment.append(best)
        load[best] += 1
    RETURN assignment
```


### 4. Scheduler.assign() — wire it together
```python
FUNCTION assign():
    paths = find_all_disjoint_paths(pathfinder, start, end)
    assignment = distribute_drones(paths, nb_drones)

    positions = {}, drone_paths = {}, path_index = {}
    FOR drone_id FROM 1 TO nb_drones:
        chosen = paths[assignment[drone_id - 1]]
        positions[drone_id] = start
        drone_paths[drone_id] = chosen
        path_index[drone_id] = 0

    RETURN positions, drone_paths, path_index
```