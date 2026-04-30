import json
import os
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox
class TrainingPlanner:
    def __init__(self, root):
        self.root = root
        self.root.title("Training Planner")
        self.root.geometry("800x600")
        self.trainings = []
        self.data_file = "trainings.json"
        self.load_data()
        self.create_widgets()
        self.refresh_table()
        self.update_type_filter()
    def create_widgets(self):
        input_frame = ttk.LabelFrame(self.root, text="Добавить тренировку", padding=10)
        input_frame.pack(fill="x", padx=10, pady=5)
        ttk.Label(input_frame, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.date_entry = ttk.Entry(input_frame, width=15)
        self.date_entry.grid(row=0, column=1, padx=5, pady=5)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        ttk.Label(input_frame, text="Тип тренировки:").grid(row=0, column=2, sticky="w", padx=5, pady=5)
        self.type_entry = ttk.Entry(input_frame, width=20)
        self.type_entry.grid(row=0, column=3, padx=5, pady=5)
        self.type_entry.insert(0, "Бег")
        ttk.Label(input_frame, text="Длительность (мин):").grid(row=0, column=4, sticky="w", padx=5, pady=5)
        self.duration_entry = ttk.Entry(input_frame, width=10)
        self.duration_entry.grid(row=0, column=5, padx=5, pady=5)
        add_btn = ttk.Button(input_frame, text="Добавить тренировку", command=self.add_training)
        add_btn.grid(row=0, column=6, padx=10, pady=5)
        filter_frame = ttk.LabelFrame(self.root, text="Фильтрация", padding=10)
        filter_frame.pack(fill="x", padx=10, pady=5)
        ttk.Label(filter_frame, text="Тип тренировки:").grid(row=0, column=0, sticky="w", padx=5)
        self.type_filter_var = tk.StringVar(value="Все")
        self.type_filter_combo = ttk.Combobox(filter_frame, textvariable=self.type_filter_var, state="readonly", width=20)
        self.type_filter_combo.grid(row=0, column=1, padx=5)
        self.type_filter_combo.bind("<<ComboboxSelected>>", lambda e: self.apply_filter())
        ttk.Label(filter_frame, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=2, sticky="w", padx=5)
        self.date_filter_entry = ttk.Entry(filter_frame, width=15)
        self.date_filter_entry.grid(row=0, column=3, padx=5)
        self.date_filter_entry.bind("<KeyRelease>", lambda e: self.apply_filter())
        reset_btn = ttk.Button(filter_frame, text="Сбросить фильтры", command=self.reset_filter)
        reset_btn.grid(row=0, column=4, padx=10)
        table_frame = ttk.Frame(self.root)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)
        scrollbar = ttk.Scrollbar(table_frame)
        scrollbar.pack(side="right", fill="y")
        self.tree = ttk.Treeview(table_frame, columns=("date", "type", "duration"), show="headings", yscrollcommand=scrollbar.set)
        self.tree.heading("date", text="Дата")
        self.tree.heading("type", text="Тип тренировки")
        self.tree.heading("duration", text="Длительность (мин)")
        self.tree.column("date", width=120)
        self.tree.column("type", width=200)
        self.tree.column("duration", width=120)
        self.tree.pack(fill="both", expand=True)
        scrollbar.config(command=self.tree.yview)
        delete_btn = ttk.Button(self.root, text="Удалить выбранную", command=self.delete_selected)
        delete_btn.pack(pady=5)
        save_btn = ttk.Button(self.root, text="Сохранить в JSON", command=self.save_data)
        save_btn.pack(pady=5)
    def validate_date(self, date_str):
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return True
        except ValueError:
            return False
    def validate_duration(self, duration_str):
        try:
            duration = float(duration_str)
            return duration > 0
        except ValueError:
            return False
    def add_training(self):
        date = self.date_entry.get().strip()
        training_type = self.type_entry.get().strip()
        duration = self.duration_entry.get().strip()
        if not date or not training_type or not duration:
            messagebox.showerror("Ошибка", "Все поля должны быть заполнены!")
            return
        if not self.validate_date(date):
            messagebox.showerror("Ошибка", "Неверный формат даты! Используйте ГГГГ-ММ-ДД")
            return
        if not self.validate_duration(duration):
            messagebox.showerror("Ошибка", "Длительность должна быть положительным числом!")
            return
        new_training = {
            "date": date,
            "type": training_type,
            "duration": float(duration)
        }
        self.trainings.append(new_training)
        self.save_data()
        self.refresh_table()
        self.update_type_filter()
        self.apply_filter()
        messagebox.showinfo("Успех", "Тренировка добавлена!")
        self.type_entry.delete(0, tk.END)
        self.duration_entry.delete(0, tk.END)
        self.type_entry.insert(0, "Бег")
    def delete_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите тренировку для удаления!")
            return
        for item in selected:
            values = self.tree.item(item, "values")
            for idx, t in enumerate(self.trainings):
                if t["date"] == values[0] and t["type"] == values[1] and float(t["duration"]) == float(values[2]):
                    del self.trainings[idx]
                    break
        self.save_data()
        self.refresh_table()
        self.update_type_filter()
        self.apply_filter()
        messagebox.showinfo("Успех", "Тренировка удалена!")
    def refresh_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for training in self.trainings:
            self.tree.insert("", "end", values=(training["date"], training["type"], training["duration"]))
    def update_type_filter(self):
        types = sorted(set(t["type"] for t in self.trainings))
        types.insert(0, "Все")
        self.type_filter_combo["values"] = types
        if self.type_filter_var.get() not in types:
            self.type_filter_var.set("Все")
    def apply_filter(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        selected_type = self.type_filter_var.get()
        filter_date = self.date_filter_entry.get().strip()
        filtered = self.trainings[:]
        if selected_type != "Все":
            filtered = [t for t in filtered if t["type"] == selected_type]
        if filter_date:
            if self.validate_date(filter_date):
                filtered = [t for t in filtered if t["date"] == filter_date]
            else:
                pass
        for training in filtered:
            self.tree.insert("", "end", values=(training["date"], training["type"], training["duration"]))
    def reset_filter(self):
        self.type_filter_var.set("Все")
        self.date_filter_entry.delete(0, tk.END)
        self.apply_filter()
    def load_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "r", encoding="utf-8") as f:
                    self.trainings = json.load(f)
            except (json.JSONDecodeError, IOError):
                self.trainings = []
        else:
            self.trainings = []
    def save_data(self):
        try:
            with open(self.data_file, "w", encoding="utf-8") as f:
                json.dump(self.trainings, f, indent=4, ensure_ascii=False)
        except IOError as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить данные: {e}")
if __name__ == "__main__":
    root = tk.Tk()
    app = TrainingPlanner(root)
    root.mainloop()