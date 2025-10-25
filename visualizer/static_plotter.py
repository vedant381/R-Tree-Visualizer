import matplotlib.pyplot as plt
import matplotlib.patches as patches
from rtree.node import Node

def plot_tree(tree, output_path="output/static_tree.png", search_rect=None, visited_nodes=None, found_points=None):
    """
    Generates a static plot of the R-Tree, with optional search visualization.
    """
    fig, ax = plt.subplots(1)
    ax.set_aspect('equal', adjustable='box')

    # Get all points to set plot limits
    all_points = _get_all_points(tree.root)
    if not all_points:
        min_x, max_x, min_y, max_y = 0, 1, 0, 1
    else:
        min_x = min(p.x for p in all_points) - 1
        max_x = max(p.x for p in all_points) + 1
        min_y = min(p.y for p in all_points) - 1
        max_y = max(p.y for p in all_points) + 1
    
    ax.set_xlim(min_x, max_x)
    ax.set_ylim(min_y, max_y)

    _plot_node(ax, tree.root, 0, visited_nodes)

    if search_rect:
        rect = patches.Rectangle(
            (search_rect.min_x, search_rect.min_y),
            search_rect.max_x - search_rect.min_x,
            search_rect.max_y - search_rect.min_y,
            linewidth=2,
            edgecolor='cyan',
            facecolor='none',
            linestyle='--'
        )
        ax.add_patch(rect)

    if found_points:
        for point in found_points:
            ax.plot(point.x, point.y, 'yo', markersize=8) # Yellow circle for found points

    plt.title("R-Tree Structure")
    plt.savefig(output_path)
    plt.close()

def _plot_node(ax, node, level, visited_nodes=None):
    """Recursively plot a node and its children."""
    if node.bbox is None:
        return

    # Define colors for different levels
    colors = ['red', 'green', 'blue', 'purple', 'orange']
    color = colors[level % len(colors)]
    linewidth = 1
    
    if visited_nodes and node in visited_nodes:
        linewidth = 2
        color = 'cyan'

    # Special styling for the root bounding box
    if node.parent is None:
        color = 'black'
        linewidth = 2

    # Draw the bounding box
    rect = patches.Rectangle(
        (node.bbox.min_x, node.bbox.min_y),
        node.bbox.max_x - node.bbox.min_x,
        node.bbox.max_y - node.bbox.min_y,
        linewidth=linewidth,
        edgecolor=color,
        facecolor='none',
        alpha=0.9 if node.parent is None else 0.7
    )
    ax.add_patch(rect)

    if node.is_leaf:
        # Plot points
        for point in node.children:
            ax.plot(point.x, point.y, 'ko', markersize=4)
    else:
        # Recursively plot children
        for child in node.children:
            _plot_node(ax, child, level + 1, visited_nodes)

def _get_all_points(node):
    """Recursively get all points in the tree."""
    if node.is_leaf:
        return node.children
    
    points = []
    for child in node.children:
        points.extend(_get_all_points(child))
    return points
