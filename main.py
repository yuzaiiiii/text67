import tkinter as tk
from gui import IngredientManagerApp
from database import DatabaseManager

def main():
    db_manager = DatabaseManager()
    db_manager.create_tables()
    
    root = tk.Tk()
    app = IngredientManagerApp(root, db_manager)
    root.mainloop()

if __name__ == "__main__":
    main()
