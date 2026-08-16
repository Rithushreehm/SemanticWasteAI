import heapq


def heuristic(a, b):
    return abs(a[0]-b[0]) + abs(a[1]-b[1])


def astar(grid, start, goal):

    rows = len(grid)
    cols = len(grid[0])

    pq = []
    heapq.heappush(pq, (0, start))

    came_from = {}
    cost_so_far = {}

    came_from[start] = None
    cost_so_far[start] = 0

    directions = [
        (-1,0),
        (1,0),
        (0,-1),
        (0,1)
    ]

    while pq:

        _, current = heapq.heappop(pq)

        if current == goal:
            break

        for dx, dy in directions:

            nx = current[0] + dx
            ny = current[1] + dy

            if 0 <= nx < rows and 0 <= ny < cols:

                if grid[nx][ny] == 1:
                    continue

                next_node = (nx, ny)

                new_cost = cost_so_far[current] + 1

                if next_node not in cost_so_far or new_cost < cost_so_far[next_node]:

                    cost_so_far[next_node] = new_cost

                    priority = new_cost + heuristic(goal, next_node)

                    heapq.heappush(pq, (priority, next_node))

                    came_from[next_node] = current

    path = []

    node = goal

    while node is not None:
        path.append(node)
        node = came_from.get(node)

    path.reverse()

    return path