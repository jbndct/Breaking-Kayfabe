from ui.bk_main_view import MainView
from core.bk_db import DB  # Import your DB class

if __name__ == "__main__":
    # Run the setup check first
    DB.initialize_db()
    
    # Then start the app
    app = MainView()
    app.mainloop()