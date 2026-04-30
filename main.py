import tkinter as tk
from tkinter import ttk, messagebox
import json
from datetime import datetime

class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Expense Tracker")
        self.expenses = self.load_data()

        # Создаём виджеты
        self.create_widgets()
        self.update_table()

    def create_widgets(self):
        # Поля ввода
        tk.Label(self.root, text="Сумма:").grid(row=0, column=0, padx=5, pady=5)
        self.amount_entry = tk.Entry(self.root)
        self.amount_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(self.root, text="Категория:").grid(row=1, column=0, padx=5, pady=5)
        self.category_combo = ttk.Combobox(self.root, values=["Еда", "Транспорт", "Развлечения", "Жильё", "Прочее"])
        self.category_combo.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(self.root, text="Дата (ГГГГ-ММ-ДД):").grid(row=2, column=0, padx=5, pady=5)
        self.date_entry = tk.Entry(self.root)
        self.date_entry.grid(row=2, column=1, padx=5, pady=5)

        # Кнопка добавления
        tk.Button(self.root, text="Добавить расход", command=self.add_expense).grid(row=3, column=0, columnspan=2, pady=10)

        # Таблица
        self.tree = ttk.Treeview(self.root, columns=("Сумма", "Категория", "Дата"), show="headings")
        self.tree.heading("Сумма", text="Сумма")
        self.tree.heading("Категория", text="Категория")
        self.tree.heading("Дата", text="Дата")
        self.tree.grid(row=4, column=0, columnspan=2, padx=5, pady=5)

        # Фильтрация
        tk.Label(self.root, text="Фильтр по категории:").grid(row=5, column=0, padx=5, pady=5)
        self.filter_combo = ttk.Combobox(self.root, values=["Все", "Еда", "Транспорт", "Развлечения", "Жильё", "Прочее"])
        self.filter_combo.set("Все")
        self.filter_combo.grid(row=5, column=1, padx=5, pady=5)

        tk.Label(self.root, text="Период с (ГГГГ-ММ-ДД):").grid(row=6, column=0, padx=5, pady=5)
        self.from_date_entry = tk.Entry(self.root)
        self.from_date_entry.grid(row=6, column=1, padx=5, pady=5)

        tk.Label(self.root, text="по (ГГГГ-ММ-ДД):").grid(row=7, column=0, padx=5, pady=5)
        self.to_date_entry = tk.Entry(self.root)
        self.to_date_entry.grid(row=7, column=1, padx=5, pady=5)

        tk.Button(self.root, text="Применить фильтр", command=self.apply_filter).grid(row=8, column=0, columnspan=2, pady=10)

        # Подсчёт суммы
        self.total_label = tk.Label(self.root, text="Общая сумма: 0")
        self.total_label.grid(row=9, column=0, columnspan=2, pady=5)

    def add_expense(self):
        try:
            amount = float(self.amount_entry.get())
            if amount <= 0:
                raise ValueError("Сумма должна быть положительной")

            category = self.category_combo.get()
            if not category:
                raise ValueError("Выберите категорию")

            date_str = self.date_entry.get()
            date = datetime.strptime(date_str, "%Y-%m-%d").date()

            self.expenses.append({
                "amount": amount,
                "category": category,
                "date": date_str
            })

            self.save_data()
            self.update_table()
            self.clear_inputs()

        except ValueError as e:
            messagebox.showerror("Ошибка", str(e))

    def update_table(self, filtered_expenses=None):
        for item in self.tree.get_children():
            self.tree.delete(item)

        expenses_to_show = filtered_expenses if filtered_expenses is not None else self.expenses

        total = 0
        for expense in expenses_to_show:
            self.tree.insert("", "end", values=(expense["amount"], expense["category"], expense["date"]))
            total += expense["amount"]

        self.total_label.config(text=f"Общая сумма: {total}")

    def apply_filter(self):
        category_filter = self.filter_combo.get()
        from_date_str = self.from_date_entry.get()
        to_date_str = self.to_date_entry.get()

        filtered = []
        for expense in self.expenses:
            # Фильтрация по категории
            if category_filter != "Все" and expense["category"] != category_filter:
                continue

            # Фильтрация по дате
            expense_date = datetime.strptime(expense["date"], "%Y-%m-%d").date()
            if from_date_str:
                from_date = datetime.strptime(from_date_str, "%Y-%m-%d").date()
                if expense_date < from_date:
                    continue
            if to_date_str:
                to_date = datetime.strptime(to_date_str, "%Y-%m-%d").date()
                if expense_date > to_date:
                    continue

            filtered.append(expense)

        self.update_table(filtered)

    def clear_inputs(self):
        self.amount_entry.delete(0, tk.END)
        self.category_combo.set("")
        self.date_entry.delete(0, tk.END)

    def load_data(self):
        try:
            with open("data.json", "r", encoding="utf-8") as f:
                return json.load(f)
        except FileNotFoundError:
            return []

    def save_data(self):
        with open("data.json", "w", encoding="utf-8") as f:
            json.dump(self.expenses, f, ensure_ascii=False, indent=4)

if __name__ == "__main__":
    root = tk.Tk()
    app = ExpenseTracker(root)
    root.mainloop()
