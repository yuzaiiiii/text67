import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, date
from typing import Optional, Dict, List, Any
import calendar
import logging
from database import DatabaseManager
from service import IngredientService, ExpiryStatus

logger = logging.getLogger(__name__)

class DatePicker(tk.Frame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self.selected_date = date.today()
        self._create_widgets()
    
    def _create_widgets(self):
        self.date_var = tk.StringVar(value=self.selected_date.strftime("%Y-%m-%d"))
        self.entry = ttk.Entry(self, textvariable=self.date_var, width=15, state="readonly")
        self.entry.pack(side=tk.LEFT, padx=(0, 5))
        
        self.btn = ttk.Button(self, text="📅", command=self._open_calendar, width=3)
        self.btn.pack(side=tk.LEFT)
    
    def _open_calendar(self):
        dialog = CalendarDialog(self, self.selected_date)
        if dialog.result:
            self.selected_date = dialog.result
            self.date_var.set(self.selected_date.strftime("%Y-%m-%d"))
    
    def get_date(self) -> str:
        return self.date_var.get()
    
    def set_date(self, date_str: str):
        try:
            self.selected_date = datetime.strptime(date_str, "%Y-%m-%d").date()
            self.date_var.set(date_str)
        except ValueError:
            pass

class CalendarDialog(tk.Toplevel):
    MONTH_NAMES = ["一月", "二月", "三月", "四月", "五月", "六月",
                   "七月", "八月", "九月", "十月", "十一月", "十二月"]
    
    def __init__(self, parent, initial_date: Optional[date] = None):
        super().__init__(parent)
        self.result = None
        self.current_date = initial_date if initial_date else date.today()
        self.selected_date = None
        
        self.title("选择日期")
        self.geometry("320x300")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        
        self._create_widgets()
        self._center_window()
    
    def _center_window(self):
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')
    
    def _create_widgets(self):
        main_frame = ttk.Frame(self, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        header_frame = ttk.Frame(main_frame)
        header_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        header_frame.columnconfigure(1, weight=1)
        
        ttk.Button(header_frame, text="◀", command=self._prev_month, width=3).grid(row=0, column=0, padx=5)
        
        self.month_var = tk.StringVar()
        self.month_label = ttk.Label(header_frame, textvariable=self.month_var, 
                                       font=("Arial", 12, "bold"))
        self.month_label.grid(row=0, column=1, padx=5)
        
        ttk.Button(header_frame, text="▶", command=self._next_month, width=3).grid(row=0, column=2, padx=5)
        
        days_frame = ttk.Frame(main_frame)
        days_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        for i in range(7):
            days_frame.columnconfigure(i, weight=1)
        
        weekday_names = ["日", "一", "二", "三", "四", "五", "六"]
        for i, name in enumerate(weekday_names):
            lbl = ttk.Label(days_frame, text=name, font=("Arial", 9, "bold"), 
                           anchor=tk.CENTER)
            lbl.grid(row=0, column=i, padx=2, pady=5, sticky=(tk.W, tk.E))
        
        self.day_buttons = []
        for row in range(1, 7):
            for col in range(7):
                btn = tk.Button(days_frame, text="", width=4, height=1,
                               font=("Arial", 9), relief=tk.FLAT,
                               command=lambda r=row, c=col: self._on_day_click(r, c))
                btn.grid(row=row, column=col, padx=1, pady=1, sticky=(tk.W, tk.E))
                self.day_buttons.append((row, col, btn))
        
        self._update_calendar()
    
    def _update_calendar(self):
        year = self.current_date.year
        month = self.current_date.month
        self.month_var.set(f"{year}年 {self.MONTH_NAMES[month-1]}")
        
        first_day_weekday, num_days = calendar.monthrange(year, month)
        
        for row, col, btn in self.day_buttons:
            btn.config(text="", bg="#f0f0f0", fg="black", state=tk.DISABLED)
        
        day_num = 1
        for i in range(first_day_weekday, first_day_weekday + num_days):
            row = (i // 7) + 1
            col = i % 7
            
            for btn_row, btn_col, btn in self.day_buttons:
                if btn_row == row and btn_col == col:
                    btn.config(text=str(day_num), state=tk.NORMAL)
                    
                    if date(year, month, day_num) == date.today():
                        btn.config(bg="#e3f2fd")
                    
                    break
            
            day_num += 1
    
    def _prev_month(self):
        if self.current_date.month == 1:
            self.current_date = self.current_date.replace(year=self.current_date.year - 1, month=12)
        else:
            self.current_date = self.current_date.replace(month=self.current_date.month - 1)
        self._update_calendar()
    
    def _next_month(self):
        if self.current_date.month == 12:
            self.current_date = self.current_date.replace(year=self.current_date.year + 1, month=1)
        else:
            self.current_date = self.current_date.replace(month=self.current_date.month + 1)
        self._update_calendar()
    
    def _on_day_click(self, row, col):
        for btn_row, btn_col, btn in self.day_buttons:
            if btn_row == row and btn_col == col:
                day_text = btn.cget("text")
                if day_text:
                    self.selected_date = date(
                        self.current_date.year,
                        self.current_date.month,
                        int(day_text)
                    )
                    self.result = self.selected_date
                    self.destroy()
                break

class AddEditIngredientDialog(tk.Toplevel):
    def __init__(self, parent, service: IngredientService, 
                 ingredient: Optional[Dict[str, Any]] = None):
        super().__init__(parent)
        self.service = service
        self.ingredient = ingredient
        self.result = None
        
        self.title("添加食材" if ingredient is None else "编辑食材")
        self.geometry("500x480")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        
        self._create_widgets()
        if ingredient:
            self._fill_form()
        
        self._center_window()
    
    def _center_window(self):
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')
    
    def _create_widgets(self):
        main_frame = ttk.Frame(self, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        style = ttk.Style()
        style.configure("Header.TLabel", font=("Arial", 10, "bold"))
        
        header_label = ttk.Label(main_frame, text="食材信息", style="Header.TLabel")
        header_label.grid(row=0, column=0, columnspan=2, sticky=tk.W, pady=(0, 15))
        ttk.Separator(main_frame, orient=tk.HORIZONTAL).grid(row=1, column=0, columnspan=2, 
                                                               sticky=(tk.W, tk.E), pady=(0, 15))
        
        ttk.Label(main_frame, text="食材名称:").grid(row=2, column=0, sticky=tk.W, pady=8)
        self.name_entry = ttk.Entry(main_frame, width=35)
        self.name_entry.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=8)
        
        ttk.Label(main_frame, text="采购日期:").grid(row=3, column=0, sticky=tk.W, pady=8)
        self.purchase_picker = DatePicker(main_frame)
        self.purchase_picker.grid(row=3, column=1, sticky=tk.W, pady=8)
        
        ttk.Label(main_frame, text="保质期:").grid(row=4, column=0, sticky=tk.W, pady=8)
        self.expiry_picker = DatePicker(main_frame)
        self.expiry_picker.grid(row=4, column=1, sticky=tk.W, pady=8)
        
        ttk.Label(main_frame, text="存储位置:").grid(row=5, column=0, sticky=tk.W, pady=8)
        self.storage_entry = ttk.Entry(main_frame, width=35)
        self.storage_entry.grid(row=5, column=1, sticky=(tk.W, tk.E), pady=8)
        
        ttk.Label(main_frame, text="分类:").grid(row=6, column=0, sticky=tk.W, pady=8)
        categories = self.service.get_all_categories()
        self.category_names = ["未分类"] + [cat["name"] for cat in categories]
        self.category_ids = [None] + [cat["id"] for cat in categories]
        self.category_combo = ttk.Combobox(main_frame, values=self.category_names, 
                                             width=32, state="readonly")
        self.category_combo.grid(row=6, column=1, sticky=tk.W, pady=8)
        self.category_combo.current(0)
        
        ttk.Label(main_frame, text="备注:").grid(row=7, column=0, sticky=tk.NW, pady=8)
        notes_frame = ttk.Frame(main_frame)
        notes_frame.grid(row=7, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), pady=8)
        
        self.notes_text = tk.Text(notes_frame, width=35, height=4, 
                                   relief=tk.SOLID, bd=1, wrap=tk.WORD)
        self.notes_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        notes_scroll = ttk.Scrollbar(notes_frame, orient=tk.VERTICAL, command=self.notes_text.yview)
        notes_scroll.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.notes_text.configure(yscrollcommand=notes_scroll.set)
        
        ttk.Separator(main_frame, orient=tk.HORIZONTAL).grid(row=8, column=0, columnspan=2, 
                                                               sticky=(tk.W, tk.E), pady=15)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=9, column=0, columnspan=2, pady=(0, 5))
        
        save_btn = ttk.Button(button_frame, text="保存", command=self._save, width=12)
        save_btn.grid(row=0, column=0, padx=10)
        save_btn.bind("<Return>", lambda e: self._save())
        
        cancel_btn = ttk.Button(button_frame, text="取消", command=self.destroy, width=12)
        cancel_btn.grid(row=0, column=1, padx=10)
    
    def _fill_form(self):
        self.name_entry.insert(0, self.ingredient["name"])
        self.purchase_picker.set_date(self.ingredient["purchase_date"])
        self.expiry_picker.set_date(self.ingredient["expiry_date"])
        self.storage_entry.insert(0, self.ingredient["storage_location"] or "")
        
        if self.ingredient["category_id"] in self.category_ids:
            idx = self.category_ids.index(self.ingredient["category_id"])
            self.category_combo.current(idx)
        
        if self.ingredient["notes"]:
            self.notes_text.insert(tk.END, self.ingredient["notes"])
    
    def _save(self):
        name = self.name_entry.get().strip()
        purchase_date = self.purchase_picker.get_date()
        expiry_date = self.expiry_picker.get_date()
        storage = self.storage_entry.get().strip()
        category_idx = self.category_combo.current()
        category_id = self.category_ids[category_idx]
        notes = self.notes_text.get("1.0", tk.END).strip()
        
        if not name:
            messagebox.showerror("错误", "请输入食材名称", parent=self)
            return
        
        try:
            purchase = datetime.strptime(purchase_date, "%Y-%m-%d").date()
            expiry = datetime.strptime(expiry_date, "%Y-%m-%d").date()
            
            if expiry < purchase:
                messagebox.showerror("错误", "保质期不能早于采购日期", parent=self)
                return
        except ValueError as e:
            logger.error(f"Date validation error: {e}")
            messagebox.showerror("错误", "日期格式不正确", parent=self)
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
        self.geometry("550x450")
        self.resizable(True, True)
        self.minsize(500, 350)
        self.transient(parent)
        self.grab_set()
        
        self._create_widgets()
        self._load_categories()
        self._center_window()
    
    def _center_window(self):
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')
    
    def _create_widgets(self):
        main_frame = ttk.Frame(self, padding="15")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        style = ttk.Style()
        style.configure("Header.TLabel", font=("Arial", 10, "bold"))
        
        header_label = ttk.Label(main_frame, text="分类列表", style="Header.TLabel")
        header_label.grid(row=0, column=0, sticky=tk.W, pady=(0, 10))
        
        toolbar = ttk.Frame(main_frame)
        toolbar.grid(row=0, column=0, sticky=tk.E, pady=(0, 10))
        
        ttk.Button(toolbar, text="➕ 添加", command=self._add_category, width=10).grid(row=0, column=0, padx=5)
        ttk.Button(toolbar, text="✏️ 编辑", command=self._edit_category, width=10).grid(row=0, column=1, padx=5)
        ttk.Button(toolbar, text="🗑️ 删除", command=self._delete_category, width=10).grid(row=0, column=2, padx=5)
        
        columns = ("id", "name", "color")
        self.tree = ttk.Treeview(main_frame, columns=columns, show="headings", 
                                  selectmode="browse", height=10)
        
        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="分类名称")
        self.tree.heading("color", text="颜色")
        
        self.tree.column("id", width=60, minwidth=60)
        self.tree.column("name", width=200, minwidth=100)
        self.tree.column("color", width=150, minwidth=100)
        
        self.tree.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        v_scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=self.tree.yview)
        v_scrollbar.grid(row=1, column=1, sticky=(tk.N, tk.S))
        self.tree.configure(yscrollcommand=v_scrollbar.set)
        
        ttk.Separator(main_frame, orient=tk.HORIZONTAL).grid(row=2, column=0, columnspan=2, 
                                                               sticky=(tk.W, tk.E), pady=15)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=2)
        
        close_btn = ttk.Button(button_frame, text="关闭", command=self.destroy, width=12)
        close_btn.grid(row=0, column=0, padx=10)
        
        self.tree.bind("<Double-1>", lambda e: self._edit_category())
    
    def _load_categories(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        try:
            categories = self.service.get_all_categories()
            for cat in categories:
                self.tree.insert("", tk.END, values=(cat["id"], cat["name"], cat["color"]))
        except Exception as e:
            logger.error(f"Error loading categories: {e}", exc_info=True)
            messagebox.showerror("错误", "加载分类列表失败", parent=self)
    
    def _add_category(self):
        dialog = CategoryDialog(self, "添加分类")
        if dialog.result:
            name, color = dialog.result
            try:
                category_id = self.service.add_category(name, color)
                if category_id == -1:
                    messagebox.showerror("错误", "分类名称已存在", parent=self)
                else:
                    self._load_categories()
                    self.result = True
            except Exception as e:
                logger.error(f"Error adding category: {e}", exc_info=True)
                messagebox.showerror("错误", f"添加分类失败: {str(e)}", parent=self)
    
    def _edit_category(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选择要编辑的分类", parent=self)
            return
        
        item = self.tree.item(selected[0])
        cat_id, cat_name, cat_color = item["values"]
        
        dialog = CategoryDialog(self, "编辑分类", cat_name, cat_color)
        if dialog.result:
            name, color = dialog.result
            try:
                if self.service.update_category(cat_id, name, color):
                    self._load_categories()
                    self.result = True
                else:
                    messagebox.showerror("错误", "更新失败，可能分类名称已存在", parent=self)
            except Exception as e:
                logger.error(f"Error updating category: {e}", exc_info=True)
                messagebox.showerror("错误", f"更新分类失败: {str(e)}", parent=self)
    
    def _delete_category(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选择要删除的分类", parent=self)
            return
        
        item = self.tree.item(selected[0])
        cat_id, cat_name, _ = item["values"]
        
        if messagebox.askyesno("确认", f"确定要删除分类 '{cat_name}' 吗？\n（如果该分类下有食材则无法删除）", parent=self):
            try:
                if self.service.delete_category(cat_id):
                    self._load_categories()
                    self.result = True
                else:
                    messagebox.showerror("错误", "删除失败，该分类下可能还有食材", parent=self)
            except Exception as e:
                logger.error(f"Error deleting category: {e}", exc_info=True)
                messagebox.showerror("错误", f"删除分类失败: {str(e)}", parent=self)

class CategoryDialog(tk.Toplevel):
    def __init__(self, parent, title: str, name: str = "", color: str = "#000000"):
        super().__init__(parent)
        self.result = None
        
        self.title(title)
        self.geometry("380x200")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        
        self._create_widgets(name, color)
        self._center_window()
    
    def _center_window(self):
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')
    
    def _create_widgets(self, name: str, color: str):
        main_frame = ttk.Frame(self, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        main_frame.columnconfigure(1, weight=1)
        
        ttk.Label(main_frame, text="分类名称:").grid(row=0, column=0, sticky=tk.W, pady=10)
        self.name_entry = ttk.Entry(main_frame, width=30)
        self.name_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=10, padx=(10, 0))
        self.name_entry.insert(0, name)
        
        ttk.Label(main_frame, text="颜色:").grid(row=1, column=0, sticky=tk.W, pady=10)
        color_frame = ttk.Frame(main_frame)
        color_frame.grid(row=1, column=1, sticky=tk.W, pady=10, padx=(10, 0))
        
        self.color_entry = ttk.Entry(color_frame, width=20)
        self.color_entry.grid(row=0, column=0, padx=(0, 15))
        self.color_entry.insert(0, color)
        
        self.color_preview = tk.Canvas(color_frame, width=50, height=25, 
                                        bg=color, relief="solid", bd=1)
        self.color_preview.grid(row=0, column=1)
        
        self.color_entry.bind("<KeyRelease>", self._update_color_preview)
        
        preset_colors = ["#E74C3C", "#E67E22", "#F39C12", "#2ECC71", 
                         "#1ABC9C", "#3498DB", "#9B59B6", "#34495E"]
        preset_frame = ttk.Frame(main_frame)
        preset_frame.grid(row=2, column=0, columnspan=2, pady=10)
        
        ttk.Label(preset_frame, text="预设颜色:").pack(side=tk.LEFT, padx=(0, 10))
        for i, clr in enumerate(preset_colors):
            btn = tk.Button(preset_frame, bg=clr, width=2, height=1,
                           relief=tk.RAISED, bd=1,
                           command=lambda c=clr: self._set_color(c))
            btn.pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(main_frame, orient=tk.HORIZONTAL).grid(row=3, column=0, columnspan=2, 
                                                               sticky=(tk.W, tk.E), pady=15)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=4, column=0, columnspan=2)
        
        ok_btn = ttk.Button(button_frame, text="确定", command=self._confirm, width=10)
        ok_btn.grid(row=0, column=0, padx=10)
        
        cancel_btn = ttk.Button(button_frame, text="取消", command=self.destroy, width=10)
        cancel_btn.grid(row=0, column=1, padx=10)
    
    def _set_color(self, color: str):
        self.color_entry.delete(0, tk.END)
        self.color_entry.insert(0, color)
        self._update_color_preview()
    
    def _update_color_preview(self, event=None):
        color = self.color_entry.get().strip()
        if color.startswith("#") and len(color) == 7:
            try:
                self.color_preview.config(bg=color)
            except tk.TclError:
                pass
    
    def _confirm(self):
        name = self.name_entry.get().strip()
        color = self.color_entry.get().strip()
        
        if not name:
            messagebox.showerror("错误", "请输入分类名称", parent=self)
            return
        
        if not color.startswith("#") or len(color) != 7:
            messagebox.showerror("错误", "颜色格式不正确，请使用十六进制格式（如 #FF0000）", parent=self)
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
        
        self._setup_window()
        self._setup_styles()
        self._create_widgets()
        
        try:
            self._refresh_data()
        except Exception as e:
            logger.error(f"Initial refresh failed: {e}", exc_info=True)
            messagebox.showerror("错误", f"初始化数据失败: {str(e)}", parent=self.root)
    
    def _setup_window(self):
        self.root.title("家庭食材管理工具")
        self.root.geometry("1200x750")
        self.root.minsize(900, 600)
        
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
    
    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure("Toolbar.TButton", padding=(15, 8), font=("Arial", 9))
        style.configure("Header.TLabel", font=("Arial", 11, "bold"))
        style.configure("Status.TLabel", font=("Arial", 9))
        style.configure("Category.TLabel", font=("Arial", 10))
        
        style.configure("Treeview", 
                       font=("Microsoft YaHei", 9),
                       rowheight=28,
                       fieldbackground="#fafafa")
        style.configure("Treeview.Heading", 
                       font=("Microsoft YaHei", 9, "bold"),
                       background="#e0e0e0")
        
        style.map("Treeview",
                 background=[("selected", "#4285f4")],
                 foreground=[("selected", "white")])
    
    def _create_widgets(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        self._create_toolbar(main_frame)
        self._create_category_panel(main_frame)
        self._create_content_panel(main_frame)
        self._create_status_bar(main_frame)
    
    def _create_toolbar(self, parent):
        toolbar_frame = ttk.Frame(parent)
        toolbar_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        toolbar_frame.columnconfigure(1, weight=1)
        
        buttons_frame = ttk.Frame(toolbar_frame)
        buttons_frame.grid(row=0, column=0, sticky=tk.W)
        
        ttk.Button(buttons_frame, text="➕ 添加食材", command=self._add_ingredient, 
                  style="Toolbar.TButton").grid(row=0, column=0, padx=(0, 5))
        ttk.Button(buttons_frame, text="✏️ 编辑食材", command=self._edit_ingredient,
                  style="Toolbar.TButton").grid(row=0, column=1, padx=5)
        ttk.Button(buttons_frame, text="🗑️ 删除食材", command=self._delete_ingredient,
                  style="Toolbar.TButton").grid(row=0, column=2, padx=5)
        
        ttk.Separator(buttons_frame, orient=tk.VERTICAL).grid(row=0, column=3, sticky=(tk.N, tk.S), padx=10)
        
        ttk.Button(buttons_frame, text="📁 分类管理", command=self._manage_categories,
                  style="Toolbar.TButton").grid(row=0, column=4, padx=5)
        
        ttk.Separator(buttons_frame, orient=tk.VERTICAL).grid(row=0, column=5, sticky=(tk.N, tk.S), padx=10)
        
        ttk.Button(buttons_frame, text="🔄 刷新", command=self._refresh_data,
                  style="Toolbar.TButton").grid(row=0, column=6, padx=5)
        
        search_frame = ttk.Frame(toolbar_frame)
        search_frame.grid(row=0, column=1, sticky=tk.E)
        
        ttk.Label(search_frame, text="搜索:").pack(side=tk.LEFT, padx=(0, 5))
        self.search_entry = ttk.Entry(search_frame, width=25)
        self.search_entry.pack(side=tk.LEFT, padx=(0, 5))
        self.search_entry.bind("<Return>", self._search_ingredients)
        
        ttk.Button(search_frame, text="搜索", command=self._search_ingredients,
                  width=8).pack(side=tk.LEFT, padx=2)
        ttk.Button(search_frame, text="清除", command=self._clear_search,
                  width=8).pack(side=tk.LEFT, padx=2)
    
    def _create_category_panel(self, parent):
        category_frame = ttk.LabelFrame(parent, text="分类筛选", padding="10")
        category_frame.grid(row=1, column=0, rowspan=2, sticky=(tk.N, tk.S), padx=(0, 10))
        
        category_frame.columnconfigure(0, weight=1)
        category_frame.rowconfigure(0, weight=1)
        
        list_frame = ttk.Frame(category_frame)
        list_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)
        
        self.category_listbox = tk.Listbox(list_frame, width=18, height=22,
                                            font=("Microsoft YaHei", 10),
                                            selectbackground="#4285f4",
                                            selectforeground="white",
                                            relief=tk.SOLID, bd=1)
        self.category_listbox.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.category_listbox.bind("<<ListboxSelect>>", self._on_category_select)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.category_listbox.yview)
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.category_listbox.configure(yscrollcommand=scrollbar.set)
    
    def _create_content_panel(self, parent):
        content_frame = ttk.LabelFrame(parent, text="食材列表", padding="10")
        content_frame.grid(row=1, column=1, rowspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        content_frame.columnconfigure(0, weight=1)
        content_frame.rowconfigure(0, weight=1)
        
        columns = ("id", "name", "category", "purchase_date", "expiry_date", 
                   "storage_location", "status", "days_remaining", "notes")
        
        self.tree = ttk.Treeview(content_frame, columns=columns, show="headings", 
                                  selectmode="browse")
        
        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="食材名称")
        self.tree.heading("category", text="分类")
        self.tree.heading("purchase_date", text="采购日期")
        self.tree.heading("expiry_date", text="保质期")
        self.tree.heading("storage_location", text="存储位置")
        self.tree.heading("status", text="状态")
        self.tree.heading("days_remaining", text="剩余天数")
        self.tree.heading("notes", text="备注")
        
        self.tree.column("id", width=50, minwidth=50, stretch=False)
        self.tree.column("name", width=160, minwidth=100)
        self.tree.column("category", width=100, minwidth=80)
        self.tree.column("purchase_date", width=100, minwidth=90, stretch=False)
        self.tree.column("expiry_date", width=100, minwidth=90, stretch=False)
        self.tree.column("storage_location", width=100, minwidth=80)
        self.tree.column("status", width=80, minwidth=70, stretch=False)
        self.tree.column("days_remaining", width=90, minwidth=70, stretch=False)
        self.tree.column("notes", width=150, minwidth=100)
        
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        v_scrollbar = ttk.Scrollbar(content_frame, orient=tk.VERTICAL, command=self.tree.yview)
        v_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.tree.configure(yscrollcommand=v_scrollbar.set)
        
        h_scrollbar = ttk.Scrollbar(content_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        h_scrollbar.grid(row=1, column=0, sticky=(tk.W, tk.E))
        self.tree.configure(xscrollcommand=h_scrollbar.set)
        
        self.tree.tag_configure("expired", foreground=ExpiryStatus.EXPIRED.color)
        self.tree.tag_configure("expiring_soon", foreground=ExpiryStatus.EXPIRES_SOON.color)
        self.tree.tag_configure("normal", foreground=ExpiryStatus.NORMAL.color)
        
        self.tree.bind("<Double-1>", lambda event: self._edit_ingredient())
    
    def _create_status_bar(self, parent):
        status_frame = ttk.Frame(parent)
        status_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        
        status_frame.columnconfigure(1, weight=1)
        
        self.status_label = ttk.Label(status_frame, text="就绪", style="Status.TLabel")
        self.status_label.grid(row=0, column=0, sticky=tk.W)
        
        self.stats_label = ttk.Label(status_frame, text="", style="Status.TLabel")
        self.stats_label.grid(row=0, column=1, sticky=tk.E)
    
    def _load_categories(self):
        try:
            self.category_listbox.delete(0, tk.END)
            self.category_listbox.insert(tk.END, "📋 全部分类")
            
            categories = self.service.get_all_categories()
            for cat in categories:
                self.category_listbox.insert(tk.END, f"📁 {cat['name']}")
        except Exception as e:
            logger.error(f"Error loading categories: {e}", exc_info=True)
            messagebox.showerror("错误", "加载分类列表失败", parent=self.root)
    
    def _on_category_select(self, event):
        try:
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
            
            self._refresh_ingredients_list()
        except Exception as e:
            logger.error(f"Error in category selection: {e}", exc_info=True)
            messagebox.showerror("错误", f"分类筛选失败: {str(e)}", parent=self.root)
    
    def _search_ingredients(self, event=None):
        try:
            keyword = self.search_entry.get().strip()
            self.current_search_keyword = keyword
            self._refresh_ingredients_list()
            self.status_label.config(text=f"搜索完成: {keyword}")
        except Exception as e:
            logger.error(f"Error searching ingredients: {e}", exc_info=True)
            messagebox.showerror("错误", f"搜索失败: {str(e)}", parent=self.root)
    
    def _clear_search(self):
        try:
            self.search_entry.delete(0, tk.END)
            self.current_search_keyword = ""
            self._refresh_ingredients_list()
            self.status_label.config(text="已清除搜索")
        except Exception as e:
            logger.error(f"Error clearing search: {e}", exc_info=True)
    
    def _refresh_ingredients_list(self):
        try:
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            if self.current_search_keyword:
                ingredients = self.service.search_ingredients_with_status(self.current_search_keyword)
            else:
                ingredients = self.service.get_ingredients_with_status(self.current_category_filter)
            
            for ing in ingredients:
                days_remaining = ing.get("days_remaining", 0)
                if days_remaining >= 0:
                    days_text = str(days_remaining)
                else:
                    days_text = f"过期{abs(days_remaining)}天"
                
                status = ing.get("status", "正常")
                if status == ExpiryStatus.EXPIRED.value:
                    tag = "expired"
                elif status == ExpiryStatus.EXPIRES_SOON.value:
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
                    status,
                    days_text,
                    ing["notes"] or "-"
                ), tags=(tag,))
            
            self._update_stats()
        except Exception as e:
            logger.error(f"Error refreshing ingredients list: {e}", exc_info=True)
            messagebox.showerror("错误", f"刷新食材列表失败: {str(e)}", parent=self.root)
    
    def _update_stats(self):
        try:
            stats = self.service.get_statistics()
            stats_text = (f"📊 总计: {stats['total']}  |  "
                         f"🟢 正常: {stats['normal']}  |  "
                         f"🟡 即将过期: {stats['expiring_soon']}  |  "
                         f"🔴 已过期: {stats['expired']}")
            self.stats_label.config(text=stats_text)
        except Exception as e:
            logger.error(f"Error updating stats: {e}", exc_info=True)
    
    def _refresh_data(self):
        try:
            self._load_categories()
            if self.category_listbox.size() > 0:
                self.category_listbox.selection_set(0)
            self._refresh_ingredients_list()
            self.status_label.config(text="✅ 数据已刷新")
        except Exception as e:
            logger.error(f"Error refreshing data: {e}", exc_info=True)
            messagebox.showerror("错误", f"刷新数据失败: {str(e)}", parent=self.root)
    
    def _add_ingredient(self):
        try:
            dialog = AddEditIngredientDialog(self.root, self.service)
            if dialog.result:
                data = dialog.result
                ingredient_id = self.service.add_ingredient(
                    data["name"], data["purchase_date"], data["expiry_date"],
                    data["storage_location"], data["category_id"], data["notes"]
                )
                self._refresh_ingredients_list()
                self.status_label.config(text=f"✅ 已添加食材: {data['name']}")
        except ValueError as e:
            logger.warning(f"Validation error adding ingredient: {e}")
            messagebox.showwarning("警告", str(e), parent=self.root)
        except Exception as e:
            logger.error(f"Error adding ingredient: {e}", exc_info=True)
            messagebox.showerror("错误", f"添加食材失败: {str(e)}", parent=self.root)
    
    def _edit_ingredient(self):
        try:
            selected = self.tree.selection()
            if not selected:
                messagebox.showwarning("警告", "请先选择要编辑的食材", parent=self.root)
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
                    success = self.service.update_ingredient(
                        ingredient_id, data["name"], data["purchase_date"], data["expiry_date"],
                        data["storage_location"], data["category_id"], data["notes"]
                    )
                    if success:
                        self._refresh_ingredients_list()
                        self.status_label.config(text=f"✅ 已更新食材: {data['name']}")
        except ValueError as e:
            logger.warning(f"Validation error editing ingredient: {e}")
            messagebox.showwarning("警告", str(e), parent=self.root)
        except Exception as e:
            logger.error(f"Error editing ingredient: {e}", exc_info=True)
            messagebox.showerror("错误", f"编辑食材失败: {str(e)}", parent=self.root)
    
    def _delete_ingredient(self):
        try:
            selected = self.tree.selection()
            if not selected:
                messagebox.showwarning("警告", "请先选择要删除的食材", parent=self.root)
                return
            
            item = self.tree.item(selected[0])
            values = item["values"]
            ingredient_id = values[0]
            ingredient_name = values[1]
            
            if messagebox.askyesno("确认", f"确定要删除食材 '{ingredient_name}' 吗？", parent=self.root):
                success = self.service.delete_ingredient(ingredient_id)
                if success:
                    self._refresh_ingredients_list()
                    self.status_label.config(text=f"✅ 已删除食材: {ingredient_name}")
                else:
                    messagebox.showerror("错误", "删除失败", parent=self.root)
        except Exception as e:
            logger.error(f"Error deleting ingredient: {e}", exc_info=True)
            messagebox.showerror("错误", f"删除食材失败: {str(e)}", parent=self.root)
    
    def _manage_categories(self):
        try:
            dialog = CategoryManagerDialog(self.root, self.service)
            if dialog.result:
                self._load_categories()
                self._refresh_ingredients_list()
        except Exception as e:
            logger.error(f"Error in category manager: {e}", exc_info=True)
            messagebox.showerror("错误", f"分类管理出错: {str(e)}", parent=self.root)
