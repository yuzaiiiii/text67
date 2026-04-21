import logging
from datetime import datetime, date
from typing import List, Dict, Optional, Any
from enum import Enum
from dataclasses import dataclass
from database import DatabaseManager

logging.basicConfig(level=logging.DEBUG, 
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                    handlers=[
                        logging.FileHandler('debug.log', encoding='utf-8'),
                        logging.StreamHandler()
                    ])
logger = logging.getLogger(__name__)

class ExpiryStatus(Enum):
    EXPIRED = "已过期"
    EXPIRES_SOON = "即将过期"
    NORMAL = "正常"
    
    @property
    def color(self) -> str:
        colors = {
            ExpiryStatus.EXPIRED: "#E74C3C",
            ExpiryStatus.EXPIRES_SOON: "#F39C12",
            ExpiryStatus.NORMAL: "#2ECC71"
        }
        return colors[self]

@dataclass
class ExpiryInfo:
    status: ExpiryStatus
    days_remaining: int
    color: str

class IngredientService:
    EXPIRY_WARNING_DAYS = 7
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
    
    def _calculate_expiry_info(self, expiry_date_str: str) -> ExpiryInfo:
        try:
            expiry_date = datetime.strptime(expiry_date_str, "%Y-%m-%d").date()
            today = date.today()
            days_until_expiry = (expiry_date - today).days
            
            if days_until_expiry < 0:
                status = ExpiryStatus.EXPIRED
            elif days_until_expiry <= self.EXPIRY_WARNING_DAYS:
                status = ExpiryStatus.EXPIRES_SOON
            else:
                status = ExpiryStatus.NORMAL
            
            return ExpiryInfo(
                status=status,
                days_remaining=days_until_expiry,
                color=status.color
            )
        except ValueError as e:
            logger.warning(f"Invalid date format: {expiry_date_str}, error: {e}")
            return ExpiryInfo(
                status=ExpiryStatus.NORMAL,
                days_remaining=0,
                color=ExpiryStatus.NORMAL.color
            )
    
    def _add_expiry_status_to_ingredients(self, ingredients: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        for ingredient in ingredients:
            expiry_info = self._calculate_expiry_info(ingredient["expiry_date"])
            ingredient["status"] = expiry_info.status.value
            ingredient["days_remaining"] = expiry_info.days_remaining
            ingredient["color"] = expiry_info.color
        return ingredients
    
    def get_ingredients_with_status(self, category_id: Optional[int] = None) -> List[Dict[str, Any]]:
        try:
            logger.debug(f"Getting ingredients with category_id: {category_id}")
            ingredients = self.db_manager.get_all_ingredients(category_id)
            logger.debug(f"Retrieved {len(ingredients)} ingredients from database")
            result = self._add_expiry_status_to_ingredients(ingredients)
            logger.debug(f"Added expiry status to {len(result)} ingredients")
            return result
        except Exception as e:
            logger.error(f"Error getting ingredients with status: {e}", exc_info=True)
            return []
    
    def search_ingredients_with_status(self, keyword: str) -> List[Dict[str, Any]]:
        try:
            logger.debug(f"Searching ingredients with keyword: {keyword}")
            ingredients = self.db_manager.search_ingredients(keyword)
            logger.debug(f"Found {len(ingredients)} ingredients in search")
            result = self._add_expiry_status_to_ingredients(ingredients)
            logger.debug(f"Added expiry status to {len(result)} search results")
            return result
        except Exception as e:
            logger.error(f"Error searching ingredients: {e}", exc_info=True)
            return []
    
    def get_expired_ingredients(self) -> List[Dict[str, Any]]:
        all_ingredients = self.get_ingredients_with_status()
        return [i for i in all_ingredients if i["status"] == ExpiryStatus.EXPIRED.value]
    
    def get_expiring_soon_ingredients(self) -> List[Dict[str, Any]]:
        all_ingredients = self.get_ingredients_with_status()
        return [i for i in all_ingredients if i["status"] == ExpiryStatus.EXPIRES_SOON.value]
    
    def add_ingredient(self, name: str, purchase_date: str, expiry_date: str,
                       storage_location: str = "", category_id: Optional[int] = None,
                       notes: str = "") -> int:
        try:
            logger.debug(f"Adding ingredient: {name}, purchase_date: {purchase_date}, expiry_date: {expiry_date}")
            if not name or not name.strip():
                raise ValueError("食材名称不能为空")
            if not purchase_date:
                raise ValueError("采购日期不能为空")
            if not expiry_date:
                raise ValueError("保质期不能为空")
            
            datetime.strptime(purchase_date, "%Y-%m-%d")
            datetime.strptime(expiry_date, "%Y-%m-%d")
            
            ingredient_id = self.db_manager.add_ingredient(
                name.strip(), purchase_date, expiry_date,
                storage_location.strip(), category_id, notes.strip()
            )
            logger.debug(f"Successfully added ingredient with ID: {ingredient_id}")
            return ingredient_id
        except ValueError as e:
            logger.error(f"Validation error adding ingredient: {e}")
            raise
        except Exception as e:
            logger.error(f"Error adding ingredient: {e}", exc_info=True)
            raise
    
    def update_ingredient(self, ingredient_id: int, name: str, purchase_date: str,
                          expiry_date: str, storage_location: str = "",
                          category_id: Optional[int] = None, notes: str = "") -> bool:
        try:
            logger.debug(f"Updating ingredient ID: {ingredient_id}")
            if not name or not name.strip():
                raise ValueError("食材名称不能为空")
            if not purchase_date:
                raise ValueError("采购日期不能为空")
            if not expiry_date:
                raise ValueError("保质期不能为空")
            
            datetime.strptime(purchase_date, "%Y-%m-%d")
            datetime.strptime(expiry_date, "%Y-%m-%d")
            
            success = self.db_manager.update_ingredient(
                ingredient_id, name.strip(), purchase_date, expiry_date,
                storage_location.strip(), category_id, notes.strip()
            )
            logger.debug(f"Update success: {success}")
            return success
        except ValueError as e:
            logger.error(f"Validation error updating ingredient: {e}")
            raise
        except Exception as e:
            logger.error(f"Error updating ingredient: {e}", exc_info=True)
            raise
    
    def delete_ingredient(self, ingredient_id: int) -> bool:
        try:
            logger.debug(f"Deleting ingredient ID: {ingredient_id}")
            success = self.db_manager.delete_ingredient(ingredient_id)
            logger.debug(f"Delete success: {success}")
            return success
        except Exception as e:
            logger.error(f"Error deleting ingredient: {e}", exc_info=True)
            raise
    
    def get_all_categories(self) -> List[Dict[str, Any]]:
        try:
            logger.debug("Getting all categories")
            categories = self.db_manager.get_all_categories()
            logger.debug(f"Retrieved {len(categories)} categories")
            return categories
        except Exception as e:
            logger.error(f"Error getting categories: {e}", exc_info=True)
            return []
    
    def add_category(self, name: str, color: str = "#000000") -> int:
        try:
            logger.debug(f"Adding category: {name}, color: {color}")
            if not name or not name.strip():
                raise ValueError("分类名称不能为空")
            
            category_id = self.db_manager.add_category(name.strip(), color)
            logger.debug(f"Successfully added category with ID: {category_id}")
            return category_id
        except ValueError as e:
            logger.error(f"Validation error adding category: {e}")
            raise
        except Exception as e:
            logger.error(f"Error adding category: {e}", exc_info=True)
            raise
    
    def update_category(self, category_id: int, name: str, color: str) -> bool:
        try:
            logger.debug(f"Updating category ID: {category_id}")
            if not name or not name.strip():
                raise ValueError("分类名称不能为空")
            
            success = self.db_manager.update_category(category_id, name.strip(), color)
            logger.debug(f"Update success: {success}")
            return success
        except ValueError as e:
            logger.error(f"Validation error updating category: {e}")
            raise
        except Exception as e:
            logger.error(f"Error updating category: {e}", exc_info=True)
            raise
    
    def delete_category(self, category_id: int) -> bool:
        try:
            logger.debug(f"Deleting category ID: {category_id}")
            success = self.db_manager.delete_category(category_id)
            logger.debug(f"Delete success: {success}")
            return success
        except Exception as e:
            logger.error(f"Error deleting category: {e}", exc_info=True)
            raise
    
    def get_statistics(self) -> Dict[str, Any]:
        try:
            logger.debug("Getting statistics")
            all_ingredients = self.get_ingredients_with_status()
            
            expired_count = sum(1 for i in all_ingredients 
                                if i["status"] == ExpiryStatus.EXPIRED.value)
            expiring_soon_count = sum(1 for i in all_ingredients 
                                      if i["status"] == ExpiryStatus.EXPIRES_SOON.value)
            normal_count = sum(1 for i in all_ingredients 
                               if i["status"] == ExpiryStatus.NORMAL.value)
            
            categories = self.get_all_categories()
            category_counts = {}
            for cat in categories:
                cat_ingredients = self.db_manager.get_all_ingredients(cat["id"])
                category_counts[cat["name"]] = len(cat_ingredients)
            
            stats = {
                "total": len(all_ingredients),
                "expired": expired_count,
                "expiring_soon": expiring_soon_count,
                "normal": normal_count,
                "categories": category_counts
            }
            logger.debug(f"Statistics: {stats}")
            return stats
        except Exception as e:
            logger.error(f"Error getting statistics: {e}", exc_info=True)
            return {
                "total": 0,
                "expired": 0,
                "expiring_soon": 0,
                "normal": 0,
                "categories": {}
            }
