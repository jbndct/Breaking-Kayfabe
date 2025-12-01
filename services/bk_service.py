from models.bk_models import Wrestler
from repositories.bk_repo import WrestlerRepository, MoveRepository, MatchRepository

class WrestlerService:
    def __init__(self):
        self.wrestler_repo = WrestlerRepository()
        self.move_repo = MoveRepository()
        # 2. Initialize it here
        self.match_repo = MatchRepository()

    # --- WRESTLERS ---
    def add_wrestler(self, name, popularity):
        if not name: raise ValueError("Name required")
        w = Wrestler(wrestler_name=name, wrestler_popularity=popularity)
        self.wrestler_repo.create(w)

    def update_wrestler(self, w_id, name, popularity):
        if not name: raise ValueError("Name required")
        w = Wrestler(wrestler_id=w_id, wrestler_name=name, wrestler_popularity=popularity)
        self.wrestler_repo.update(w)

    def delete_wrestler(self, w_id):
        self.wrestler_repo.delete(w_id)

    def list_wrestlers(self):
        return self.wrestler_repo.get_all()
    
    def get_match_history(self):
        return self.match_repo.get_all()
    
    def update_match(self, match_id, w_a_id, w_b_id, script_lines, rating):
        log_text = "\n".join(script_lines)
        self.match_repo.update(match_id, w_a_id, w_b_id, log_text, rating)

    def delete_match(self, match_id):
        self.match_repo.delete(match_id)

    # --- MOVES ---
    def list_moves(self):
        return self.move_repo.get_all()

    def delete_move(self, m_id):
        self.move_repo.delete(m_id)

    def add_move(self, name, move_type, intensity, owner_id=None):
        final_intensity, final_owner = self._prepare_move_data(move_type, intensity, owner_id)
        self.move_repo.create(name, final_intensity, move_type, final_owner)

    def update_move(self, move_id, name, move_type, intensity, owner_id=None):
        final_intensity, final_owner = self._prepare_move_data(move_type, intensity, owner_id)
        self.move_repo.update(move_id, name, final_intensity, move_type, final_owner)

    def _prepare_move_data(self, move_type, intensity, owner_id):
        if move_type in ["Signature", "Finisher"]:
            if not owner_id: raise ValueError(f"{move_type} requires an owner.")
            return move_type, owner_id
        else:
            return intensity.capitalize(), None

    # --- MATCH LOGIC ---
    def get_moves_for_wrestler(self, wrestler_id):
        all_moves = self.move_repo.get_all()
        valid_moves = []
        for m in all_moves:
            # Check ownership (handled differently by Move/Signature classes)
            owner = getattr(m, 'move_owner_id', None) 
            # Include if Generic (None) OR belongs to wrestler
            if owner is None or owner == wrestler_id:
                valid_moves.append(m)
        return valid_moves

    def save_match(self, w_a_id, w_b_id, script_lines, rating):
        log_text = "\n".join(script_lines)
        # This line was failing before because match_repo wasn't initialized
        self.match_repo.create(w_a_id, w_b_id, log_text, rating)