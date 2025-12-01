from mysql.connector import pooling

class DB:
  _pool = pooling.MySQLConnectionPool(
    pool_size = 5,
    host="localhost",
    user="root",
    password="",
    database="wrestling_booker"
  )

  @staticmethod
  def get_conn():
    return DB._pool.get_connection()
  
  @staticmethod
  def initialize_db():
    try:
      conn = DB.get_conn()
      cursor = conn.cursor()

      cursor.execute("""
            CREATE TABLE IF NOT EXISTS wrestlers (
                     id INT AUTO_INCREMENT PRIMARY KEY,
                     name VARCHAR(255) NOT NULL,
                     popularity INT DEFAULT 0
                     )""")
      
      cursor.execute("""
            CREATE TABLE IF NOT EXISTS moves (
                     id INT AUTO_INCREMENT PRIMARY KEY,
                     name VARCHAR(255) NOT NULL,
                     intensity VARCHAR(50),
                     move_type VARCHAR(50),
                     owner_id INT, 
                     FOREIGN KEY (owner_id) REFERENCES wrestlers(id) ON DELETE CASCADE
                     )
        """)
      
      cursor.execute("""
            CREATE TABLE IF NOT EXISTS matches (
                     id INT AUTO_INCREMENT PRIMARY KEY,
                     wrestler_a_id INT,
                     wrestler_b_id INT,
                     match_log TEXT,
                     rating FLOAT,
                     date DATETIME DEFAULT CURRENT_TIMESTAMP, 
                     FOREIGN KEY (wrestler_a_id) REFERENCES wrestlers(id) ON DELETE CASCADE,
                     FOREIGN KEY (wrestler_b_id) REFERENCES wrestlers(id) ON DELETE CASCADE
                     )
        """)
      
      conn.commit()
      conn.close()
      print("Wrestling_Booking database checks complete.")
    
    except Exception as e:
      print(f"Wrestling_Booking Database Initialization Error: {e}")