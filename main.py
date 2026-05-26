import customtkinter as ctk
import tkinter as tk
from tkinter import ttk, messagebox
from algorithms import (calculate_entropy, calculate_avg_length, calculate_efficiency, 
                        get_huffman_coding, get_shannon_fano_coding)
from visualization import TreeDrawer

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class InputRow:
    def __init__(self, master, index, on_remove):
        self.frame = ctk.CTkFrame(master, fg_color="transparent")
        self.frame.grid(row=index, column=0, padx=2, pady=3, sticky="ew")
        self.frame.grid_columnconfigure((0, 1), weight=1)
        
        self.symbol_entry = ctk.CTkEntry(self.frame, placeholder_text="Sym", width=70, height=32)
        self.symbol_entry.grid(row=0, column=0, padx=2)
        
        self.prob_entry = ctk.CTkEntry(self.frame, placeholder_text="Prob", width=70, height=32)
        self.prob_entry.grid(row=0, column=1, padx=2)
        
        self.remove_btn = ctk.CTkButton(self.frame, text="✕", width=30, height=32, 
                                       fg_color="#444444", hover_color="#C0392B", 
                                       command=lambda: on_remove(self))
        self.remove_btn.grid(row=0, column=2, padx=2)

class CodingApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Modern Coding Theory Calculator")
        self.geometry("1300x900")
        
        self.setup_styles()
        
        # Configure Grid
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Sidebar
        self.sidebar = ctk.CTkFrame(self, width=300, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False) # Maintain width
        
        self.logo_label = ctk.CTkLabel(self.sidebar, text="CODING CALC", 
                                       font=ctk.CTkFont(size=24, weight="bold"))
        self.logo_label.pack(pady=(30, 20), padx=20)
        
        self.algo_choice = ctk.CTkOptionMenu(self.sidebar, values=["Huffman Coding", "Shannon-Fano Coding"], 
                                             command=self.on_algo_change)
        self.algo_choice.pack(pady=10, padx=20, fill="x")

        # Toggle for Tree/Table
        self.view_toggle_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.view_toggle_label = ctk.CTkLabel(self.view_toggle_frame, text="Visualization View:", font=ctk.CTkFont(size=12))
        self.view_toggle = ctk.CTkSegmentedButton(self.view_toggle_frame, values=["Tree", "Table"], 
                                                  command=self.on_view_toggle)
        self.view_toggle.set("Tree")
        
        # Scrollable input frame
        self.scroll_frame = ctk.CTkScrollableFrame(self.sidebar, label_text="Input Symbols & Data")
        self.scroll_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.input_rows = []
        self.add_row_btn = ctk.CTkButton(self.sidebar, text="+ Add New Symbol", 
                                         fg_color="#2E86C1", command=self.add_row)
        self.add_row_btn.pack(pady=5, padx=20, fill="x")
        
        self.calc_btn = ctk.CTkButton(self.sidebar, text="RUN CALCULATION", 
                                      fg_color="#27AE60", height=40, font=ctk.CTkFont(weight="bold"),
                                      command=self.calculate)
        self.calc_btn.pack(pady=10, padx=20, fill="x")
        
        self.clear_btn = ctk.CTkButton(self.sidebar, text="Reset All", fg_color="#5D6D7E", command=self.clear_all)
        self.clear_btn.pack(pady=(5, 30), padx=20, fill="x")

        # Main Content Area
        self.content_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.content_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_rowconfigure(1, weight=1)
        
        # 1. Metrics Header
        self.metrics_frame = ctk.CTkFrame(self.content_frame, height=100)
        self.metrics_frame.grid(row=0, column=0, sticky="ew", pady=(0, 15))
        self.metrics_frame.grid_columnconfigure((0,1,2), weight=1)
        
        self.entropy_label = self.create_metric_box(self.metrics_frame, "Entropy (H)", "-", 0)
        self.avg_len_label = self.create_metric_box(self.metrics_frame, "Avg Length (L)", "-", 1)
        self.eff_label = self.create_metric_box(self.metrics_frame, "Efficiency (η)", "-", 2)

        # 2. PanedWindow for Tree and Table (Fixes blocking issue)
        self.pane = tk.PanedWindow(self.content_frame, orient=tk.VERTICAL, bg="#2b2b2b", bd=0, sashwidth=4)
        self.pane.grid(row=1, column=0, sticky="nsew")
        
        # Tree visualization area
        self.viz_container = ctk.CTkFrame(self.pane)
        self.canvas = tk.Canvas(self.viz_container, bg="#1a1a1a", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.tree_drawer = TreeDrawer(self.canvas)
        
        # Results Table area
        self.table_frame = ctk.CTkFrame(self.pane)
        table_label = ctk.CTkLabel(self.table_frame, text="Codebook Results Table", font=ctk.CTkFont(weight="bold"))
        table_label.pack(pady=5)

        columns = ("symbol", "probability", "code", "length")
        self.result_table = ttk.Treeview(self.table_frame, columns=columns, show="headings", selectmode="browse")
        self.result_table.heading("symbol", text="Symbol")
        self.result_table.heading("probability", text="Prob / Freq")
        self.result_table.heading("code", text="Binary Code")
        self.result_table.heading("length", text="Length (bits)")
        self.result_table.column("symbol", anchor="center", width=80)
        self.result_table.column("probability", anchor="center", width=120)
        self.result_table.column("code", anchor="center", width=120)
        self.result_table.column("length", anchor="center", width=80)
        self.result_table.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        self.pane.add(self.viz_container, height=450)
        self.pane.add(self.table_frame, height=250)
        
        for _ in range(3):
            self.add_row()
        self.on_algo_change(self.algo_choice.get())

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", background="#2b2b2b", foreground="white", fieldbackground="#2b2b2b", borderwidth=0)
        style.configure("Treeview.Heading", background="#333333", foreground="white", relief="flat")
        style.map("Treeview", background=[('selected', '#1f538d')])

    def create_metric_box(self, master, title, value, col):
        frame = ctk.CTkFrame(master, fg_color="transparent")
        frame.grid(row=0, column=col, padx=10, pady=15)
        ctk.CTkLabel(frame, text=title, font=ctk.CTkFont(size=12), text_color="gray").pack()
        val_lbl = ctk.CTkLabel(frame, text=value, font=ctk.CTkFont(size=18, weight="bold"))
        val_lbl.pack()
        return val_lbl

    def on_algo_change(self, algo):
        if "Shannon-Fano" in algo:
            self.view_toggle_frame.pack(before=self.scroll_frame, pady=5, padx=20, fill="x")
            self.view_toggle_label.pack()
            self.view_toggle.pack(fill="x")
        else:
            self.view_toggle_frame.pack_forget()
        self.view_toggle.set("Tree")
        self.on_view_toggle("Tree")

    def on_view_toggle(self, view):
        if view == "Table" and "Shannon-Fano" in self.algo_choice.get():
            self.pane.paneconfigure(self.viz_container, height=1) # Hide tree
        else:
            self.pane.paneconfigure(self.viz_container, height=450) # Show tree

    def add_row(self):
        row = InputRow(self.scroll_frame, len(self.input_rows), self.remove_row)
        self.input_rows.append(row)

    def remove_row(self, row):
        if len(self.input_rows) > 1:
            row.frame.destroy()
            self.input_rows.remove(row)
            for i, r in enumerate(self.input_rows):
                r.frame.grid(row=i, column=0)

    def clear_all(self):
        for row in self.input_rows: row.frame.destroy()
        self.input_rows = []
        self.add_row()
        self.entropy_label.configure(text="-")
        self.avg_len_label.configure(text="-")
        self.eff_label.configure(text="-")
        self.tree_drawer.clear()
        for item in self.result_table.get_children(): self.result_table.delete(item)

    def calculate(self):
        data = []
        try:
            for row in self.input_rows:
                sym = row.symbol_entry.get().strip()
                prob = row.prob_entry.get().strip()
                if sym and prob: data.append((sym, float(prob)))
            
            if not data: return
            
            total = sum(d[1] for d in data)
            norm_data = [(d[0], d[1]/total) for d in data]
            
            algo = self.algo_choice.get()
            root, codes = get_huffman_coding(norm_data) if "Huffman" in algo else get_shannon_fano_coding(norm_data)
            
            h = calculate_entropy([d[1] for d in norm_data])
            l = calculate_avg_length([d[1] for d in norm_data], [codes[d[0]] for d in norm_data])
            self.entropy_label.configure(text=f"{h:.4f}")
            self.avg_len_label.configure(text=f"{l:.4f}")
            self.eff_label.configure(text=f"{calculate_efficiency(h, l):.2f}%")
            
            for item in self.result_table.get_children(): self.result_table.delete(item)
            for sym, prob, code in [(d[0], d[1], codes[d[0]]) for d in data]:
                self.result_table.insert("", "end", values=(sym, prob, code, len(code)))
            
            if self.view_toggle.get() == "Tree": self.tree_drawer.draw(root)
            
        except Exception as e:
            messagebox.showerror("Error", f"Check inputs: {str(e)}")

if __name__ == "__main__":
    CodingApp().mainloop()
