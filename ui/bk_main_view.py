import tkinter as tk
from tkinter import ttk, messagebox
from controllers.bk_controller import WrestlerController

class MainView(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Breaking Kayfabe")
        self.geometry("600x750") 
        
        self.controller = WrestlerController(self)
        
        # Main Container
        self.container = tk.Frame(self)
        self.container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # State variables
        self.wrestler_map = {} 
        self.move_obj_map = {} 
        self.selected_wrestler_id = None
        self.selected_move_id = None
        
        # Radio button variable for booking
        self.attacker_var = tk.StringVar(value="A")

        self.match_logs = {} 
        self.match_data_map = {}

        self.go_home()

    def clear_frame(self):
        for widget in self.container.winfo_children():
            widget.destroy()

    def go_home(self):
        self.clear_frame()
        tk.Label(self.container, text="Breaking Kayfabe", font=("Arial", 18, "bold")).pack(pady=20)
        
        btn_kwargs = {'fill': 'x', 'pady': 5} 

        tk.Button(self.container, text="Book Match", command=self.setup_match_selection_view).pack(**btn_kwargs)
        tk.Button(self.container, text="Manage Wrestlers", command=self.setup_wrestler_view).pack(**btn_kwargs)
        tk.Button(self.container, text="Manage Moves", command=self.setup_move_view).pack(**btn_kwargs)
        tk.Button(self.container, text="Match History", command=self.setup_history_view).pack(**btn_kwargs)

    def add_back_button(self):
        tk.Button(self.container, text="<< Back to Menu", command=self.go_home).pack(side="bottom", anchor="w", pady=10)
    
    def show_message(self, msg): 
        messagebox.showinfo("Info", msg)

    def setup_match_selection_view(self):
        self.clear_frame()
        tk.Label(self.container, text="Select Combatants", font=("Arial", 14, "bold")).pack(pady=10)

        tk.Label(self.container, text="Wrestler 1:", anchor="w").pack(fill="x")
        self.wa_var = tk.StringVar()
        self.combo_wa = ttk.Combobox(self.container, textvariable=self.wa_var, state="readonly")
        self.combo_wa.pack(fill="x", pady=5)

        tk.Label(self.container, text="Wrestler 2:", anchor="w").pack(fill="x")
        self.wb_var = tk.StringVar()
        self.combo_wb = ttk.Combobox(self.container, textvariable=self.wb_var, state="readonly")
        self.combo_wb.pack(fill="x", pady=5)

        tk.Button(self.container, text="START MATCH", bg="#ddffdd", command=self.controller.start_match).pack(pady=20, fill="x")
        
        self.add_back_button()
        self.controller.load_match_selection()

    def populate_match_selection(self, w_map):
        self.wrestler_map = w_map
        names = list(w_map.keys())
        self.combo_wa['values'] = names
        self.combo_wb['values'] = names
        if len(names) > 1:
            self.combo_wa.current(0)
            self.combo_wb.current(1)

    def get_selected_match_wrestlers(self):
        name_a = self.wa_var.get()
        return self.wrestler_map[name_a], name_a

    def get_wrestler_b_data(self):
        name_b = self.wb_var.get()
        return {'id': self.wrestler_map[name_b], 'name': name_b}

    def setup_match_booking_view(self, w_a, w_b):
        self.clear_frame()
        
        header = f"{w_a['name']}  VS  {w_b['name']}"
        tk.Label(self.container, text=header, font=("Arial", 16, "bold"), fg="#333").pack(pady=(0, 15))

        tk.Label(self.container, text="Current Attacker:", anchor="w", font=("Arial", 10, "bold")).pack(fill="x")
        self.attacker_var.set("A") 
        frame_radio = tk.Frame(self.container)
        frame_radio.pack(fill="x", pady=5)
        
        tk.Radiobutton(frame_radio, text=w_a['name'], variable=self.attacker_var, value="A", 
                             command=lambda: self.controller.update_available_moves(w_a['id'])).pack(side="left", expand=True)
        tk.Radiobutton(frame_radio, text=w_b['name'], variable=self.attacker_var, value="B",
                             command=lambda: self.controller.update_available_moves(w_b['id'])).pack(side="left", expand=True)

        # 3. Move Selection
        tk.Label(self.container, text="Available Move List:", anchor="w", font=("Arial", 10, "bold")).pack(fill="x", pady=(10,0))
        self.match_move_var = tk.StringVar()
        self.combo_match_moves = ttk.Combobox(self.container, textvariable=self.match_move_var, state="readonly")
        self.combo_match_moves.pack(fill="x", pady=5)
        tk.Button(self.container, text="▼ Perform Move ▼", command=self.controller.add_match_move).pack(fill="x", pady=5)

        # 4. Scripted Move List (WITH SIDEBAR BUTTONS)
        tk.Label(self.container, text="Match Script:", anchor="w", font=("Arial", 10, "bold")).pack(fill="x", pady=(10,0))
        
        script_frame = tk.Frame(self.container)
        script_frame.pack(fill="both", expand=True)

        # Left side: The List
        cols = ("Log",)
        self.script_tree = ttk.Treeview(script_frame, columns=cols, show="headings", height=8)
        self.script_tree.heading("Log", text="Commentary Log")
        self.script_tree.column("Log", anchor="w")
        self.script_tree.pack(side="left", fill="both", expand=True)
        
        # Scrollbar for list
        scrollbar = ttk.Scrollbar(script_frame, orient="vertical", command=self.script_tree.yview)
        scrollbar.pack(side="left", fill="y")
        self.script_tree.configure(yscrollcommand=scrollbar.set)

        # Right side: Control Buttons (Up/Down/Delete)
        btn_box = tk.Frame(script_frame)
        btn_box.pack(side="right", fill="y", padx=5)
        
        tk.Button(btn_box, text="▲", width=3, command=self.controller.move_script_up).pack(pady=2)
        tk.Button(btn_box, text="▼", width=3, command=self.controller.move_script_down).pack(pady=2)
        tk.Button(btn_box, text="X", width=3, bg="#ffdddd", command=self.controller.delete_script_line).pack(pady=10)

        # 5. Rating & Save
        self.lbl_rating = tk.Label(self.container, text="Current Rating: 0 Stars", font=("Arial", 12), fg="#ff9900")
        self.lbl_rating.pack(pady=10)

        tk.Button(self.container, text="FINISH & SAVE MATCH", bg="#ddffdd", font=("Arial", 10, "bold"), command=self.controller.save_match).pack(fill="x", pady=5)
        
        self.add_back_button()

    # --- View Helpers ---
    
    def update_script_list(self, lines):
        """Refreshes the treeview with the current list of strings"""
        # Clear
        for item in self.script_tree.get_children():
            self.script_tree.delete(item)
        # Add all
        for i, line in enumerate(lines):
            # We use the index 'i' as the iid so we can track position easily
            self.script_tree.insert("", "end", iid=str(i), values=(line,))
            
        # Scroll to bottom if items added
        if lines:
            self.script_tree.yview_moveto(1)

    def get_selected_script_index(self):
        """Returns the integer index of the selected row, or None"""
        selected = self.script_tree.focus()
        if not selected: 
            return None
        return int(selected)

    def select_script_line(self, index):
        """Highlights the row at index (used after moving items)"""
        # Ensure index is string because we set iid=str(i)
        idx_str = str(index)
        if self.script_tree.exists(idx_str):
            self.script_tree.selection_set(idx_str)
            self.script_tree.focus(idx_str)

    def update_match_move_dropdown(self, moves):
        self.move_obj_map = {}
        display_list = []
        for m in moves:
            display_str = f"{m.move_name} ({m.move_level})"
            display_list.append(display_str)
            self.move_obj_map[display_str] = m
            
        self.combo_match_moves['values'] = display_list
        if display_list: self.combo_match_moves.current(0)

    def get_selected_match_move(self):
        key = self.match_move_var.get()
        return self.move_obj_map.get(key)

    def get_current_attacker_name(self):
        code = self.attacker_var.get()
        if code == "A": return self.wa_var.get()
        return self.wb_var.get()

    def add_line_to_script(self, text):
        self.script_tree.insert("", "end", values=(text,))
        self.script_tree.yview_moveto(1)

    def update_rating_display(self, rating):
        self.lbl_rating.config(text=f"Current Rating: {rating} Stars")

    # =========================================================================
    #  SECTION 2: MANAGE WRESTLERS (Vertical)
    # =========================================================================
    def setup_wrestler_view(self):
        self.clear_frame()
        self.selected_wrestler_id = None
        
        tk.Label(self.container, text="Manage Wrestlers", font=("Arial", 14, "bold")).pack(pady=(0, 10))

        # Form
        input_frame = tk.Frame(self.container)
        input_frame.pack(fill="x", pady=5)

        tk.Label(input_frame, text="Wrestler Name:", anchor="w").pack(fill="x")
        self.name_entry = tk.Entry(input_frame)
        self.name_entry.pack(fill="x", pady=(0, 5))

        tk.Label(input_frame, text="Popularity (0-100):", anchor="w").pack(fill="x")
        self.popularity_entry = tk.Entry(input_frame)
        self.popularity_entry.pack(fill="x", pady=(0, 10))

        # Actions
        btn_frame = tk.Frame(self.container)
        btn_frame.pack(fill="x", pady=5)
        
        tk.Button(btn_frame, text="Add New Wrestler", bg="#ddffdd", command=self.controller.on_add_wrestler).pack(fill="x", pady=2)
        tk.Button(btn_frame, text="Update Selected", command=self.controller.on_update_wrestler).pack(fill="x", pady=2)
        tk.Button(btn_frame, text="Delete Selected", bg="#ffdddd", command=self.controller.on_delete_wrestler).pack(fill="x", pady=2)

        # Treeview
        cols = ("ID", "Name", "Popularity")
        self.w_tree = ttk.Treeview(self.container, columns=cols, show="headings", height=8)
        for col in cols: self.w_tree.heading(col, text=col)
        self.w_tree.pack(fill="both", expand=True, pady=10)
        self.w_tree.bind("<<TreeviewSelect>>", self.on_wrestler_select)

        self.add_back_button()
        self.controller.refresh_wrestlers()

    def on_wrestler_select(self, event):
        selected = self.w_tree.focus()
        if not selected: return
        values = self.w_tree.item(selected, 'values')
        
        self.selected_wrestler_id = values[0]
        self.name_entry.delete(0, tk.END)
        self.name_entry.insert(0, values[1])
        self.popularity_entry.delete(0, tk.END)
        self.popularity_entry.insert(0, values[2])

    def display_wrestlers(self, wrestlers):
        for row in self.w_tree.get_children(): self.w_tree.delete(row)
        for w in wrestlers:
            self.w_tree.insert("", "end", values=(w.wrestler_id, w.wrestler_name, w.wrestler_popularity))

    def clear_wrestler_form(self):
        self.selected_wrestler_id = None
        self.name_entry.delete(0, tk.END)
        self.popularity_entry.delete(0, tk.END)
        self.w_tree.selection_remove(self.w_tree.selection())
    
    def get_wrestler_name(self): return self.name_entry.get()
    def get_wrestler_popularity(self): return int(self.popularity_entry.get())

    # =========================================================================
    #  SECTION 3: MANAGE MOVES (Vertical)
    # =========================================================================
    def setup_move_view(self):
        self.clear_frame()
        self.selected_move_id = None
        
        tk.Label(self.container, text="Create / Manage Moves", font=("Arial", 14, "bold")).pack(pady=(0, 10))

        # Form
        input_frame = tk.Frame(self.container)
        input_frame.pack(fill="x")

        tk.Label(input_frame, text="Move Name:", anchor="w").pack(fill="x")
        self.move_name_entry = tk.Entry(input_frame)
        self.move_name_entry.pack(fill="x", pady=(0, 5))

        tk.Label(input_frame, text="Move Type:", anchor="w").pack(fill="x")
        self.type_var = tk.StringVar()
        self.type_dropdown = ttk.Combobox(input_frame, textvariable=self.type_var, values=("Standard", "Signature", "Finisher"), state="readonly")
        self.type_dropdown.current(0)
        self.type_dropdown.pack(fill="x", pady=(0, 5))
        self.type_dropdown.bind("<<ComboboxSelected>>", self.on_type_change)

        self.dynamic_frame = tk.Frame(input_frame)
        self.dynamic_frame.pack(fill="x", pady=(0, 5))

        self.lbl_intensity = tk.Label(self.dynamic_frame, text="Intensity:", anchor="w")
        self.intensity_dropdown = ttk.Combobox(self.dynamic_frame, values=("Low", "Medium", "High"), state="readonly")
        self.intensity_dropdown.current(0)
        
        self.lbl_owner = tk.Label(self.dynamic_frame, text="Assign to Wrestler (Owner):", anchor="w")
        self.owner_var = tk.StringVar()
        self.owner_dropdown = ttk.Combobox(self.dynamic_frame, textvariable=self.owner_var, state="readonly")

        self.on_type_change(None) # Initialize layout

        # Actions
        btn_frame = tk.Frame(self.container)
        btn_frame.pack(fill="x", pady=5)
        tk.Button(btn_frame, text="Save Move", bg="#ddffdd", command=self.controller.on_add_move).pack(fill="x", pady=2)
        tk.Button(btn_frame, text="Update Selected", command=self.controller.on_update_move).pack(fill="x", pady=2)
        tk.Button(btn_frame, text="Delete Selected", bg="#ffdddd", command=self.controller.on_delete_move).pack(fill="x", pady=2)

        # Treeview
        cols = ("ID", "Name", "Type", "Details")
        self.m_tree = ttk.Treeview(self.container, columns=cols, show="headings", height=8)
        for col in cols: self.m_tree.heading(col, text=col)
        self.m_tree.column("ID", width=30, anchor="center")
        self.m_tree.pack(fill="both", expand=True, pady=10)
        self.m_tree.bind("<<TreeviewSelect>>", self.on_move_select)

        self.add_back_button()
        self.controller.refresh_moves()

    def on_type_change(self, event):
        move_type = self.type_var.get()
        for widget in self.dynamic_frame.winfo_children():
            widget.pack_forget()

        if move_type == "Standard":
            self.lbl_intensity.pack(fill="x")
            self.intensity_dropdown.pack(fill="x")
        else:
            self.lbl_owner.pack(fill="x")
            self.owner_dropdown.pack(fill="x")

    def on_move_select(self, event):
        selected = self.m_tree.focus()
        if not selected: return
        values = self.m_tree.item(selected, 'values') 
        
        self.selected_move_id = values[0]
        self.move_name_entry.delete(0, tk.END)
        self.move_name_entry.insert(0, values[1])
        self.type_dropdown.set(values[2])
        self.on_type_change(None) 
        
        if values[2] == "Standard":
            self.intensity_dropdown.set(values[3])
        else:
            owner_name = values[3].replace("Owner: ", "")
            self.owner_dropdown.set(owner_name)

    def display_moves(self, moves):
        for row in self.m_tree.get_children(): self.m_tree.delete(row)
        for m in moves:
            if m.move_level in ["Signature", "Finisher"]:
                owner = getattr(m, 'owner_name', 'Unknown')
                info = f"Owner: {owner}"
            else:
                info = m.move_level 
            self.m_tree.insert("", "end", values=(m.move_id, m.move_name, m.move_level if m.move_level in ["Signature", "Finisher"] else "Standard", info))

    def update_wrestler_dropdown(self, wrestler_map):
        self.wrestler_map = wrestler_map
        self.owner_dropdown['values'] = list(wrestler_map.keys())

    def clear_move_form(self):
        self.selected_move_id = None
        self.move_name_entry.delete(0, tk.END)
        self.m_tree.selection_remove(self.m_tree.selection())

    def get_move_data(self):
        m_type = self.type_dropdown.get()
        o_name = self.owner_dropdown.get()
        o_id = self.wrestler_map.get(o_name) if m_type != "Standard" else None
        
        return {
            "name": self.move_name_entry.get(),
            "type": m_type,
            "intensity": self.intensity_dropdown.get(),
            "owner_id": o_id
        }

    # =========================================================================
    #  SECTION 4: HISTORY (Placeholder)
    # =========================================================================
    def setup_history_view(self): 
        self.clear_frame()
        
        tk.Label(self.container, text="Match History", font=("Arial", 16, "bold")).pack(pady=(0, 10))

        # 1. The List (Treeview)
        columns = ("Matchup", "Rating", "Date")
        self.history_tree = ttk.Treeview(self.container, columns=columns, show="headings", height=8)
        
        self.history_tree.heading("Matchup", text="Matchup")
        self.history_tree.column("Matchup", width=250)
        
        self.history_tree.heading("Rating", text="Rating")
        self.history_tree.column("Rating", width=80, anchor="center")
        
        self.history_tree.heading("Date", text="Date")
        self.history_tree.column("Date", width=120, anchor="center")
        
        self.history_tree.pack(fill="x", pady=5)
        
        # Bind Click to show Details
        self.history_tree.bind("<<TreeviewSelect>>", self.on_history_select)

        # 2. The Details (Log Viewer)
        tk.Label(self.container, text="Match Script / Details:", anchor="w", font=("Arial", 10, "bold")).pack(fill="x", pady=(10, 0))
        
        self.log_text = tk.Text(self.container, height=12, width=60)
        self.log_text.pack(fill="both", expand=True, pady=5)

        self.add_back_button()
        
        # Load Data
        self.controller.refresh_match_history()

    def setup_history_view(self): 
        self.clear_frame()
        
        tk.Label(self.container, text="Match History", font=("Arial", 16, "bold")).pack(pady=(0, 10))

        # 1. The List (Treeview)
        columns = ("Matchup", "Rating", "Date")
        self.history_tree = ttk.Treeview(self.container, columns=columns, show="headings", height=10)
        
        self.history_tree.heading("Matchup", text="Matchup")
        self.history_tree.column("Matchup", width=250)
        self.history_tree.heading("Rating", text="Rating")
        self.history_tree.column("Rating", width=80, anchor="center")
        self.history_tree.heading("Date", text="Date")
        self.history_tree.column("Date", width=120, anchor="center")
        
        self.history_tree.pack(fill="x", pady=5)
        self.history_tree.bind("<<TreeviewSelect>>", self.on_history_select)

        # 2. Action Buttons (NEW)
        btn_frame = tk.Frame(self.container)
        btn_frame.pack(fill="x", pady=5)
        
        tk.Button(btn_frame, text="Edit / Resume Match", bg="#ddffdd", command=self.controller.on_edit_match).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Delete Match", bg="#ffdddd", command=self.controller.on_delete_match).pack(side="left", padx=5)

        # 3. Log Details
        tk.Label(self.container, text="Match Log:", anchor="w", font=("Arial", 10, "bold")).pack(fill="x", pady=(10, 0))
        self.log_text = tk.Text(self.container, height=10)
        self.log_text.pack(fill="both", expand=True, pady=5)

        self.add_back_button()
        self.controller.refresh_match_history()

    def display_match_history(self, matches):
        # Clear list
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)
        self.match_data_map = {}
            
        # Add rows
        for m in matches:
            matchup = f"{m['wrestler_a']} vs {m['wrestler_b']}"
            rating = f"{m['rating']} ★"
            date_str = m['date'].strftime("%Y-%m-%d %H:%M") 
            
            # Store full data for lookup
            self.match_data_map[m['id']] = m
            
            # Insert into tree
            self.history_tree.insert("", "end", iid=m['id'], values=(matchup, rating, date_str))

    def on_history_select(self, event):
        selected_id = self.history_tree.focus()
        if not selected_id: return
        
        # Retrieve full data
        m = self.match_data_map.get(int(selected_id))
        if m:
            self.log_text.delete("1.0", tk.END)
            self.log_text.insert("1.0", m['match_log'])

    def get_selected_history_match(self):
        """Helper for Controller to get the full dictionary of the selected row"""
        selected_id = self.history_tree.focus()
        if not selected_id: return None
        return self.match_data_map.get(int(selected_id))