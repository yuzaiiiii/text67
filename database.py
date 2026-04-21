import sqlite3
from datetime import datetime
from typing import List, Dict, Optional

class DatabaseManager:
    def __init__(self, db_name: str = "ingredients.db"):
        self.db_name = db_name
        self.connection = None
        self.cursor = None
    
    def connect(self):
        if self.connection is None:
            self.connection = sqlite3.connect(self.db_name)
            self.cursor = self.connection.cursor()
    
    def disconnect(self):
        if self.connection:
            self.connection.commit()
            self.connection.close()
            self.connection = None
            self.cursor = None
    
    def create_tables(self):
        self.connect()
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                color TEXT DEFAULT '#000000'
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS ingredients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                purchase_date TEXT NOT NULL,
                expiry_date TEXT NOT NULL,
                storage_location TEXT,
                category_id INTEGER,
                notes TEXT,
                FOREIGN KEY (category_id) REFERENCES categories (id)
            )
        ''')
        
        self.cursor.execute("SELECT COUNT(*) FROM categories")
        if self.cursor.fetchone()[0] == 0:
            default_categories = [
                ("蔬菜", "#2ECC71"),
                ("水果", "#E74C3C"),
                ("肉类", "#E67E22"),
                ("海鲜", "#3498DB"),
                ("乳制品", "#F39C12"),
                ("调味品", "#9B59B6"),
                ("零食", "#1ABC9C"),
                ("饮料", "#34495E")
            ]
            self.cursor.executemany(
                "INSERT INTO categories (name, color) VALUES (?, ?)",
                default_categories
            )
        
        self.connection.commit()
        self.disconnect()
    
    def add_category(self, name: str, color: str = "#000000") -> int:
        self.connect()
        try:
            self.cursor.execute(
                "INSERT INTO categories (name, color) VALUES (?, ?)",
                (name, color)
            )
            self.connection.commit()
            category_id = self.cursor.lastrowid
            self.disconnect()
            return category_id
        except sqlite3.IntegrityError:
            self.disconnect()
            return -1
    
    def get_all_categories(self) -> List[Dict]:
        self.connect()
        self.cursor.execute("SELECT id, name, color FROM categories ORDER BY name")
        categories = []
        for row in self.cursor.fetchall():
            categories.append({
                "id": row[0],
                "name": row[1],
                "color": row[2]
            })
        self.disconnect()
        return categories
    
    def update_category(self, category_id: int, name: str, color: str) -> bool:
        self.connect()
        try:
            self.cursor.execute(
                "UPDATE categories SET name = ?, color = ? WHERE id = ?",
                (name, color, category_id)
            )
            self.connection.commit()
            success = self.cursor.rowcount > 0
            self.disconnect()
            return success
        except sqlite3.IntegrityError:
            self.disconnect()
            return False
    
    def delete_category(self, category_id: int) -> bool:
        self.connect()
        self.cursor.execute("SELECT COUNT(*) FROM ingredients WHERE category_id = ?", (category_id,))
        if self.cursor.fetchone()[0] > 0:
            self.disconnect()
            return False
        
        self.cursor.execute("DELETE FROM categories WHERE id = ?", (category_id,))
        self.connection.commit()
        success = self.cursor.rowcount > 0
        self.disconnect()
        return success
    
    def add_ingredient(self, name: str, purchase_date: str, expiry_date: str,
                       storage_location: str = "", category_id: Optional[int] = None,
                       notes: str = "") -> int:
        self.connect()
        self.cursor.execute('''
            INSERT INTO ingredients (name, purchase_date, expiry_date, storage_location, category_id, notes)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (name, purchase_date, expiry_date, storage_location, category_id, notes))
        self.connection.commit()
        ingredient_id = self.cursor.lastrowid
        self.disconnect()
        return ingredient_id
    
    def get_all_ingredients(self, category_id: Optional[int] = None) -> List[Dict]:
        self.connect()
        
        if category_id:
            self.cursor.execute('''
                SELECT i.id, i.name, i.purchase_date, i.expiry_date, 
                       i.storage_location, i.category_id, i.notes, c.name as category_name
                FROM ingredients i
                LEFT JOIN categories c ON i.category_id = c.id
                WHERE i.category_id = ?
                ORDER BY i.expiry_date
            ''', (category_id,))
        else:
            self.cursor.execute('''
                SELECT i.id, i.name, i.purchase_date, i.expiry_date, 
                       i.storage_location, i.category_id, i.notes, c.name as category_name
                FROM ingredients i
                LEFT JOIN categories c ON i.category_id = c.id
                ORDER BY i.expiry_date
            ''')
        
        ingredients = []
        for row in self.cursor.fetchall():
            ingredients.append({
                "id": row[0],
                "name": row[1],
                "purchase_date": row[2],
                "expiry_date": row[3],
                "storage_location": row[4],
                "category_id": row[5],
                "notes": row[6],
                "category_name": row[7] or "未分类"
            })
        self.disconnect()
        return ingredients
    
    def update_ingredient(self, ingredient_id: int, name: str, purchase_date: str,
                          expiry_date: str, storage_location: str = "",
                          category_id: Optional[int] = None, notes: str = "") -> bool:
        self.connect()
        self.cursor.execute('''
            UPDATE ingredients 
            SET name = ?, purchase_date = ?, expiry_date = ?, 
                storage_location = ?, category_id = ?, notes = ?
            WHERE id = ?
        ''', (name, purchase_date, expiry_date, storage_location, category_id, notes, ingredient_id))
        self.connection.commit()
        success = self.cursor.rowcount > 0
        self.disconnect()
        return success
    
    def delete_ingredient(self, ingredient_id: int) -> bool:
        self.connect()
        self.cursor.execute("DELETE FROM ingredients WHERE id = ?", (ingredient_id,))
        self.connection.commit()
        success = self.cursor.rowcount > 0
        self.disconnect()
        return success
    
    def search_ingredients(self, keyword: str) -> List[Dict]:
        self.connect()
        self.cursor.execute('''
            SELECT i.id, i.name, i.purchase_date, i.expiry_date, 
                   i.storage_location, i.category_id, i.notes, c.name as category_name
            FROM ingredients i
            LEFT JOIN categories c ON i.category_id = c.id
            WHERE i.name LIKE ? OR i.storage_location LIKE ? OR i.notes LIKE ?
            ORDER BY i.expiry_date
        ''', (f'%{keyword}%', f'%{keyword}%', f'%{keyword}%'))
        
        ingredients = []
        for row in self.cursor.fetchall():
            ingredients.append({
                "id": row[0],
                "name": row[1],
                "purchase_date": row[2],
                "expiry_date": row[3],
                "storage_location": row[4],
                "category_id": row[5],
                "notes": row[6],
                "category_name": row[7] or "未分类"
            })
        self.disconnect()
        return ingredients
