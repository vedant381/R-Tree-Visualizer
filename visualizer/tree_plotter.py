import matplotlib.pyplot as plt
import uuid

def plot_tree_structure(tree, output_path="output/tree_structure.png"):
    """
    Generates a hierarchical tree plot of the R-Tree's structure.
    """
    fig, ax = plt.subplots(figsize=(12, 8))
    ax.set_aspect('equal', adjustable='box')
    plt.axis('off')

    if tree.root is None or not tree.root.children:
        ax.text(0.5, 0.5, "Empty Tree", ha='center', va='center', transform=ax.transAxes)
        plt.savefig(output_path)
        plt.close()
        return

    # Assign unique IDs and positions to each node
    node_positions = {}
    node_labels = {}
    _assign_node_positions(tree.root, node_positions, node_labels)

    # Draw edges and nodes
    for node_id, pos in node_positions.items():
        node = _find_node_by_id(tree.root, node_id)
        if node and node.parent:
            parent_id = getattr(node.parent, '_plot_id', None)
            if parent_id in node_positions:
                parent_pos = node_positions[parent_id]
                ax.plot([pos[0], parent_pos[0]], [pos[1], parent_pos[1]], 'k-')

    for node_id, pos in node_positions.items():
        label = node_labels[node_id]
        bbox_props = dict(boxstyle="round,pad=0.3", fc="cyan" if "Leaf" in label else "lightblue", ec="b", lw=1)
        ax.text(pos[0], pos[1], label, ha="center", va="center", bbox=bbox_props)

    plt.title("R-Tree Hierarchical Structure")
    plt.savefig(output_path, bbox_inches='tight')
    plt.close()

def _assign_node_positions(node, positions, labels, x=0, y=0, x_sep=1.0, y_sep=-1.0, level_widths=None):
    """Recursively assign positions to nodes for plotting."""
    if level_widths is None:
        level_widths = {}
        _calculate_level_widths(node, 0, level_widths)

    if not hasattr(node, '_plot_id'):
        node._plot_id = str(uuid.uuid4())

    # Calculate x position based on the width of the subtree
    subtree_width = level_widths.get(node._plot_id, 1)
    x_pos = x + subtree_width / 2.0 - 0.5

    positions[node._plot_id] = (x_pos, y)
    label = "Leaf" if node.is_leaf else "Internal"
    bbox_str = ""
    if node.bbox:
        bbox_str = (f"\nBBox: ({node.bbox.min_x:.1f}, {node.bbox.min_y:.1f}), "
                    f"({node.bbox.max_x:.1f}, {node.bbox.max_y:.1f})")

    item_type = "points" if node.is_leaf else "nodes"

    points_str = ""
    if node.is_leaf:
        points_list = [f"({p.x:.1f}, {p.y:.1f})" for p in node.children]
        if points_list:
            points_str = "\nPoints: " + ", ".join(points_list)

    labels[node._plot_id] = f"{label}\n({len(node.children)} {item_type}){bbox_str}{points_str}"

    current_x = x
    if not node.is_leaf:
        for child in node.children:
            child_width = level_widths.get(getattr(child, '_plot_id', None), 1)
            _assign_node_positions(child, positions, labels, current_x, y + y_sep, x_sep, y_sep, level_widths)
            current_x += child_width

def _calculate_level_widths(node, level, level_widths):
    """Pre-calculate the width of each subtree."""
    if not hasattr(node, '_plot_id'):
        node._plot_id = str(uuid.uuid4())
    
    if node.is_leaf:
        level_widths[node._plot_id] = 1
        return 1
    
    width = sum(_calculate_level_widths(child, level + 1, level_widths) for child in node.children)
    level_widths[node._plot_id] = width
    return width

def _find_node_by_id(node, target_id):
    """Find a node in the tree by its temporary plot ID."""
    if hasattr(node, '_plot_id') and node._plot_id == target_id:
        return node
    if not node.is_leaf:
        for child in node.children:
            found = _find_node_by_id(child, target_id)
            if found:
                return found
    return None
