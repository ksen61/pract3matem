import numpy as np
import matplotlib.pyplot as plt
import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib
matplotlib.use('TkAgg')
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class TransportProblemSolver:
    def __init__(self, root):
        self.root = root
        self.root.title("Решение транспортной задачи - Метод северо-западного угла")
        self.root.geometry("1200x800")
        
        self.costs = None
        self.supply = None
        self.demand = None
        self.n = 0
        self.m = 0
        self.allocation = None
        self.steps = []
        self.current_step = 0
        
        self.setup_ui()
    
    def setup_ui(self):
        main_container = ttk.Frame(self.root)
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.canvas = tk.Canvas(main_container)
        
        v_scrollbar = ttk.Scrollbar(main_container, orient="vertical", command=self.canvas.yview)
        h_scrollbar = ttk.Scrollbar(main_container, orient="horizontal", command=self.canvas.xview)
        
        self.scrollable_frame = ttk.Frame(self.canvas)
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        self.canvas.pack(side="left", fill="both", expand=True)
        v_scrollbar.pack(side="right", fill="y")
        h_scrollbar.pack(side="bottom", fill="x")
        
        self.canvas.bind("<MouseWheel>", self._on_mousewheel_vertical)
        self.canvas.bind("<Shift-MouseWheel>", self._on_mousewheel_horizontal)
        self.scrollable_frame.bind("<MouseWheel>", self._on_mousewheel_vertical)
        self.scrollable_frame.bind("<Shift-MouseWheel>", self._on_mousewheel_horizontal)
        
        input_frame = ttk.LabelFrame(self.scrollable_frame, text="Ввод данных", padding=10)
        input_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(input_frame, text="Количество поставщиков:").grid(row=0, column=0, padx=5, pady=5)
        self.supply_var = tk.StringVar(value="3")
        ttk.Entry(input_frame, textvariable=self.supply_var, width=10).grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(input_frame, text="Количество потребителей:").grid(row=0, column=2, padx=5, pady=5)
        self.demand_var = tk.StringVar(value="3")
        ttk.Entry(input_frame, textvariable=self.demand_var, width=10).grid(row=0, column=3, padx=5, pady=5)
        
        ttk.Button(input_frame, text="Создать матрицу", 
                  command=self.create_matrix).grid(row=0, column=4, padx=10, pady=5)
        
        self.matrix_frame = ttk.LabelFrame(self.scrollable_frame, text="Матрица стоимостей", padding=10)
        self.matrix_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.supply_demand_frame = ttk.LabelFrame(self.scrollable_frame, text="Запасы и заявки", padding=10)
        self.supply_demand_frame.pack(fill=tk.X, pady=(0, 10))
        
        button_frame = ttk.Frame(self.scrollable_frame)
        button_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(button_frame, text="Решить задачу", 
                  command=self.solve_problem).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Очистить", 
                  command=self.clear_all).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Случайный пример", 
                  command=self.random_example).pack(side=tk.LEFT, padx=5)
        
        self.animation_control_frame = ttk.LabelFrame(self.scrollable_frame, text="Управление просмотром", padding=10)
        self.animation_control_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.viz_frame = ttk.LabelFrame(self.scrollable_frame, text="Визуализация решения", padding=10)
        self.viz_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        
    def _on_mousewheel_vertical(self, event):
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")
    
    def _on_mousewheel_horizontal(self, event):
        self.canvas.xview_scroll(int(-1*(event.delta/120)), "units")
    
    def create_matrix(self):
        try:
            self.n = int(self.supply_var.get())
            self.m = int(self.demand_var.get())
            
            if self.n <= 0 or self.m <= 0:
                messagebox.showerror("Ошибка", "Количество должно быть положительным числом")
                return
                
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректные числа")
            return
        
        for widget in self.matrix_frame.winfo_children():
            widget.destroy()
        for widget in self.supply_demand_frame.winfo_children():
            widget.destroy()
        
        ttk.Label(self.matrix_frame, text="Стоимости перевозок:").grid(row=0, column=0, columnspan=self.m+2, pady=5)
        
        for j in range(self.m):
            ttk.Label(self.matrix_frame, text=f"B{j+1}", font='Arial 10 bold').grid(row=1, column=j+1, padx=3, pady=2)
        
        self.cost_entries = []
        for i in range(self.n):
            ttk.Label(self.matrix_frame, text=f"A{i+1}", font='Arial 10 bold').grid(row=i+2, column=0, padx=5, pady=2)
            row_entries = []
            for j in range(self.m):
                entry = ttk.Entry(self.matrix_frame, width=8)
                entry.grid(row=i+2, column=j+1, padx=3, pady=2)
                entry.insert(0, "0")
                row_entries.append(entry)
            self.cost_entries.append(row_entries)
        
        ttk.Label(self.supply_demand_frame, text="Запасы поставщиков:", font='Arial 10 bold').pack(anchor=tk.W, pady=5)
        supply_frame = ttk.Frame(self.supply_demand_frame)
        supply_frame.pack(fill=tk.X, pady=5)
        
        self.supply_entries = []
        for i in range(self.n):
            ttk.Label(supply_frame, text=f"A{i+1}:").pack(side=tk.LEFT, padx=5)
            entry = ttk.Entry(supply_frame, width=8)
            entry.pack(side=tk.LEFT, padx=5)
            entry.insert(0, "0")
            self.supply_entries.append(entry)
        
        ttk.Label(self.supply_demand_frame, text="Заявки потребителей:", font='Arial 10 bold').pack(anchor=tk.W, pady=5)
        demand_frame = ttk.Frame(self.supply_demand_frame)
        demand_frame.pack(fill=tk.X, pady=5)
        
        self.demand_entries = []
        for j in range(self.m):
            ttk.Label(demand_frame, text=f"B{j+1}:").pack(side=tk.LEFT, padx=5)
            entry = ttk.Entry(demand_frame, width=8)
            entry.pack(side=tk.LEFT, padx=5)
            entry.insert(0, "0")
            self.demand_entries.append(entry)
    
    def get_input_data(self):
        try:
            self.costs = np.zeros((self.n, self.m))
            for i in range(self.n):
                for j in range(self.m):
                    self.costs[i, j] = float(self.cost_entries[i][j].get())
            
            self.supply = np.zeros(self.n)
            for i in range(self.n):
                self.supply[i] = float(self.supply_entries[i].get())
            
            self.demand = np.zeros(self.m)
            for j in range(self.m):
                self.demand[j] = float(self.demand_entries[j].get())
                
            return True
            
        except ValueError:
            messagebox.showerror("Ошибка", "Проверьте правильность введенных данных")
            return False
    
    def balance_problem(self):
        total_supply = np.sum(self.supply)
        total_demand = np.sum(self.demand)
        
        print(f"Общие запасы: {total_supply}")
        print(f"Общие заявки: {total_demand}")
        
        if total_supply == total_demand:
            print("Задача сбалансирована")
            return self.costs, self.supply, self.demand
        
        elif total_supply < total_demand:
            deficit = total_demand - total_supply
            print(f"Добавляем фиктивного поставщика A{self.n+1} с запасом {deficit}")
            new_row = np.zeros((1, self.m))
            self.costs = np.vstack([self.costs, new_row])
            self.supply = np.append(self.supply, deficit)
            self.n += 1
            
        else:
            surplus = total_supply - total_demand
            print(f"Добавляем фиктивного потребителя B{self.m+1} с заявкой {surplus}")
            new_col = np.zeros((self.n, 1))
            self.costs = np.hstack([self.costs, new_col])
            self.demand = np.append(self.demand, surplus)
            self.m += 1
            
        print("Задача сбалансирована")
        return self.costs, self.supply, self.demand
    
    def northwest_corner_method(self):
        allocation = np.zeros((self.n, self.m))
        supply_copy = self.supply.copy()
        demand_copy = self.demand.copy()
        
        i, j = 0, 0
        self.steps = []
        
        step_count = 1
        while i < self.n and j < self.m:
            quantity = min(supply_copy[i], demand_copy[j])
            
            if quantity > 0:
                allocation[i, j] = quantity
                supply_copy[i] -= quantity
                demand_copy[j] -= quantity
                
                step_info = {
                    'step': step_count,
                    'i': i, 'j': j, 
                    'quantity': quantity,
                    'cost': self.costs[i, j],
                    'remaining_supply': supply_copy.copy(),
                    'remaining_demand': demand_copy.copy(),
                    'allocation': allocation.copy()
                }
                self.steps.append(step_info)
                step_count += 1
                
            if supply_copy[i] == 0:
                i += 1
            else:
                j += 1
        
        total_cost = np.sum(allocation * self.costs)
        return allocation, total_cost
    
    def setup_animation_controls(self):
        for widget in self.animation_control_frame.winfo_children():
            widget.destroy()
        
        control_frame = ttk.Frame(self.animation_control_frame)
        control_frame.pack(fill=tk.X, pady=5)
        
        self.prev_btn = ttk.Button(control_frame, text="◀ Назад", 
                                  command=self.prev_step, state=tk.DISABLED)
        self.prev_btn.pack(side=tk.LEFT, padx=5)
        
        self.step_label = ttk.Label(control_frame, text="Шаг: 0/0")
        self.step_label.pack(side=tk.LEFT, padx=10)
        
        self.next_btn = ttk.Button(control_frame, text="Вперед ▶", 
                                  command=self.next_step, state=tk.DISABLED)
        self.next_btn.pack(side=tk.LEFT, padx=5)
        
        self.step_slider = ttk.Scale(control_frame, from_=0, to=0, orient=tk.HORIZONTAL,
                                   command=self.on_slider_change)
        self.step_slider.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10)
        
        self.auto_btn = ttk.Button(control_frame, text="▶ Автопроигрывание", 
                                  command=self.toggle_auto_play)
        self.auto_btn.pack(side=tk.LEFT, padx=5)
        
        self.auto_playing = False
    
    def prev_step(self):
        if self.current_step > 0:
            self.current_step -= 1
            self.update_visualization()
    
    def next_step(self):
        if self.current_step < len(self.steps):
            self.current_step += 1
            self.update_visualization()
    
    def on_slider_change(self, value):
        step = int(float(value))
        if step != self.current_step and 0 <= step <= len(self.steps):
            self.current_step = step
            self.update_visualization()
    
    def toggle_auto_play(self):
        if not self.auto_playing:
            self.auto_playing = True
            self.auto_btn.config(text="⏸ Стоп")
            self.auto_play()
        else:
            self.auto_playing = False
            self.auto_btn.config(text="▶ Автопроигрывание")
    
    def auto_play(self):
        if self.auto_playing and self.current_step < len(self.steps):
            self.next_step()
            self.root.after(1000, self.auto_play) 
    
    def update_visualization(self):
        if not hasattr(self, 'canvas_viz'):
            return
            
        ax = self.ax
        
        ax.clear()
        
        if self.current_step < len(self.steps):
            step = self.steps[self.current_step]
            current_allocation = step['allocation']
            
            ax.set_title(f'ШАГ {step["step"]}: A{step["i"]+1}→B{step["j"]+1} = {step["quantity"]}\n' +
                        f'Остаток у A{step["i"]+1}: {step["remaining_supply"][step["i"]]} | ' +
                        f'Остаток у B{step["j"]+1}: {step["remaining_demand"][step["j"]]}', 
                        fontsize=14, fontweight='bold', color='blue')
            
            im = ax.imshow(current_allocation, cmap='YlOrRd', aspect='auto')
            
            for i in range(self.n):
                for j in range(self.m):
                    if current_allocation[i, j] > 0:
                        ax.text(j, i, f'{current_allocation[i, j]}\n({self.costs[i, j]})',
                               ha='center', va='center', fontweight='bold',
                               bbox=dict(boxstyle="round,pad=0.3", facecolor='lightgreen', alpha=0.9))
                    else:
                        ax.text(j, i, f'({self.costs[i, j]})',
                               ha='center', va='center', color='gray', alpha=0.7)
            
            ax.set_xticks(range(self.m))
            ax.set_yticks(range(self.n))
            ax.set_xticklabels([f'B{j+1}' for j in range(self.m)], fontweight='bold')
            ax.set_yticklabels([f'A{i+1}' for i in range(self.n)], fontweight='bold')
            
        else:
            ax.set_title('ФИНАЛЬНОЕ РЕШЕНИЕ', fontsize=16, fontweight='bold', color='green')
            
            im = ax.imshow(self.allocation, cmap='YlOrRd', aspect='auto')
            
            for i in range(self.n):
                for j in range(self.m):
                    if self.allocation[i, j] > 0:
                        ax.text(j, i, f'{self.allocation[i, j]}\n({self.costs[i, j]})',
                               ha='center', va='center', fontweight='bold',
                               bbox=dict(boxstyle="round,pad=0.3", facecolor='lightgreen', alpha=0.9))
            
            ax.set_xticks(range(self.m))
            ax.set_yticks(range(self.n))
            ax.set_xticklabels([f'B{j+1}' for j in range(self.m)], fontweight='bold')
            ax.set_yticklabels([f'A{i+1}' for i in range(self.n)], fontweight='bold')
            
            ax.text(0.5, -0.15, f'ОБЩАЯ СТОИМОСТЬ: {self.total_cost} у.е.', 
                    transform=ax.transAxes, ha='center', fontsize=14, fontweight='bold',
                    bbox=dict(boxstyle="round,pad=0.5", facecolor='gold', alpha=0.9))
        
        plt.tight_layout()
        self.canvas_viz.draw()
        
        self.update_controls()
    
    def update_controls(self):
        total_steps = len(self.steps)
        self.step_label.config(text=f"Шаг: {self.current_step}/{total_steps}")
        
        self.step_slider.config(from_=0, to=total_steps)
        self.step_slider.set(self.current_step)
        
        self.prev_btn.config(state=tk.NORMAL if self.current_step > 0 else tk.DISABLED)
        self.next_btn.config(state=tk.NORMAL if self.current_step < total_steps else tk.DISABLED)
    
    def solve_problem(self):
        if not self.get_input_data():
            return
        
        self.balance_problem()
        
        self.allocation, self.total_cost = self.northwest_corner_method()
        
        self.setup_animation_controls()
        
        self.visualize_solution()

        self.current_step = 0
        self.update_visualization()
    
    def visualize_solution(self):
        for widget in self.viz_frame.winfo_children():
            widget.destroy()
        
        self.fig, self.ax = plt.subplots(figsize=(12, 8))
        self.canvas_viz = FigureCanvasTkAgg(self.fig, self.viz_frame)
        self.canvas_viz.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    
    def clear_all(self):
        self.supply_var.set("3")
        self.demand_var.set("3")
        for widget in self.matrix_frame.winfo_children():
            widget.destroy()
        for widget in self.supply_demand_frame.winfo_children():
            widget.destroy()
        for widget in self.viz_frame.winfo_children():
            widget.destroy()
        for widget in self.animation_control_frame.winfo_children():
            widget.destroy()
        for widget in self.results_frame.winfo_children():
            widget.destroy()
        
        self.auto_playing = False
    
    def random_example(self):
        self.supply_var.set("3")
        self.demand_var.set("4")
        self.create_matrix()
        
        for i in range(3):
            for j in range(4):
                self.cost_entries[i][j].delete(0, tk.END)
                self.cost_entries[i][j].insert(0, str(np.random.randint(1, 11)))
        
        for i in range(3):
            self.supply_entries[i].delete(0, tk.END)
            self.supply_entries[i].insert(0, str(np.random.randint(50, 151)))
        
        for j in range(4):
            self.demand_entries[j].delete(0, tk.END)
            self.demand_entries[j].insert(0, str(np.random.randint(30, 101)))

def main():
    root = tk.Tk()
    app = TransportProblemSolver(root)
    root.mainloop()

if __name__ == "__main__":
    main()