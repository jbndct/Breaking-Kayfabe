from services.bk_service import WrestlerService

class WrestlerController:
    def __init__(self, view):
        self.view = view
        self.service = WrestlerService()
        
        self.current_match_moves = []
        self.current_rating = 0.0
        self.wrestler_a = None
        self.wrestler_b = None
        self.editing_match_id = None 

    def refresh_wrestlers(self):
        wrestlers = self.service.list_wrestlers()
        self.view.display_wrestlers(wrestlers)

    def on_add_wrestler(self):
        try:
            self.service.add_wrestler(self.view.get_wrestler_name(), self.view.get_wrestler_popularity())
            self.view.show_message("Wrestler Added!")
            self.refresh_wrestlers()
            self.view.clear_wrestler_form()
        except Exception as e: self.view.show_message(f"Error: {e}")

    def on_update_wrestler(self):
        try:
            w_id = self.view.selected_wrestler_id
            if not w_id: return
            self.service.update_wrestler(w_id, self.view.get_wrestler_name(), self.view.get_wrestler_popularity())
            self.view.show_message("Wrestler Updated!")
            self.refresh_wrestlers()
            self.view.clear_wrestler_form()
        except Exception as e: self.view.show_message(f"Error: {e}")

    def on_delete_wrestler(self):
        try:
            w_id = self.view.selected_wrestler_id
            if not w_id: return
            self.service.delete_wrestler(w_id)
            self.view.show_message("Wrestler Deleted!")
            self.refresh_wrestlers()
            self.view.clear_wrestler_form()
        except Exception as e: self.view.show_message(f"Error: {e}")

    def refresh_moves(self):
        moves = self.service.list_moves()
        self.view.display_moves(moves)
        self.refresh_wrestlers_for_dropdown()

    def refresh_wrestlers_for_dropdown(self):
        wrestlers = self.service.list_wrestlers()
        w_map = {w.wrestler_name: w.wrestler_id for w in wrestlers}
        self.view.update_wrestler_dropdown(w_map)

    def on_add_move(self):
        try:
            data = self.view.get_move_data()
            self.service.add_move(data["name"], data["type"], data["intensity"], data["owner_id"])
            self.view.show_message("Move Created!")
            self.refresh_moves()
            self.view.clear_move_form()
        except Exception as e: self.view.show_message(f"Error: {e}")

    def on_update_move(self):
        try:
            if not self.view.selected_move_id: return
            data = self.view.get_move_data()
            self.service.update_move(self.view.selected_move_id, data["name"], data["type"], data["intensity"], data["owner_id"])
            self.view.show_message("Move Updated!")
            self.refresh_moves()
            self.view.clear_move_form()
        except Exception as e: self.view.show_message(f"Error: {e}")

    def on_delete_move(self):
        try:
            if not self.view.selected_move_id: return
            self.service.delete_move(self.view.selected_move_id)
            self.view.show_message("Move Deleted!")
            self.refresh_moves()
            self.view.clear_move_form()
        except Exception as e: self.view.show_message(f"Error: {e}")

    def load_match_selection(self):
        """Populate the dropdowns for the first screen"""
        wrestlers = self.service.list_wrestlers()
        w_map = {w.wrestler_name: w.wrestler_id for w in wrestlers}
        self.view.populate_match_selection(w_map)

    def start_match(self):
        try:
            wa_id, wa_name = self.view.get_selected_match_wrestlers()
            
            self.editing_match_id = None
            
            all_w = self.service.list_wrestlers()
            wa_obj = next((w for w in all_w if w.wrestler_id == wa_id), None)
            wb_data = self.view.get_wrestler_b_data()
            wb_obj = next((w for w in all_w if w.wrestler_id == wb_data['id']), None)

            self.wrestler_a = {'id': wa_id, 'name': wa_name, 'pop': wa_obj.wrestler_popularity}
            self.wrestler_b = {'id': wb_data['id'], 'name': wb_data['name'], 'pop': wb_obj.wrestler_popularity}
            
            self.current_match_moves = [] 
            self.current_rating = 0.0
            
            self.view.setup_match_booking_view(self.wrestler_a, self.wrestler_b)
            self.update_available_moves(self.wrestler_a['id']) 
            
        except Exception as e:
            self.view.show_message(f"Error starting match: {e}")

    def update_available_moves(self, attacker_id):
        moves = self.service.get_moves_for_wrestler(attacker_id)
        self.view.update_match_move_dropdown(moves)

    def add_match_move(self):
        move = self.view.get_selected_match_move()
        attacker_name = self.view.get_current_attacker_name()
        
        if not move: return

        if attacker_name == self.wrestler_a['name']:
            attacker_id = self.wrestler_a['id']
            attacker_pop = self.wrestler_a['pop']
        else:
            attacker_id = self.wrestler_b['id']
            attacker_pop = self.wrestler_b['pop']

        line_text = f"{attacker_name} performs {move.move_name} ({move.move_level})"
        
        self.current_match_moves.append({
            'log': line_text, 
            'move_obj': move,
            'attacker_id': attacker_id,
            'attacker_pop': attacker_pop
        })
        
        self.recalculate_rating()
        self.refresh_script_display()

    def recalculate_rating(self):
        total_score = 0.0
        
        usage_tracker = {}
        previous_move_data = None
        
        for index, item in enumerate(self.current_match_moves):
            move = item['move_obj']
            
            if not move:
                total_score += 1.0 # Flat rate for legacy lines
                continue

            attacker_pop = item['attacker_pop']
            attacker_id = item['attacker_id']

            pop_multiplier = 1 + (attacker_pop / 500) 
            move_score = move.excitement_value * pop_multiplier
            
            usage_key = (attacker_id, move.move_id)
            usage_count = usage_tracker.get(usage_key, 0) + 1
            usage_tracker[usage_key] = usage_count

            freq_multiplier = 1.0
            if usage_count == 2: 
                freq_multiplier = 0.5   
            elif usage_count == 3: 
                freq_multiplier = 0.1  
            elif usage_count >= 4: 
                freq_multiplier = -0.5 

            move_score *= freq_multiplier

            if previous_move_data:
                prev_move = previous_move_data['move_obj']
                prev_attacker = previous_move_data['attacker_id']
                
                if prev_move and prev_move.move_id == move.move_id and prev_attacker == attacker_id:
                    move_score *= 0.1 
            
            if previous_move_data:
                prev_move = previous_move_data['move_obj']
                prev_attacker = previous_move_data['attacker_id']

                if prev_move and prev_move.move_level == "Signature" and move.move_level == "Finisher" and prev_attacker == attacker_id:
                    move_score *= 1.5 
            
            if move.move_level == "Finisher" and index < len(self.current_match_moves) - 1:
                move_score += 5.0 
            
            total_score += (move_score * 0.2)
            previous_move_data = item

        self.current_rating = total_score
        
        display_rating = min(round(self.current_rating, 1), 5.0)
        
        if display_rating < -5.0: display_rating = -5.0

        self.view.update_rating_display(display_rating)

    def refresh_script_display(self):
        lines = [item['log'] for item in self.current_match_moves]
        self.view.update_script_list(lines)

    def delete_script_line(self):
        idx = self.view.get_selected_script_index()
        if idx is None: return

        del self.current_match_moves[idx]
        self.recalculate_rating()
        self.refresh_script_display()

    def move_script_up(self):
        idx = self.view.get_selected_script_index()
        if idx is None or idx == 0: return 

        self.current_match_moves[idx], self.current_match_moves[idx-1] = \
            self.current_match_moves[idx-1], self.current_match_moves[idx]
            
        self.recalculate_rating() 
        self.refresh_script_display()
        self.view.select_script_line(idx - 1)

    def move_script_down(self):
        idx = self.view.get_selected_script_index()
        if idx is None or idx >= len(self.current_match_moves) - 1: return

        self.current_match_moves[idx], self.current_match_moves[idx+1] = \
            self.current_match_moves[idx+1], self.current_match_moves[idx]
            
        self.recalculate_rating() 
        self.refresh_script_display()
        self.view.select_script_line(idx + 1)

    def save_match(self):
        if not self.wrestler_a or not self.wrestler_b: return
        
        final_rating = min(round(self.current_rating, 1), 5.0)
        if final_rating < 0: final_rating = 0.0
        
        final_lines = [item['log'] for item in self.current_match_moves]
        
        try:
            if self.editing_match_id:
                self.service.update_match(
                    self.editing_match_id,
                    self.wrestler_a['id'], 
                    self.wrestler_b['id'], 
                    final_lines, 
                    final_rating
                )
                self.view.show_message(f"Match Updated! Rating: {final_rating} Stars")
            else:
                self.service.save_match(
                    self.wrestler_a['id'], 
                    self.wrestler_b['id'], 
                    final_lines, 
                    final_rating
                )
                self.view.show_message(f"Match Saved! Rating: {final_rating} Stars")
                
            self.view.go_home()
        except Exception as e:
            self.view.show_message(f"Error saving match: {e}")

    def refresh_match_history(self):
        matches = self.service.get_match_history()
        self.view.display_match_history(matches)

    def on_edit_match(self):
        try:
            match_data = self.view.get_selected_history_match()
            if not match_data: 
                self.view.show_message("Please select a match to edit.")
                return

            self.editing_match_id = match_data['id']
            
            all_w = self.service.list_wrestlers()
            wa_obj = next((w for w in all_w if w.wrestler_id == match_data['wrestler_a_id']), None)
            wb_obj = next((w for w in all_w if w.wrestler_id == match_data['wrestler_b_id']), None)

            self.wrestler_a = {'id': match_data['wrestler_a_id'], 'name': match_data['wrestler_a'], 'pop': wa_obj.wrestler_popularity}
            self.wrestler_b = {'id': match_data['wrestler_b_id'], 'name': match_data['wrestler_b'], 'pop': wb_obj.wrestler_popularity}
            self.current_rating = match_data['rating']
            
            log_text = match_data['match_log']
            raw_lines = log_text.split('\n') if log_text else []
            
            self.current_match_moves = []
            for line in raw_lines:
                self.current_match_moves.append({
                    'log': line, 
                    'move_obj': None, 
                    'attacker_id': None, 
                    'attacker_pop': 0
                })
                
            self.view.setup_match_booking_view(self.wrestler_a, self.wrestler_b)
            self.view.update_rating_display(self.current_rating)
            self.update_available_moves(self.wrestler_a['id'])
            self.refresh_script_display()
                
        except Exception as e:
            self.view.show_message(f"Error editing match: {e}")

    def on_delete_match(self):
        match_data = self.view.get_selected_history_match()
        if not match_data: return
        
        try:
            self.service.delete_match(match_data['id'])
            self.view.show_message("Match Deleted.")
            self.refresh_match_history()
        except Exception as e:
            self.view.show_message(f"Error deleting: {e}")