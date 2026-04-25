import matplotlib.pyplot as plt
import copy

# ---------------- JOB ----------------
class Job:
    def __init__(self, name, exec_time, deadline_time, task_type, period, release_time):
        self.name = name
        self.remaining_time = exec_time
        self.deadline_time = deadline_time
        self.task_type = task_type
        self.period = period
        self.release_time = release_time


# ---------------- TASK ----------------
class Task:
    def __init__(self, name, execution_time, period, deadline, task_type):
        self.name = name
        self.execution_time = execution_time
        self.period = period
        self.deadline = deadline
        self.task_type = task_type


# ---------------- SCHEDULERS ----------------
def rm_scheduler(jobs):
    return min(jobs, key=lambda j: j.period)

def edf_scheduler(jobs):
    return min(jobs, key=lambda j: j.deadline_time)


# 🔥 Overload Detection
def is_overloaded(jobs):
    return sum(j.remaining_time / j.period for j in jobs) > 1.0


# 🔥 SMART ADAPTIVE SCHEDULER
def adaptive_scheduler(jobs, dropped_counter):

    if is_overloaded(jobs):

        urgent = min(jobs, key=lambda j: j.deadline_time)

        if urgent.task_type == "critical":
            to_remove = [j for j in jobs if j.task_type == "low"]

            for j in to_remove:
                jobs.remove(j)
                dropped_counter[0] += 1

        # Priority
        critical = [j for j in jobs if j.task_type == "critical"]
        if critical:
            return min(critical, key=lambda j: j.deadline_time)

        normal = [j for j in jobs if j.task_type == "normal"]
        if normal:
            return min(normal, key=lambda j: j.deadline_time)

    return min(jobs, key=lambda j: j.deadline_time)


# ---------------- INPUT ----------------
def get_tasks():
    tasks = []
    n = int(input("Enter number of tasks: "))

    for i in range(n):
        print(f"\nTask {i+1}")
        name = f"T{i+1}"
        exec_time = int(input("  Execution Time: "))
        period = int(input("  Period: "))
        deadline = int(input("  Deadline: "))
        task_type = input("  Type (critical/normal/low): ").strip().lower()

        tasks.append(Task(name, exec_time, period, deadline, task_type))

    return tasks


# ---------------- SIMULATION ----------------
def run_simulation(tasks, scheduler, sim_time, is_adaptive=False):

    jobs = []
    deadline_miss = 0
    cpu_busy = 0
    dropped = [0]
    timeline = []
    response_times = []

    for time in range(sim_time):

        # Release jobs
        for task in tasks:
            if time % task.period == 0:
                jobs.append(
                    Job(
                        task.name,
                        task.execution_time,
                        time + task.deadline,
                        task.task_type,
                        task.period,
                        time
                    )
                )

        # Deadline miss
        for job in jobs[:]:
            if job.remaining_time > 0 and time >= job.deadline_time:
                deadline_miss += 1
                jobs.remove(job)

        ready_jobs = [j for j in jobs if j.remaining_time > 0]

        if ready_jobs:
            if is_adaptive:
                current = adaptive_scheduler(ready_jobs, dropped)
            else:
                current = scheduler(ready_jobs)

            if current:
                current.remaining_time -= 1
                cpu_busy += 1
                timeline.append(current.name)

                if current.remaining_time == 0:
                    finish_time = time + 1
                    response_time = finish_time - current.release_time
                    response_times.append(response_time)
                    jobs.remove(current)
            else:
                timeline.append("Idle")
        else:
            timeline.append("Idle")

    cpu_util = cpu_busy / sim_time * 100
    avg_rt = sum(response_times) / len(response_times) if response_times else 0

    return deadline_miss, cpu_util, dropped[0], timeline, response_times, avg_rt


# ---------------- VISUALIZATION ----------------
def plot_gantt(timeline, title):
    plt.figure(figsize=(10, 2))
    colors = {task: i for i, task in enumerate(set(timeline))}

    for i, task in enumerate(timeline):
        plt.barh(0, 1, left=i, color=plt.cm.tab20(colors[task]))

    plt.title(title)
    plt.xlabel("Time")
    plt.yticks([])
    plt.show()


def plot_latency(rt, title):
    plt.figure(figsize=(8,4))
    plt.plot(rt, marker='o')
    plt.title(title)
    plt.xlabel("Job Index")
    plt.ylabel("Response Time")
    plt.grid()
    plt.show()


# ---------------- MAIN ----------------
if __name__ == "__main__":

    tasks = get_tasks()
    sim_time = int(input("\nEnter Simulation Time: "))

    rm = run_simulation(copy.deepcopy(tasks), rm_scheduler, sim_time)
    edf = run_simulation(copy.deepcopy(tasks), edf_scheduler, sim_time)
    ad = run_simulation(copy.deepcopy(tasks), None, sim_time, True)

    print(f"\n{'Algorithm':<12} {'Miss':<8} {'CPU':<8} {'Avg RT'}")
    print("-" * 40)
    for name, res in zip(["RM","EDF","Adaptive"], [rm, edf, ad]):
        print(f"{name:<12} {res[0]:<8} {res[1]:<8.1f} {res[5]:.2f}")

    print(f"\nDropped Tasks (Adaptive): {ad[2]}")

    # Graphs
    alg = ['RM','EDF','Adaptive']
    misses = [rm[0], edf[0], ad[0]]
    cpu = [rm[1], edf[1], ad[1]]

    plt.figure()
    plt.subplot(2,1,1)
    plt.bar(alg, misses)
    plt.title("Deadline Misses")

    plt.subplot(2,1,2)
    plt.bar(alg, cpu)
    plt.title("CPU Utilization (%)")

    plt.tight_layout()
    plt.show()

    # Gantt
    plot_gantt(rm[3], "RM Gantt")
    plot_gantt(edf[3], "EDF Gantt")
    plot_gantt(ad[3], "Adaptive Gantt")

    # Latency
    plot_latency(rm[4], "RM Response Time")
    plot_latency(edf[4], "EDF Response Time")
    plot_latency(ad[4], "Adaptive Response Time")