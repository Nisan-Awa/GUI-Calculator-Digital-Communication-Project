import tkinter as tk

class TreeDrawer:
    def __init__(self, canvas):
        self.canvas = canvas
        self.node_radius = 20
        self.vertical_spacing = 80
        self.horizontal_spacing = 40

    def clear(self):
        self.canvas.delete("all")

    def get_depth(self, node):
        if node is None:
            return 0
        return 1 + max(self.get_depth(node.left), self.get_depth(node.right))

    def draw(self, root):
        self.clear()
        if not root:
            return
        
        depth = self.get_depth(root)
        canvas_width = float(self.canvas.winfo_width())
        if canvas_width < 100: # Window might not be fully initialized
            canvas_width = 800
            
        self._draw_node(root, canvas_width / 2, 40, canvas_width / 4, 1)

    def _draw_node(self, node, x, y, dx, level):
        if node is None:
            return

        # Draw edges to children
        if node.left:
            child_x = x - dx
            child_y = y + self.vertical_spacing
            self.canvas.create_line(x, y, child_x, child_y, fill="gray", width=2)
            # Label edge with '0'
            self.canvas.create_text((x + child_x) / 2 - 10, (y + child_y) / 2, text="0", fill="cyan")
            self._draw_node(node.left, child_x, child_y, dx / 2, level + 1)
        
        if node.right:
            child_x = x + dx
            child_y = y + self.vertical_spacing
            self.canvas.create_line(x, y, child_x, child_y, fill="gray", width=2)
            # Label edge with '1'
            self.canvas.create_text((x + child_x) / 2 + 10, (y + child_y) / 2, text="1", fill="orange")
            self._draw_node(node.right, child_x, child_y, dx / 2, level + 1)

        # Draw current node
        color = "#2b2b2b" if node.symbol is None else "#1f538d"
        outline = "white" if node.symbol is None else "yellow"
        
        self.canvas.create_oval(x - self.node_radius, y - self.node_radius, 
                                x + self.node_radius, y + self.node_radius, 
                                fill=color, outline=outline, width=2)
        
        if node.symbol is not None:
            # Leaf node: show symbol and its code
            label = f"{node.symbol}\n({node.code})"
            self.canvas.create_text(x, y, text=label, fill="white", font=("Arial", 10, "bold"), justify=tk.CENTER)
        else:
            # Internal node: show total probability
            prob_label = f"{node.probability:.2f}"
            self.canvas.create_text(x, y, text=prob_label, fill="lightgray", font=("Arial", 8))
