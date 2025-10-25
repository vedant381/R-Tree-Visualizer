import matplotlib.pyplot as plt
import matplotlib.patches as patches
import imageio
import io
from rtree import RTree, Point

def create_insertion_animation(points, output_path="output/insertion_animation.gif"):
    """
    Creates an animated GIF of the R-Tree insertion process.
    """
    tree = RTree()
    frames = []

    # Determine plot limits from all points
    if not points:
        min_x, max_x, min_y, max_y = 0, 1, 0, 1
    else:
        min_x = min(p.x for p in points) - 1
        max_x = max(p.x for p in points) + 1
        min_y = min(p.y for p in points) - 1
        max_y = max(p.y for p in points) + 1

    fig, ax = plt.subplots(1)
    ax.set_aspect('equal', adjustable='box')

    for i, point in enumerate(points):
        tree.insert(point)
        
        # Draw frame
        ax.clear()
        ax.set_xlim(min_x, max_x)
        ax.set_ylim(min_y, max_y)
        _plot_node_for_anim(ax, tree.root, 0)
        ax.set_title(f"R-Tree Insertion: Step {i+1}")

        # Save frame to buffer
        buf = io.BytesIO()
        fig.savefig(buf, format='png')
        buf.seek(0)
        frames.append(imageio.imread(buf))
        buf.close()

    imageio.mimsave(output_path, frames, fps=1)
    plt.close()

def _plot_node_for_anim(ax, node, level):
    """Recursively plot a node and its children for animation."""
    if node.bbox is None:
        return

    colors = ['red', 'green', 'blue', 'purple', 'orange']
    color = colors[level % len(colors)]

    linewidth = 1
    alpha = 0.7

    # Special styling for the root bounding box
    if node.parent is None:
        color = 'black'
        linewidth = 2
        alpha = 0.9

    rect = patches.Rectangle(
        (node.bbox.min_x, node.bbox.min_y),
        node.bbox.max_x - node.bbox.min_x,
        node.bbox.max_y - node.bbox.min_y,
        linewidth=linewidth,
        edgecolor=color,
        facecolor='none',
        alpha=alpha
    )
    ax.add_patch(rect)

    if node.is_leaf:
        for p in node.children:
            ax.plot(p.x, p.y, 'ko', markersize=4)
    else:
        for child in node.children:
            _plot_node_for_anim(ax, child, level + 1)
