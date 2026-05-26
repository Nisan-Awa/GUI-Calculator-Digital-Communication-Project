import tkinter as tk

class TreeDrawer:
    def __init__(self, canvas):
        self.canvas = canvas
        self.node_radius = 22
        self.vertical_spacing = 90
        self.horizontal_spacing = 50
        self.canvas_width = 800

    def clear(self):
        self.canvas.delete("all")

    def _get_tree_structure(self, node, depth=0):
        """Pre-calculate tree structure and leaf positions."""
        if node is None:
            return []
        
        if node.left is None and node.right is None:
            # Leaf node
            pos = self.current_leaf_x
            self.current_leaf_x += 1
            node.x_pos = pos
            return [pos]
        
        left_pos = self._get_tree_structure(node.left, depth + 1)
        right_pos = self._get_tree_structure(node.right, depth + 1)
        
        all_pos = left_pos + right_pos
        if all_pos:
            node.x_pos = sum(all_pos) / len(all_pos)
        else:
            node.x_pos = 0
            
        return all_pos

    def draw(self, root):
        self.clear()
        if not root:
            return
        
        # Update canvas width
        self.canvas.update_idletasks()
        self.canvas_width = max(float(self.canvas.winfo_width()), 800)
        
        # First pass: assign x positions based on leaf index
        self.current_leaf_x = 0
        self._get_tree_structure(root)
        
        # Normalize x positions to fit canvas
        max_leaf_x = max(self.current_leaf_x - 1, 1)
        padding = 60
        scale_x = (self.canvas_width - 2 * padding) / max_leaf_x
        
        def apply_scale(node):
            if node:
                node.x_coord = padding + node.x_pos * scale_x
                apply_scale(node.left)
                apply_scale(node.right)
        
        apply_scale(root)
        
        # Second pass: Draw
        self._draw_node(root, 40)

    def _draw_node(self, node, y):
        if node is None:
            return

        x = node.x_coord

        # Draw edges to children
        if node.left:
            child_x = node.left.x_coord
            child_y = y + self.vertical_spacing
            self.canvas.create_line(x, y, child_x, child_y, fill="#555555", width=2)
            # Label edge with '0'
            self.canvas.create_text((x + child_x) / 2 - 12, (y + child_y) / 2, text="0", fill="#00ffff", font=("Arial", 10, "bold"))
            self._draw_node(node.left, child_y)
        
        if node.right:
            child_x = node.right.x_coord
            child_y = y + self.vertical_spacing
            self.canvas.create_line(x, y, child_x, child_y, fill="#555555", width=2)
            # Label edge with '1'
            self.canvas.create_text((x + child_x) / 2 + 12, (y + child_y) / 2, text="1", fill="#ff9900", font=("Arial", 10, "bold"))
            self._draw_node(node.right, child_y)

        # Draw current node
        color = "#2b2b2b" if node.symbol is None else "#1f538d"
        outline = "#aaaaaa" if node.symbol is None else "#ffd700"
        
        # Shadow effect
        self.canvas.create_oval(x - self.node_radius + 2, y - self.node_radius + 2, 
                                x + self.node_radius + 2, y + self.node_radius + 2, 
                                fill="#111111", outline="")

        self.canvas.create_oval(x - self.node_radius, y - self.node_radius, 
                                x + self.node_radius, y + self.node_radius, 
                                fill=color, outline=outline, width=2)
        
        if node.symbol is not None:
            # Leaf node: show symbol and its code
            label = f"{node.symbol}\n{node.code}"
            self.canvas.create_text(x, y, text=label, fill="white", font=("Segoe UI", 10, "bold"), justify=tk.CENTER)
        else:
            # Internal node: show total probability
            prob_label = f"{node.probability:.2f}"
            self.canvas.create_text(x, y, text=prob_label, fill="#cccccc", font=("Segoe UI", 9))
