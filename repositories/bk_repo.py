from core.bk_db import DB
from models.bk_models import Wrestler, Move, Signature, Finisher

class WrestlerRepository:
    def create(self, wrestler: Wrestler):
        conn = DB.get_conn()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO wrestlers (name, popularity) VALUES (%s, %s)",
                      (wrestler.wrestler_name, wrestler.wrestler_popularity))
        conn.commit()
        conn.close()

    def update(self, wrestler: Wrestler):
        conn = DB.get_conn()
        cursor = conn.cursor()
        cursor.execute("UPDATE wrestlers SET name=%s, popularity=%s WHERE id=%s",
                      (wrestler.wrestler_name, wrestler.wrestler_popularity, wrestler.wrestler_id))
        conn.commit()
        conn.close()

    def delete(self, wrestler_id):
        conn = DB.get_conn()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM moves WHERE owner_id = %s", (wrestler_id,))
        cursor.execute("DELETE FROM wrestlers WHERE id = %s", (wrestler_id,))
        conn.commit()
        conn.close()

    def get_all(self):
        conn = DB.get_conn()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM wrestlers")
        rows = cursor.fetchall()
        conn.close()
        return [Wrestler(wrestler_id=r['id'], wrestler_name=r['name'], wrestler_popularity=r['popularity']) for r in rows]

class MoveRepository:
    def create(self, name, intensity, move_type, owner_id=None):
        conn = DB.get_conn()
        cursor = conn.cursor()
        sql = "INSERT INTO moves (name, intensity, move_type, owner_id) VALUES (%s, %s, %s, %s)"
        cursor.execute(sql, (name, intensity, move_type, owner_id))
        conn.commit()
        conn.close()

    def update(self, move_id, name, intensity, move_type, owner_id=None):
        conn = DB.get_conn()
        cursor = conn.cursor()
        sql = "UPDATE moves SET name=%s, intensity=%s, move_type=%s, owner_id=%s WHERE id=%s"
        cursor.execute(sql, (name, intensity, move_type, owner_id, move_id))
        conn.commit()
        conn.close()

    def delete(self, move_id):
        conn = DB.get_conn()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM moves WHERE id = %s", (move_id,))
        conn.commit()
        conn.close()

    def get_all(self):
        conn = DB.get_conn()
        cursor = conn.cursor(dictionary=True)
        sql = "SELECT m.*, w.name as owner_name FROM moves m LEFT JOIN wrestlers w ON m.owner_id = w.id"
        cursor.execute(sql)
        rows = cursor.fetchall()
        conn.close()
        
        moves = []
        for r in rows:
            if r['move_type'] == 'Signature':
                m = Signature(r['id'], r['name'], r['intensity'], r['owner_id'])
            elif r['move_type'] == 'Finisher':
                m = Finisher(r['id'], r['name'], r['intensity'], r['owner_id'])
            else:
                m = Move(r['id'], r['name'], r['intensity'])
            
            if r['owner_name']: m.owner_name = r['owner_name']
            moves.append(m)
        return moves
    
class MatchRepository:
    def create(self, w_a_id, w_b_id, log, rating):
        conn = DB.get_conn()
        cursor = conn.cursor()
        sql = """
            INSERT INTO matches (wrestler_a_id, wrestler_b_id, match_log, rating) 
            VALUES (%s, %s, %s, %s)
        """
        cursor.execute(sql, (w_a_id, w_b_id, log, rating))
        conn.commit()
        conn.close()

    def update(self, match_id, w_a_id, w_b_id, log, rating):
        conn = DB.get_conn()
        cursor = conn.cursor()
        sql = """
            UPDATE matches 
            SET wrestler_a_id=%s, wrestler_b_id=%s, match_log=%s, rating=%s 
            WHERE id=%s
        """
        cursor.execute(sql, (w_a_id, w_b_id, log, rating, match_id))
        conn.commit()
        conn.close()

    def delete(self, match_id):
        conn = DB.get_conn()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM matches WHERE id = %s", (match_id,))
        conn.commit()
        conn.close()

    def get_all(self):
        conn = DB.get_conn()
        cursor = conn.cursor(dictionary=True)
        sql = """
            SELECT m.id, m.match_log, m.rating, m.date, m.wrestler_a_id, m.wrestler_b_id,
                   wa.name as wrestler_a, 
                   wb.name as wrestler_b
            FROM matches m
            JOIN wrestlers wa ON m.wrestler_a_id = wa.id
            JOIN wrestlers wb ON m.wrestler_b_id = wb.id
            ORDER BY m.date DESC
        """
        cursor.execute(sql)
        rows = cursor.fetchall()
        conn.close()
        return rows