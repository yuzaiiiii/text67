import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime
from typing import Optional, Dict, List
from database import DatabaseManager
from service import IngredientService, ExpiryStatus

class AddEditIngredientDialog(tk.Toplevel):
    def __init__(self, parent, service: IngredientService, 
                 ingredient: Optional[Dict] = None):
        super().__init__(parent)
        self.service = service
        self.ingredient = ingredient
        self.result = None
        
        self.title("添加食材" if ingredient is None else "编辑食材")
        self.geometry("450x400")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        
        self.create_widgets()
        if ingredient:
            self.fill_form()
        
        self.center_window()
    
    def center_window(self):
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')
    
    def create_widgets(self):
        main_frame = ttk.Frame(self, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        ttk.Label(main_frame, text="食材名称:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.name_entry = ttk.Entry(main_frame, width=40)
        self.name_entry.grid(row=0, column=1, sticky=tk.W, pady=5)
        
        ttk.Label(main_frame, text="采购日期:").grid(row=1, column=0, sticky=tk.W, pady=5)
        purchase_frame = ttk.Frame(main_frame)
        purchase_frame.grid(row=1, column=1, sticky=tk.W, pady=5)
        self.purchase_date_entry = ttk.Entry(purchase_frame, width=20)
        self.purchase_date_entry.grid(row=0, column=0, padx=(0, 5))
        ttk.Label(purchase_frame, text="(格式: YYYY-MM-DD)").grid(row=0, column=1)
        self.purchase_date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        ttk.Label(main_frame, text="保质期:").grid(row=2, column=0, sticky=tk.W, pady=5)
        expiry_frame = ttk.Frame(main_frame)
        expiry_frame.grid(row=2, column=1, sticky=tk.W, pady=5)
        self.expiry_date_entry = ttk.Entry(expiry_frame, width=20)
        self.expiry_date_entry.grid(row=0, column=0, padx=(0, 5))
        ttk.Label(expiry_frame, text="(格式: YYYY-MM-DD)").grid(row=0, column=1)
        
        ttk.Label(main_frame, text="存储位置:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.storage_entry = ttk.Entry(main_frame, width=40)
        self.storage_entry.grid(row=3, column=1, sticky=tk.W, pady=5)
        
        ttk.Label(main_frame, text="分类:").grid(row=4, column=0, sticky=tk.W, pady=5)
        categories = self.service.get_all_categories()
        self.category_names = ["未分类"] + [cat["name"] for cat in categories]
        self.category_ids = [None] + [cat["id"] for cat in categories]
        self.category_combo = ttk.Combobox(main_frame, values=self.category_names, 
                                             width=37, state="readonly")
        self.category_combo.grid(row=4, column=1, sticky=tk.W, pady=5)
        self.category_combo.current(0)
        
        ttk.Label(main_frame, text="备注:").grid(row=5, column=0, sticky=tk.W, pady=5)
        self.notes_text = tk.Text(main_frame, width=40, height=4)
        self.notes_text.grid(row=5, column=1, sticky=tk.W, pady=5)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=6, column=0, columnspan=2, pady=20)
        ttk.Button(button_frame, text="保存", command=self.save).grid(row=0, column=0, padx=10)
        ttk.Button(button_frame, text="取消", command=self.destroy).grid(row=0, column=1, padx=10)
    
    def fill_form(self):
        self.name_entry.insert(0, self.ingredient["name"])
        self.purchase_date_entry.delete(0, tk.END)
        self.purchase_date_entry.insert(0, self.ingredient["purchase_date"])
        self.expiry_date_entry.delete(0, tk.END)
        self.expiry_date_entry.insert(0, self.ingredient["expiry_date"])
        self.storage_entry.insert(0, self.ingredient["storage_location"] or "")
        
        if self.ingredient["category_id"] in self.category_ids:
            idx = self.category_ids.index(self.ingredient["category_id"])
            self.category_combo.current(idx)
        
        if self.ingredient["notes"]:
            self.notes_text.insert(tk.END, self.ingredient["notes"])
    
    def save(self):
        name = self.name_entry.get().strip()
        purchase_date = self.purchase_date_entry.get().strip()
        expiry_date = self.expiry_date_entry.get().strip()
        storage = self.storage_entry.get().strip()
        category_idx = self.category_combo.current()
        category_id = self.category_ids[category_idx]
        notes = self.notes_text.get("1.0", tk.END).strip()
        
        if not name:
            messagebox.showerror("错误", "请输入食材名称")
            return
        
        try:
            datetime.strptime(purchase_date, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("错误", "采购日期格式不正确，请使用 YYYY-MM-DD 格式")
            return
        
        try:
            datetime.strptime(expiry_date, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("错误", "保质期格式不正确，请使用 YYYY-MM-DD 格式")
            return
        
        self.result = {
            "name": name,
            "purchase_date": purchase_date,
            "expiry_date": expiry_date,
            "storage_location": storage,
            "category_id": category_id,
            "notes": notes
        }
        
        self.destroy()

class CategoryManagerDialog(tk.Toplevel):
    def __init__(self, parent, service: IngredientService):
        super().__init__(parent)
        self.service = service
        self.result = False
        
        self.title("分类管理")
        self.geometry("500x400")
        self.resizable(True, True)
        self.transient(parent)
        self.grab_set()
        
        self.create_widgets()
        self.load_categories()
        self.center_window()
    
    def center_window(self):
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')
    
    def create_widgets(self):
        main_frame = ttk.Frame(self, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        toolbar = ttk.Frame(main_frame)
        toolbar.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Button(toolbar, text="添加分类", command=self.add_category).grid(row=0, column=0, padx=(0, 5))
        ttk.Button(toolbar, text="编辑分类", command=self.edit_category).grid(row=0, column=1, padx=5)
        ttk.Button(toolbar, text="删除分类", command=self.delete_category).grid(row=0, column=2, padx=5)
        
        columns = ("id", "name", "color")
        self.tree = ttk.Treeview(main_frame, columns=columns, show="headings", selectmode="browse")
        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="分类名称")
        self.tree.heading("color", text="颜色")
        self.tree.column("id", width=50)
        self.tree.column("name", width=200)
        self.tree.column("color", width=100)
        self.tree.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=self.tree.yview)
        scrollbar.grid(row=1, column=1, sticky=(tk.N, tk.S))
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=2, column=0, columnspan=2, pady=10)
        ttk.Button(button_frame, text="关闭", command=self.on_close).grid(row=0, column=0)
    
    def load_categories(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        categories = self.service.get_all_categories()
        for cat in categories:
            self.tree.insert("", tk.END, values=(cat["id"], cat["name"], cat["color"]))
    
    def add_category(self):
        dialog = CategoryDialog(self, "添加分类")
        if dialog.result:
            name, color = dialog.result
            category_id = self.service.add_category(name, color)
            if category_id == -1:
                messagebox.showerror("错误", "分类名称已存在")
            else:
                self.load_categories()
                self.result = True
    
    def edit_category(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选择要编辑的分类")
            return
        
        item = self.tree.item(selected[0])
        cat_id, cat_name, cat_color = item["values"]
        
        dialog = CategoryDialog(self, "编辑分类", cat_name, cat_color)
        if dialog.result:
            name, color = dialog.result
            if self.service.update_category(cat_id, name, color):
                self.load_categories()
                self.result = True
            else:
                messagebox.showerror("错误", "更新失败，可能分类名称已存在")
    
    def delete_category(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选择要删除的分类")
            return
        
        item = self.tree.item(selected[0])
        cat_id, cat_name, _ = item["values"]
        
        if messagebox.askyesno("确认", f"确定要删除分类 '{cat_name}' 吗？\n（如果该分类下有食材则无法删除）"):
            if self.service.delete_category(cat_id):
                self.load_categories()
                self.result = True
            else:
                messagebox.showerror("错误", "删除失败，该分类下可能还有食材")
    
    def on_close(self):
        self.destroy()

class CategoryDialog(tk.Toplevel):
    def __init__(self, parent, title: str, name: str = "", color: str = "#000000"):
        super().__init__(parent)
        self.result = None
        
        self.title(title)
        self.geometry("350x180")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        
        self.create_widgets(name, color)
        self.center_window()
    
    def center_window(self):
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')
    
    def create_widgets(self, name: str, color: str):
        main_frame = ttk.Frame(self, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        ttk.Label(main_frame, text="分类名称:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.name_entry = ttk.Entry(main_frame, width=30)
        self.name_entry.grid(row=0, column=1, sticky=tk.W, pady=5)
        self.name_entry.insert(0, name)
        
        ttk.Label(main_frame, text="颜色 (十六进制):").grid(row=1, column=0, sticky=tk.W, pady=5)
        color_frame = ttk.Frame(main_frame)
        color_frame.grid(row=1, column=1, sticky=tk.W, pady=5)
        self.color_entry = ttk.Entry(color_frame, width=20)
        self.color_entry.grid(row=0, column=0, padx=(0, 10))
        self.color_entry.insert(0, color)
        
        self.color_preview = tk.Canvas(color_frame, width=40, height=25, bg=color, relief="solid", bd=1)
        self.color_preview.grid(row=0, column=1)
        
        self.color_entry.bind("<KeyRelease>", self.update_color_preview)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=2, column=0, columnspan=2, pady=20)
        ttk.Button(button_frame, text="确定", command=self.confirm).grid(row=0, column=0, padx=10)
        ttk.Button(button_frame, text="取消", command=self.destroy).grid(row=0, column=1, padx=10)
    
    def update_color_preview(self, event=None):
        color = self.color_entry.get().strip()
        if color.startswith("#") and len(color) == 7:
            try:
                self.color_preview.config(bg=color)
            except:
                pass
    
    def confirm(self):
        name = self.name_entry.get().strip()
        color = self.color_entry.get().strip()
        
        if not name:
            messagebox.showerror("错误", "请输入分类名称")
            return
        
        if not color.startswith("#") or len(color) != 7:
            messagebox.showerror("错误", "颜色格式不正确，请使用十六进制格式（如 #FF0000）")
            return
        
        self.result = (name, color)
        self.destroy()

class IngredientManagerApp:
    def __init__(self, root: tk.Tk, db_manager: DatabaseManager):
        self.root = root
        self.db_manager = db_manager
        self.service = IngredientService(db_manager)
        self.current_category_filter = None
        self.current_search_keyword = ""
        
        self.setup_window()
        self.create_widgets()
        self.refresh_data()
    
    def setup_window(self):
        self.root.title("家庭食材管理工具")
        self.root.geometry("1000x700")
        self.root.minsize(800, 600)
        
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
    
    def create_widgets(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        self.create_toolbar(main_frame)
        self.create_category_panel(main_frame)
        self.create_content_panel(main_frame)
        self.create_status_bar(main_frame)
    
    def create_toolbar(self, parent):
        toolbar = ttk.Frame(parent)
        toolbar.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Button(toolbar, text="添加食材", command=self.add_ingredient).grid(row=0, column=0, padx=(0, 5))
        ttk.Button(toolbar, text="编辑食材", command=self.edit_ingredient).grid(row=0, column=1, padx=5)
        ttk.Button(toolbar, text="删除食材", command=self.delete_ingredient).grid(row=0, column=2, padx=5)
        ttk.Separator(toolbar, orient=tk.VERTICAL).grid(row=0, column=3, sticky=(tk.N, tk.S), padx=10)
        ttk.Button(toolbar, text="分类管理", command=self.manage_categories).grid(row=0, column=4, padx=5)
        ttk.Separator(toolbar, orient=tk.VERTICAL).grid(row=0, column=5, sticky=(tk.N, tk.S), padx=10)
        ttk.Button(toolbar, text="刷新", command=self.refresh_data).grid(row=0, column=6, padx=5)
        
        search_frame = ttk.Frame(toolbar)
        search_frame.grid(row=0, column=7, padx=(20, 0), sticky=tk.E)
        ttk.Label(search_frame, text="搜索:").grid(row=0, column=0, padx=(0, 5))
        self.search_entry = ttk.Entry(search_frame, width=20)
        self.search_entry.grid(row=0, column=1, padx=(0, 5))
        self.search_entry.bind("<Return>", self.search_ingredients)
        ttk.Button(search_frame, text="搜索", command=self.search_ingredients).grid(row=0, column=2)
        ttk.Button(search_frame, text="清除", command=self.clear_search).grid(row=0, column=3, padx=(5, 0))
        
        toolbar.columnconfigure(7, weight=1)
    
    def create_category_panel(self, parent):
        category_frame = ttk.LabelFrame(parent, text="分类筛选", padding="10")
        category_frame.grid(row=1, column=0, rowspan=2, sticky=(tk.N, tk.S), padx=(0, 10))
        
        self.category_listbox = tk.Listbox(category_frame, width=15, height=20)
        self.category_listbox.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.category_listbox.bind("<<ListboxSelect>>", self.on_category_select)
        
        scrollbar = ttk.Scrollbar(category_frame, orient=tk.VERTICAL, command=self.category_listbox.yview)
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.category_listbox.configure(yscrollcommand=scrollbar.set)
        
        category_frame.columnconfigure(0, weight=1)
        category_frame.rowconfigure(0, weight=1)
    
    def create_content_panel(self, parent):
        content_frame = ttk.LabelFrame(parent, text="食材列表", padding="10")
        content_frame.grid(row=1, column=1, rowspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        content_frame.columnconfigure(0, weight=1)
        content_frame.rowconfigure(0, weight=1)
        
        columns = ("id", "name", "category", "purchase_date", "expiry_date", 
                   "storage_location", "status", "days_remaining", "notes")
        self.tree = ttk.Treeview(content_frame, columns=columns, show="headings", selectmode="browse")
        
        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="食材名称")
        self.tree.heading("category", text="分类")
        self.tree.heading("purchase_date", text="采购日期")
        self.tree.heading("expiry_date", text="保质期")
        self.tree.heading("storage_location", text="存储位置")
        self.tree.heading("status", text="状态")
        self.tree.heading("days_remaining", text="剩余天数")
        self.tree.heading("notes", text="备注")
        
        self.tree.column("id", width=50)
        self.tree.column("name", width=150)
        self.tree.column("category", width=100)
        self.tree.column("purchase_date", width=100)
        self.tree.column("expiry_date", width=100)
        self.tree.column("storage_location", width=100)
        self.tree.column("status", width=80)
        self.tree.column("days_remaining", width=80)
        self.tree.column("notes", width=150)
        
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        v_scrollbar = ttk.Scrollbar(content_frame, orient=tk.VERTICAL, command=self.tree.yview)
        v_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.tree.configure(yscrollcommand=v_scrollbar.set)
        
        h_scrollbar = ttk.Scrollbar(content_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        h_scrollbar.grid(row=1, column=0, sticky=(tk.W, tk.E))
        self.tree.configure(xscrollcommand=h_scrollbar.set)
        
        self.tree.tag_configure("expired", foreground=ExpiryStatus.COLORS[ExpiryStatus.EXPIRED])
        self.tree.tag_configure("expiring_soon", foreground=ExpiryStatus.COLORS[ExpiryStatus.EXPIRES_SOON])
        self.tree.tag_configure("normal", foreground=ExpiryStatus.COLORS[ExpiryStatus.NORMAL])
        
        self.tree.bind("<Double-1>", lambda event: self.edit_ingredient())
    
    def create_status_bar(self, parent):
        status_frame = ttk.Frame(parent)
        status_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        
        self.status_label = ttk.Label(status_frame, text="就绪")
        self.status_label.grid(row=0, column=0, sticky=tk.W)
        
        self.stats_label = ttk.Label(status_frame, text="")
        self.stats_label.grid(row=0, column=1, sticky=tk.E)
        
        status_frame.columnconfigure(1, weight=1)
    
    def load_categories(self):
        self.category_listbox.delete(0, tk.END)
        self.category_listbox.insert(tk.END, "全部分类")
        
        categories = self.service.get_all_categories()
        for cat in categories:
            self.category_listbox.insert(tk.END, cat["name"])
    
    def on_category_select(self, event):
        selection = self.category_listbox.curselection()
        if not selection:
            return
        
        idx = selection[0]
        if idx == 0:
            self.current_category_filter = None
        else:
            categories = self.service.get_all_categories()
            if idx - 1 < len(categories):
                self.current_category_filter = categories[idx - 1]["id"]
        
        self.refresh_ingredients_list()
    
    def search_ingredients(self, event=None):
        keyword = self.search_entry.get().strip()
        self.current_search_keyword = keyword
        self.refresh_ingredients_list()
    
    def clear_search(self):
        self.search_entry.delete(0, tk.END)
        self.current_search_keyword = ""
        self.refresh_ingredients_list()
    
    def refresh_ingredients_list(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        if self.current_search_keyword:
            ingredients = self.service.search_ingredients_with_status(self.current_search_keyword)
        else:
            ingredients = self.service.get_ingredients_with_status(self.current_category_filter)
        
        for ing in ingredients:
            days_text = str(ing["days_remaining"]) if ing["days_remaining"] >= 0 else f"过期{abs(ing['days_remaining'])}天"
            
            if ing["status"] == ExpiryStatus.EXPIRED:
                tag = "expired"
            elif ing["status"] == ExpiryStatus.EXPIRES_SOON:
                tag = "expiring_soon"
            else:
                tag = "normal"
            
            self.tree.insert("", tk.END, values=(
                ing["id"],
                ing["name"],
                ing["category_name"],
                ing["purchase_date"],
                ing["expiry_date"],
                ing["storage_location"] or "-",
                ing["status"],
                days_text,
                ing["notes"] or "-"
            ), tags=(tag,))
        
        self.update_stats()
    
    def update_stats(self):
        stats = self.service.get_statistics()
        stats_text = (f"总计: {stats['total']} | "
                     f"正常: {stats['normal']} | "
                     f"即将过期: {stats['expiring_soon']} | "
                     f"已过期: {stats['expired']}")
        self.stats_label.config(text=stats_text)
    
    def refresh_data(self):
        self.load_categories()
        if self.category_listbox.size() > 0:
            self.category_listbox.selection_set(0)
        self.refresh_ingredients_list()
        self.status_label.config(text="数据已刷新")
    
    def add_ingredient(self):
        dialog = AddEditIngredientDialog(self.root, self.service)
        if dialog.result:
            data = dialog.result
            self.service.add_ingredient(
                data["name"], data["purchase_date"], data["expiry_date"],
                data["storage_location"], data["category_id"], data["notes"]
            )
            self.refresh_ingredients_list()
            self.status_label.config(text=f"已添加食材: {data['name']}")
    
    def edit_ingredient(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选择要编辑的食材")
            return
        
        item = self.tree.item(selected[0])
        values = item["values"]
        ingredient_id = values[0]
        
        all_ingredients = self.service.get_ingredients_with_status()
        ingredient = next((i for i in all_ingredients if i["id"] == ingredient_id), None)
        
        if ingredient:
            dialog = AddEditIngredientDialog(self.root, self.service, ingredient)
            if dialog.result:
                data = dialog.result
                self.service.update_ingredient(
                    ingredient_id, data["name"], data["purchase_date"], data["expiry_date"],
                    data["storage_location"], data["category_id"], data["notes"]
                )
                self.refresh_ingredients_list()
                self.status_label.config(text=f"已更新食材: {data['name']}")
    
    def delete_ingredient(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选择要删除的食材")
            return
        
        item = self.tree.item(selected[0])
        values = item["values"]
        ingredient_id = values[0]
        ingredient_name = values[1]
        
        if messagebox.askyesno("确认", f"确定要删除食材 '{ingredient_name}' 吗？"):
            if self.service.delete_ingredient(ingredient_id):
                self.refresh_ingredients_list()
                self.status_label.config(text=f"已删除食材: {ingredient_name}")
            else:
                messagebox.showerror("错误", "删除失败")
    
    def manage_categories(self):
        dialog = CategoryManagerDialog(self.root, self.service)
        if dialog.result:
            self.load_categories()
            self.refresh_ingredients_list()
