import customtkinter as ctk
import tkinter as tk
from algorithms import (calculate_entropy, calculate_avg_length, calculate_efficiency, 
                        get_huffman_coding, get_shannon_fano_coding)
from visualization import TreeDrawer

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class InputRow:
    def __init__(self, master, index, on_remove):
        self.frame = ctk.CTkFrame(master)
        self.frame.grid(row=index, column=0, padx=5, pady=2, sticky="ew")
        
        self.symbol_entry = ctk.CTkEntry(self.frame, placeholder_text="Symbol", width=100)
        self.symbol_entry.pack(side="left", padx=5)
        
        self.prob_entry = ctk.CTkEntry(self.frame, placeholder_text="Prob/Freq", width=100)
        self.prob_entry.pack(side="left", padx=5)
        
        self.remove_btn = ctk.CTkButton(self.frame, text="X", width=30, fg_color="red", hover_color="#8B0000", command=lambda: on_remove(self))
        self.remove_btn.pack(side="left", padx=5)

class CodingApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Huffman & Shannon-Fano Coding Calculator")
        self.geometry("1100x700")
        
        # Configure Grid
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Sidebar
        self.sidebar = ctk.CTkFrame(self, width=250, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        self.logo_label = ctk.CTkLabel(self.sidebar, text="Coding Calculator", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.pack(pady=20, padx=20)
        
        self.algo_label = ctk.CTkLabel(self.sidebar, text="Select Algorithm:")
        self.algo_label.pack(pady=(10, 0))
        
        self.algo_choice = ctk.CTkOptionMenu(self.sidebar, values=["Huffman Coding", "Shannon-Fano Coding"])
        self.algo_choice.pack(pady=10, padx=20)
        
        # Scrollable input frame
        self.scroll_frame = ctk.CTkScrollableFrame(self.sidebar, label_text="Symbol Data")
        self.scroll_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.input_rows = []
        self.add_row_btn = ctk.CTkButton(self.sidebar, text="+ Add Row", command=self.add_row)
        self.add_row_btn.pack(pady=5)
        
        self.calc_btn = ctk.CTkButton(self.sidebar, text="Calculate", fg_color="green", hover_color="#006400", command=self.calculate)
        self.calc_btn.pack(pady=10)
        
        self.clear_btn = ctk.CTkButton(self.sidebar, text="Clear All", fg_color="gray", command=self.clear_all)
        self.clear_btn.pack(pady=5)

        # Main Content Area
        self.content_frame = ctk.CTkFrame(self)
        self.content_frame.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_rowconfigure(1, weight=1)
        
        # Results Header
        self.results_frame = ctk.CTkFrame(self.content_frame)
        self.results_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        
        self.entropy_label = ctk.CTkLabel(self.results_frame, text="Entropy (H): -", font=ctk.CTkFont(size=14))
        self.entropy_label.grid(row=0, column=0, padx=20, pady=10)
        
        self.avg_len_label = ctk.CTkLabel(self.results_frame, text="Avg Length (L): -", font=ctk.CTkFont(size=14))
        self.avg_len_label.grid(row=0, column=1, padx=20, pady=10)
        
        self.eff_label = ctk.CTkLabel(self.results_frame, text="Efficiency (η): -", font=ctk.CTkFont(size=14))
        self.eff_label.grid(row=0, column=2, padx=20, pady=10)

        # Visualization Area
        self.canvas_frame = ctk.CTkFrame(self.content_frame)
        self.canvas_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        
        self.canvas = tk.Canvas(self.canvas_frame, bg="#1a1a1a", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        
        self.tree_drawer = TreeDrawer(self.canvas)
        
        # Initial rows
        for _ in range(3):
            self.add_row()

    def add_row(self):
        row = InputRow(self.scroll_frame, len(self.input_rows), self.remove_row)
        self.input_rows.append(row)

    def remove_row(self, row):
        if len(self.input_rows) > 1:
            row.frame.destroy()
            self.input_rows.remove(row)
            # Re-index remaining rows for grid
            for i, r in enumerate(self.input_rows):
                r.frame.grid(row=i, column=0)

    def clear_all(self):
        for row in self.input_rows:
            row.frame.destroy()
        self.input_rows = []
        self.add_row()
        self.entropy_label.configure(text="Entropy (H): -")
        self.avg_len_label.configure(text="Avg Length (L): -")
        self.eff_label.configure(text="Efficiency (η): -")
        self.tree_drawer.clear()

    def calculate(self):
        data = []
        try:
            for row in self.input_rows:
                sym = row.symbol_entry.get().strip()
                prob_str = row.prob_entry.get().strip()
                if not sym or not prob_str:
                    continue
                data.append((sym, float(prob_str)))
            
            if not data:
                return
            
            # Normalize probabilities (convert frequencies if needed)
            total = sum(d[1] for d in data)
            data = [(d[0], d[1]/total) for d in data]
            
            algo = self.algo_choice.get()
            if "Huffman" in algo:
                root, codes = get_huffman_coding(data)
            else:
                root, codes = get_shannon_fano_coding(data)
            
            # Update Metrics
            probs = [d[1] for d in data]
            syms = [d[0] for d in data]
            code_list = [codes[s] for s in syms]
            
            h = calculate_entropy(probs)
            l = calculate_avg_length(probs, code_list)
            eff = calculate_efficiency(h, l)
            
            self.entropy_label.configure(text=f"Entropy (H): {h:.4f} bits/sym")
            self.avg_len_label.configure(text=f"Avg Length (L): {l:.4f} bits/sym")
            self.eff_label.configure(text=f"Efficiency (η): {eff:.2f}%")
            
            # Draw Tree
            self.tree_drawer.draw(root)
            
        except ValueError:
            tk.messagebox.showerror("Error", "Invalid input. Please ensure probabilities/frequencies are numbers.")
        except Exception as e:
            tk.messagebox.showerror("Error", f"An error occurred: {str(e)}")

if __name__ == "__main__":
    app = CodingApp()
    app.mainloop()
