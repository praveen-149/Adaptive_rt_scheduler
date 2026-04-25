import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import copy

from main import Task, run_simulation, rm_scheduler, edf_scheduler


class SchedulerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Real-Time Scheduler Dashboard")
        self.root.geometry("1100x750")
        self.root.configure(bg="#1e1e1e")

        self.tasks_entries = []

        # HEADER
        tk.Label(root, text="Real-Time Scheduler Dashboard",
                 bg="#1e1e1e", fg="#00ffcc",
                 font=("Segoe UI", 18, "bold")).pack(pady=10)

        # INPUT FRAME
        top = tk.Frame(root, bg="#1e1e1e")
        top.pack(pady=5)

        ttk.Label(top, text="Number of Tasks").grid(row=0, column=0, padx=5)
        self.num_tasks_entry = ttk.Entry(top, width=8)
        self.num_tasks_entry.grid(row=0, column=1)

        ttk.Button(top, text="Create Tasks",
                   command=self.create_task_inputs).grid(row=0, column=2, padx=10)

        self.task_frame = tk.Frame(root, bg="#1e1e1e")
        self.task_frame.pack(pady=10)

        # SIMULATION
        bottom = tk.Frame(root, bg="#1e1e1e")
        bottom.pack()

        ttk.Label(bottom, text="Simulation Time").grid(row=0, column=0)
        self.sim_entry = ttk.Entry(bottom, width=8)
        self.sim_entry.grid(row=0, column=1)

        ttk.Button(bottom, text="Run Simulation",
                   command=self.run).grid(row=0, column=2, padx=10)

        # RESULT BOX
        self.result = tk.Text(root, height=6, width=90,
                              bg="#2d2d2d", fg="white",
                              font=("Consolas", 10))
        self.result.pack(pady=10)

        # GRAPH FRAME
        self.graph_frame = tk.Frame(root, bg="#1e1e1e")
        self.graph_frame.pack(fill="both", expand=True)

    # ---------------- CREATE INPUT ----------------
    def create_task_inputs(self):
        for w in self.task_frame.winfo_children():
            w.destroy()

        self.tasks_entries = []
        n = int(self.num_tasks_entry.get())

        headers = ["Exec", "Period", "Deadline", "Type"]
        for i, h in enumerate(headers):
            tk.Label(self.task_frame, text=h,
                     fg="#00ffcc", bg="#1e1e1e").grid(row=0, column=i, padx=10)

        for i in range(n):
            row = []
            for j in range(4):
                e = ttk.Entry(self.task_frame, width=10)
                e.grid(row=i+1, column=j, padx=10, pady=5)
                row.append(e)
            self.tasks_entries.append(row)

    # ---------------- READ INPUT ----------------
    def get_tasks(self):
        tasks = []
        for i, row in enumerate(self.tasks_entries):
            try:
                exec_time = int(row[0].get())
                period = int(row[1].get())
                deadline = int(row[2].get())
                task_type = row[3].get().lower()

                if task_type not in ["critical", "normal", "low"]:
                    raise ValueError

                tasks.append(Task(f"T{i+1}", exec_time, period, deadline, task_type))
            except:
                raise ValueError(f"Invalid input in Task {i+1}")

        return tasks

    # ---------------- RUN ----------------
    def run(self):
        try:
            tasks = self.get_tasks()
            sim_time = int(self.sim_entry.get())

            rm = run_simulation(copy.deepcopy(tasks), rm_scheduler, sim_time)
            edf = run_simulation(copy.deepcopy(tasks), edf_scheduler, sim_time)
            ad = run_simulation(copy.deepcopy(tasks), None, sim_time, True)

            # TEXT OUTPUT
            text = f"""
Algorithm     Miss    CPU     Avg RT
----------------------------------------
RM            {rm[0]:<7} {rm[1]:<7.1f} {rm[5]:.2f}
EDF           {edf[0]:<7} {edf[1]:<7.1f} {edf[5]:.2f}
Adaptive      {ad[0]:<7} {ad[1]:<7.1f} {ad[5]:.2f}

Dropped Tasks (Adaptive): {ad[2]}
"""
            self.result.delete(1.0, tk.END)
            self.result.insert(tk.END, text)

            self.show_graphs(rm, edf, ad)

        except Exception as e:
            messagebox.showerror("Error", str(e))

    # ---------------- GRAPHS ----------------
    def show_graphs(self, rm, edf, ad):

        for w in self.graph_frame.winfo_children():
            w.destroy()

        fig, axs = plt.subplots(2, 3, figsize=(10, 6))

        alg = ['RM', 'EDF', 'Adaptive']

        # 1 Deadline Miss
        axs[0, 0].bar(alg, [rm[0], edf[0], ad[0]])
        axs[0, 0].set_title("Deadline Misses")

        # 2 CPU
        axs[0, 1].bar(alg, [rm[1], edf[1], ad[1]])
        axs[0, 1].set_title("CPU Util (%)")

        # 3 Dropped
        axs[0, 2].bar(["Adaptive"], [ad[2]], color="red")
        axs[0, 2].set_title("Dropped Tasks")

        # 4 Response Time
        axs[1, 0].plot(rm[4], label="RM")
        axs[1, 0].plot(edf[4], label="EDF")
        axs[1, 0].plot(ad[4], label="Adaptive")

        if ad[4]:
            avg = sum(ad[4]) / len(ad[4])
            axs[1, 0].axhline(avg, linestyle='--', color='red', label="Avg Adaptive")

        axs[1, 0].set_title("Response Time")
        axs[1, 0].legend()

        # 5 Gantt (colored)
        color_map = {"T1": "red", "T2": "blue", "T3": "green", "Idle": "gray"}
        timeline = ad[3]

        for i, t in enumerate(timeline):
            axs[1, 1].barh(0, 1, left=i,
                           color=color_map.get(t, "black"))

        axs[1, 1].set_title("Adaptive Gantt")
        axs[1, 1].set_yticks([])

        # 6 Empty (for spacing)
        axs[1, 2].axis("off")

        plt.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=self.graph_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)


# RUN
if __name__ == "__main__":
    root = tk.Tk()
    app = SchedulerGUI(root)
    root.mainloop()