from .node import Node
from .point import Point
from .rectangle import Rectangle

class RTree:
    """The main R-Tree class."""
    def __init__(self, max_children=4):
        self.max_children = max_children
        self.root = Node()

    def insert(self, point):
        """Insert a point into the tree."""
        leaf = self._choose_leaf(self.root, point)
        leaf.add_child(point)

        if len(leaf.children) > self.max_children:
            self._handle_overflow(leaf)
        else:
            self._adjust_tree(leaf)
    def search(self, search_rect):
        """Search for points within a given rectangle."""
        found_points = []
        visited_nodes = []
        self._search(self.root, search_rect, found_points, visited_nodes)
        return found_points, visited_nodes

    def _search(self, node, search_rect, found_points, visited_nodes):
        """Recursively search for points in a node."""
        visited_nodes.append(node)
        if node.is_leaf:
            for point in node.children:
                if search_rect.contains_point(point):
                    found_points.append(point)
        else:
            for child in node.children:
                if child.bbox and search_rect.intersects(child.bbox):
                    self._search(child, search_rect, found_points, visited_nodes)


    def _choose_leaf(self, node, point):
        """Choose the best leaf node to insert the point."""
        if node.is_leaf:
            return node

        # Find the child that requires the minimum area increase
        best_child = min(
            node.children,
            key=lambda child: child.bbox.area_increase(point)
        )
        return self._choose_leaf(best_child, point)

    def _handle_overflow(self, node):
        """Split a node if it has too many children."""
        new_node = self._split_node(node)
        if node.parent is None:
            # The root was split, create a new root
            new_root = Node(is_leaf=False)
            new_root.add_child(node)
            new_root.add_child(new_node)
            node.parent = new_root
            new_node.parent = new_root
            self.root = new_root
        else:
            parent = node.parent
            parent.add_child(new_node)
            if len(parent.children) > self.max_children:
                self._handle_overflow(parent)
            else:
                self._adjust_tree(parent)

    def _split_node(self, node):
        """
        Split a node into two.
        This uses a simple linear split algorithm.
        """
        # Simple split: move half the children to a new node
        split_index = len(node.children) // 2
        existing_children = node.children[:split_index]
        new_node_children = node.children[split_index:]

        # Create the new node
        new_node = Node(parent=node.parent, is_leaf=node.is_leaf)

        # Re-assign children
        node.children = []
        node.bbox = None
        for child in existing_children:
            node.add_child(child)

        for child in new_node_children:
            new_node.add_child(child)

        return new_node

    def _adjust_tree(self, node):
        """Adjust the bounding boxes up the tree from the given node."""
        while node is not None:
            # The bbox is already updated in add_child, but if a split happened,
            # we need to recalculate. This is a simplification.
            # A more robust implementation would recalculate the bbox from children.
            if node.parent:
                node.parent.bbox.expand(node.bbox)
            node = node.parent

    def to_dict(self):
        """Return a dictionary representation of the tree."""
        if not self.root:
            return {"nodes": [], "links": []}
        
        nodes = []
        links = []
        self.root.to_dict(nodes, links, depth=0)
        return {"nodes": nodes, "links": links}

    def remove(self, point):
        """Remove a point from the tree."""
        leaf = self._find_leaf(self.root, point)
        if leaf and point in leaf.children:
            leaf.children.remove(point)
            self._condense_tree(leaf)
            return True
        return False

    def _find_leaf(self, node, point):
        """Find the leaf node that should contain the point."""
        if node.is_leaf:
            return node
        
        for child in node.children:
            if child.bbox.contains_point(point):
                found_leaf = self._find_leaf(child, point)
                if found_leaf:
                    return found_leaf
        return None

    def _condense_tree(self, node):
        """Adjust the tree after a deletion."""
        # This is a simplified version. A full implementation would handle underflow
        # and re-insertion of orphaned nodes.
        while node:
            if not node.children and node.parent:
                node.parent.children.remove(node)
            
            if node.children:
                node.bbox = None
                for child in node.children:
                    if node.bbox is None:
                        if isinstance(child, Point):
                            node.bbox = Rectangle(child.x, child.y, child.x, child.y)
                        else:
                            node.bbox = Rectangle(child.bbox.min_x, child.bbox.min_y, child.bbox.max_x, child.bbox.max_y)
                    else:
                        if isinstance(child, Point):
                            node.bbox.expand(child)
                        else:
                            node.bbox.expand(child.bbox)
            node = node.parent
