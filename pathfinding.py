import heapq

class Node:
    def __init__(self, parent=None, position=None):
        self.parent = parent
        self.position = position
        self.g = 0
        self.h = 0
        self.f = 0

    def __eq__(self, other):
        return self.position == other.position

def astar(maze, start, end):
    """
    Returns a list of tuples as a path from the given start to the given end in the given maze
    :param maze: 2D list of 0s and 1s (0 = open, 1 = obstacle)
    :param start: (row, col) tuple
    :param end: (row, col) tuple
    :return: List of tuples [(row, col), ...] representing the path
    """

    # Create start and end node
    start_node = Node(None, start)
    start_node.g = start_node.h = start_node.f = 0
    end_node = Node(None, end)
    end_node.g = end_node.h = end_node.f = 0

    # Initialize both open and closed list
    open_list = []
    closed_list = []

    # Add the start node
    heapq.heappush(open_list, (start_node.f, 0, start_node)) # Added index 0 for tie-breaking in heap if f-values are same but Nodes aren't comparable directly in older Pythons, though valid in Python 3 with custom __eq__ it's safer to just use a wrapper or ignore. Actually, Python's heap compares the first element of tuple. If equal, tries second.
    # To be safe and simple: just store node in open_list list and sort/min manually or use wrapper. 
    # Let's use a simple list for O(N) access or just implement __lt__ for Node.
    
    # Re-doing open_list as just a list for simplicity in this snippet, 
    # or better, let's just make Node comparable.
    
    open_list = []
    open_list.append(start_node)

    iterations = 0
    max_iterations = (len(maze) * len(maze[0]) * 2) # Safety break

    while len(open_list) > 0:
        iterations += 1
        
        # Get the current node
        current_node = open_list[0]
        current_index = 0
        for index, item in enumerate(open_list):
            if item.f < current_node.f:
                current_node = item
                current_index = index

        # Pop current off open list, add to closed list
        open_list.pop(current_index)
        closed_list.append(current_node)

        # Found the goal
        if current_node == end_node:
            path = []
            current = current_node
            while current is not None:
                path.append(current.position)
                current = current.parent
            return path[::-1] # Return reversed path

        # Generate children
        children = []
        for new_position in [(0, -1), (0, 1), (-1, 0), (1, 0)]: # Adjacent squares (no diagonals for robot safety typically)

            # Get node position
            node_position = (current_node.position[0] + new_position[0], current_node.position[1] + new_position[1])

            # Make sure within range
            if node_position[0] > (len(maze) - 1) or node_position[0] < 0 or node_position[1] > (len(maze[len(maze)-1]) -1) or node_position[1] < 0:
                continue

            # Make sure walkable terrain
            if maze[node_position[0]][node_position[1]] != 0:
                continue

            # Create new node
            new_node = Node(current_node, node_position)
            children.append(new_node)

        # Loop through children
        for child in children:

            # Child is on the closed list
            if child in closed_list:
                continue

            # Create the f, g, and h values
            child.g = current_node.g + 1
            # H: Manhattan distance to end point
            child.h = abs(child.position[0] - end_node.position[0]) + abs(child.position[1] - end_node.position[1])
            child.f = child.g + child.h

            # Child is already in the open list
            # If child is already in the open_list and this new path is not better, skip
            for open_node in open_list:
                if child == open_node and child.g >= open_node.g:
                    break
            else:
                # Add the child to the open list
                open_list.append(child)
                
    return None # No path found
