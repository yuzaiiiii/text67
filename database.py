import sqlite3
import logging
from typing import List, Dict, Optional, Any
from contextlib import contextmanager

logger = logging.getLogger(__name__)

class DatabaseError(Exception):
    pass

class DatabaseManager:
    def __init__(self, db_name: str = "ingredients.db"):
        self.db_name = db_name
        self._connection: Optional[sqlite3.Connection] = None
    
    @contextmanager
    def get_connection(self):
        conn = None
        try:
            conn = sqlite3.connect(self.db_name)
            conn.row_factory = sqlite3.Row
            yield conn
            conn.commit()
        except sqlite3.Error as e:
            if conn:
                conn.rollback()
            logger.error(f"Database error: {e}", exc_info=True)
            raise DatabaseError(f"数据库操作失败: {str(e)}") from e
        finally:
            if conn:
                conn.close()
    
    def create_tables(self) -> None:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS categories (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL UNIQUE,
                        color TEXT DEFAULT '#000000'
                    )
                ''')
                logger.debug("Categories table created/verified")
                
                cursor.execute('''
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
                logger.debug("Ingredients table created/verified")
                
                cursor.execute("SELECT COUNT(*) FROM categories")
                if cursor.fetchone()[0] == 0:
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
                    cursor.executemany(
                        "INSERT INTO categories (name, color) VALUES (?, ?)",
                        default_categories
                    )
                    logger.info("Default categories created")
                
                logger.debug("Tables created successfully")
        except DatabaseError:
            raise
        except Exception as e:
            logger.error(f"Unexpected error creating tables: {e}", exc_info=True)
            raise DatabaseError(f"创建表失败: {str(e)}") from e
    
    def add_category(self, name: str, color: str = "#000000") -> int:
        if not name or not name.strip():
            raise ValueError("分类名称不能为空")
        
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO categories (name, color) VALUES (?, ?)",
                    (name.strip(), color)
                )
                category_id = cursor.lastrowid
                logger.debug(f"Added category: {name} (ID: {category_id})")
                return category_id
        except sqlite3.IntegrityError:
            logger.warning(f"Category already exists: {name}")
            return -1
        except DatabaseError:
            raise
        except Exception as e:
            logger.error(f"Error adding category: {e}", exc_info=True)
            raise DatabaseError(f"添加分类失败: {str(e)}") from e
    
    def get_all_categories(self) -> List[Dict[str, Any]]:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT id, name, color FROM categories ORDER BY name")
                
                categories = []
                for row in cursor.fetchall():
                    categories.append({
                        "id": row["id"],
                        "name": row["name"],
                        "color": row["color"]
                    })
                
                logger.debug(f"Retrieved {len(categories)} categories")
                return categories
        except DatabaseError:
            raise
        except Exception as e:
            logger.error(f"Error getting categories: {e}", exc_info=True)
            raise DatabaseError(f"获取分类列表失败: {str(e)}") from e
    
    def update_category(self, category_id: int, name: str, color: str) -> bool:
        if not name or not name.strip():
            raise ValueError("分类名称不能为空")
        if category_id <= 0:
            raise ValueError("无效的分类ID")
        
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "UPDATE categories SET name = ?, color = ? WHERE id = ?",
                    (name.strip(), color, category_id)
                )
                success = cursor.rowcount > 0
                if success:
                    logger.debug(f"Updated category ID: {category_id}")
                else:
                    logger.warning(f"Category not found for update: {category_id}")
                return success
        except sqlite3.IntegrityError:
            logger.warning(f"Duplicate category name: {name}")
            return False
        except DatabaseError:
            raise
        except Exception as e:
            logger.error(f"Error updating category: {e}", exc_info=True)
            raise DatabaseError(f"更新分类失败: {str(e)}") from e
    
    def delete_category(self, category_id: int) -> bool:
        if category_id <= 0:
            raise ValueError("无效的分类ID")
        
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute(
                    "SELECT COUNT(*) FROM ingredients WHERE category_id = ?", 
                    (category_id,)
                )
                if cursor.fetchone()[0] > 0:
                    logger.warning(f"Cannot delete category {category_id}: has ingredients")
                    return False
                
                cursor.execute("DELETE FROM categories WHERE id = ?", (category_id,))
                success = cursor.rowcount > 0
                if success:
                    logger.debug(f"Deleted category ID: {category_id}")
                return success
        except DatabaseError:
            raise
        except Exception as e:
            logger.error(f"Error deleting category: {e}", exc_info=True)
            raise DatabaseError(f"删除分类失败: {str(e)}") from e
    
    def add_ingredient(self, name: str, purchase_date: str, expiry_date: str,
                       storage_location: str = "", category_id: Optional[int] = None,
                       notes: str = "") -> int:
        if not name or not name.strip():
            raise ValueError("食材名称不能为空")
        if not purchase_date:
            raise ValueError("采购日期不能为空")
        if not expiry_date:
            raise ValueError("保质期不能为空")
        
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO ingredients 
                    (name, purchase_date, expiry_date, storage_location, category_id, notes)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    name.strip(), 
                    purchase_date, 
                    expiry_date, 
                    storage_location.strip() if storage_location else "",
                    category_id, 
                    notes.strip() if notes else ""
                ))
                ingredient_id = cursor.lastrowid
                logger.debug(f"Added ingredient: {name} (ID: {ingredient_id})")
                return ingredient_id
        except DatabaseError:
            raise
        except Exception as e:
            logger.error(f"Error adding ingredient: {e}", exc_info=True)
            raise DatabaseError(f"添加食材失败: {str(e)}") from e
    
    def _row_to_ingredient(self, row: sqlite3.Row) -> Dict[str, Any]:
        return {
            "id": row["id"],
            "name": row["name"],
            "purchase_date": row["purchase_date"],
            "expiry_date": row["expiry_date"],
            "storage_location": row["storage_location"],
            "category_id": row["category_id"],
            "notes": row["notes"],
            "category_name": row["category_name"] or "未分类"
        }
    
    def get_all_ingredients(self, category_id: Optional[int] = None) -> List[Dict[str, Any]]:
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                base_query = '''
                    SELECT i.id, i.name, i.purchase_date, i.expiry_date, 
                           i.storage_location, i.category_id, i.notes, c.name as category_name
                    FROM ingredients i
                    LEFT JOIN categories c ON i.category_id = c.id
                '''
                
                if category_id:
                    cursor.execute(base_query + " WHERE i.category_id = ? ORDER BY i.expiry_date", (category_id,))
                else:
                    cursor.execute(base_query + " ORDER BY i.expiry_date")
                
                ingredients = [self._row_to_ingredient(row) for row in cursor.fetchall()]
                logger.debug(f"Retrieved {len(ingredients)} ingredients")
                return ingredients
        except DatabaseError:
            raise
        except Exception as e:
            logger.error(f"Error getting ingredients: {e}", exc_info=True)
            raise DatabaseError(f"获取食材列表失败: {str(e)}") from e
    
    def update_ingredient(self, ingredient_id: int, name: str, purchase_date: str,
                          expiry_date: str, storage_location: str = "",
                          category_id: Optional[int] = None, notes: str = "") -> bool:
        if ingredient_id <= 0:
            raise ValueError("无效的食材ID")
        if not name or not name.strip():
            raise ValueError("食材名称不能为空")
        if not purchase_date:
            raise ValueError("采购日期不能为空")
        if not expiry_date:
            raise ValueError("保质期不能为空")
        
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE ingredients 
                    SET name = ?, purchase_date = ?, expiry_date = ?, 
                        storage_location = ?, category_id = ?, notes = ?
                    WHERE id = ?
                ''', (
                    name.strip(), 
                    purchase_date, 
                    expiry_date,
                    storage_location.strip() if storage_location else "",
                    category_id,
                    notes.strip() if notes else "",
                    ingredient_id
                ))
                success = cursor.rowcount > 0
                if success:
                    logger.debug(f"Updated ingredient ID: {ingredient_id}")
                else:
                    logger.warning(f"Ingredient not found for update: {ingredient_id}")
                return success
        except DatabaseError:
            raise
        except Exception as e:
            logger.error(f"Error updating ingredient: {e}", exc_info=True)
            raise DatabaseError(f"更新食材失败: {str(e)}") from e
    
    def delete_ingredient(self, ingredient_id: int) -> bool:
        if ingredient_id <= 0:
            raise ValueError("无效的食材ID")
        
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM ingredients WHERE id = ?", (ingredient_id,))
                success = cursor.rowcount > 0
                if success:
                    logger.debug(f"Deleted ingredient ID: {ingredient_id}")
                else:
                    logger.warning(f"Ingredient not found for deletion: {ingredient_id}")
                return success
        except DatabaseError:
            raise
        except Exception as e:
            logger.error(f"Error deleting ingredient: {e}", exc_info=True)
            raise DatabaseError(f"删除食材失败: {str(e)}") from e
    
    def search_ingredients(self, keyword: str) -> List[Dict[str, Any]]:
        if not keyword or not keyword.strip():
            return []
        
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                search_pattern = f'%{keyword.strip()}%'
                cursor.execute('''
                    SELECT i.id, i.name, i.purchase_date, i.expiry_date, 
                           i.storage_location, i.category_id, i.notes, c.name as category_name
                    FROM ingredients i
                    LEFT JOIN categories c ON i.category_id = c.id
                    WHERE i.name LIKE ? OR i.storage_location LIKE ? OR i.notes LIKE ?
                    ORDER BY i.expiry_date
                ''', (search_pattern, search_pattern, search_pattern))
                
                ingredients = [self._row_to_ingredient(row) for row in cursor.fetchall()]
                logger.debug(f"Found {len(ingredients)} ingredients for keyword: {keyword}")
                return ingredients
        except DatabaseError:
            raise
        except Exception as e:
            logger.error(f"Error searching ingredients: {e}", exc_info=True)
            raise DatabaseError(f"搜索食材失败: {str(e)}") from e
