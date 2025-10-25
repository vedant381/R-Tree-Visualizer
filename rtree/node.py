from .rectangle import Rectangle
from .point import Point

class Node:
    """Represents a node in the R-Tree."""
    def __init__(self, parent=None, is_leaf=True):
        self.parent = parent
        self.is_leaf = is_leaf
        self.children = []
        self.bbox = None

    def add_child(self, child):
        """Add a child to the node (either a Point or another Node)."""
        self.children.append(child)
        if self.bbox is None:
            if self.is_leaf:
                self.bbox = Rectangle(child.x, child.y, child.x, child.y)
            else: # child is a Node
                self.bbox = Rectangle(child.bbox.min_x, child.bbox.min_y, child.bbox.max_x, child.bbox.max_y)
        else:
            if self.is_leaf:
                self.bbox.expand(child)
            else: # child is a Node
                self.bbox.expand(child.bbox)

    def __repr__(self):
        return f"Node(is_leaf={self.is_leaf}, children={len(self.children)})"

    def to_dict(self, nodes, links, depth=0):
        """Recursively convert the node and its children to a dictionary representation."""
        node_id = str(id(self))
        node_repr = {
            "id": node_id,
            "name": f"Node (leaf={self.is_leaf})",
            "bbox": self.bbox.to_dict() if self.bbox else None,
            "is_leaf": self.is_leaf,
            "depth": depth,
        }
        nodes.append(node_repr)

        for child in self.children:
            child_id = str(id(child))
            links.append({"source": node_id, "target": child_id})
            if isinstance(child, Node):
                child.to_dict(nodes, links, depth + 1)
            elif isinstance(child, Point):
                nodes.append({
                    "id": child_id,
                    "name": f"Point({child.x}, {child.y})",
                    "is_point": True,
                    "x": child.x,
                    "y": child.y,
                    "depth": depth + 1,
                })
