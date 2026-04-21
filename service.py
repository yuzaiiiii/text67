from datetime import datetime, timedelta
from typing import List, Dict, Optional
from database import DatabaseManager

class ExpiryStatus:
    EXPIRED = "已过期"
    EXPIRES_SOON = "即将过期"
    NORMAL = "正常"
    
    COLORS = {
        EXPIRED: "#E74C3C",
        EXPIRES_SOON: "#F39C12",
        NORMAL: "#2ECC71"
    }

class IngredientService:
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.expiry_warning_days = 7
    
    def get_expiry_status(self, expiry_date_str: str) -> Dict:
        try:
            expiry_date = datetime.strptime(expiry_date_str, "%Y-%m-%d").date()
            today = datetime.now().date()
            days_until_expiry = (expiry_date - today).days
            
            if days_until_expiry < 0:
                status = ExpiryStatus.EXPIRED
                days_remaining = days_until_expiry
            elif days_until_expiry <= self.expiry_warning_days:
                status = ExpiryStatus.EXPIRES_SOON
                days_remaining = days_until_expiry
            else:
                status = ExpiryStatus.NORMAL
                days_remaining = days_until_expiry
            
            return {
                "status": status,
                "days_remaining": days_remaining,
                "color": ExpiryStatus.COLORS[status]
            }
        except ValueError:
            return {
                "status": ExpiryStatus.NORMAL,
                "days_remaining": 0,
                "color": ExpiryStatus.COLORS[ExpiryStatus.NORMAL]
            }
    
    def get_ingredients_with_status(self, category_id: Optional[int] = None) -> List[Dict]:
        ingredients = self.db_manager.get_all_ingredients(category_id)
        for ingredient in ingredients:
            expiry_info = self.get_expiry_status(ingredient["expiry_date"])
            ingredient.update(expiry_info)
        return ingredients
    
    def search_ingredients_with_status(self, keyword: str) -> List[Dict]:
        ingredients = self.db_manager.search_ingredients(keyword)
        for ingredient in ingredients:
            expiry_info = self.get_expiry_status(ingredient["expiry_date"])
            ingredient.update(expiry_info)
        return ingredients
    
    def get_expired_ingredients(self) -> List[Dict]:
        all_ingredients = self.get_ingredients_with_status()
        return [i for i in all_ingredients if i["status"] == ExpiryStatus.EXPIRED]
    
    def get_expiring_soon_ingredients(self) -> List[Dict]:
        all_ingredients = self.get_ingredients_with_status()
        return [i for i in all_ingredients if i["status"] == ExpiryStatus.EXPIRES_SOON]
    
    def add_ingredient(self, name: str, purchase_date: str, expiry_date: str,
                       storage_location: str = "", category_id: Optional[int] = None,
                       notes: str = "") -> int:
        return self.db_manager.add_ingredient(
            name, purchase_date, expiry_date, storage_location, category_id, notes
        )
    
    def update_ingredient(self, ingredient_id: int, name: str, purchase_date: str,
                          expiry_date: str, storage_location: str = "",
                          category_id: Optional[int] = None, notes: str = "") -> bool:
        return self.db_manager.update_ingredient(
            ingredient_id, name, purchase_date, expiry_date, 
            storage_location, category_id, notes
        )
    
    def delete_ingredient(self, ingredient_id: int) -> bool:
        return self.db_manager.delete_ingredient(ingredient_id)
    
    def get_all_categories(self) -> List[Dict]:
        return self.db_manager.get_all_categories()
    
    def add_category(self, name: str, color: str = "#000000") -> int:
        return self.db_manager.add_category(name, color)
    
    def update_category(self, category_id: int, name: str, color: str) -> bool:
        return self.db_manager.update_category(category_id, name, color)
    
    def delete_category(self, category_id: int) -> bool:
        return self.db_manager.delete_category(category_id)
    
    def get_statistics(self) -> Dict:
        all_ingredients = self.get_ingredients_with_status()
        
        expired_count = sum(1 for i in all_ingredients if i["status"] == ExpiryStatus.EXPIRED)
        expiring_soon_count = sum(1 for i in all_ingredients if i["status"] == ExpiryStatus.EXPIRES_SOON)
        normal_count = sum(1 for i in all_ingredients if i["status"] == ExpiryStatus.NORMAL)
        
        categories = self.get_all_categories()
        category_counts = {}
        for cat in categories:
            cat_ingredients = self.db_manager.get_all_ingredients(cat["id"])
            category_counts[cat["name"]] = len(cat_ingredients)
        
        return {
            "total": len(all_ingredients),
            "expired": expired_count,
            "expiring_soon": expiring_soon_count,
            "normal": normal_count,
            "categories": category_counts
        }
