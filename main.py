import argparse
import json
from scheduler.models import Process
from scheduler.sim import simulate
from scheduler.visualize import pretty_metrics

def load_workload(path: str):
    """Load processes from a JSON workload file."""
    with open(path, "r") as f:
        data = json.load(f)
    procs = []
    for item in data["processes"]:
        procs.append(Process(
            pid=str(item["pid"]),
            arrival=int(item["arrival"]),
            burst=int(item["burst"]),
            priority=int(item.get("priority", 0))
        ))
    return procs

def pretty_gantt_custom(timeline):
    """Generate a clean ASCII Gantt chart from timeline dicts."""
    if not timeline:
        return ""

    line = "|"
    time_line = str(timeline[0]["start"])
    for entry in timeline:
        start = entry["start"]
        end = entry["end"]
        pid = str(entry["pid"])

        duration = end - start
        width = max(len(pid)+2, duration)  # minimum width or scale by duration
        line += f" {pid.center(width)} |"
        time_line += " " * (width + 2) + str(end)
    return line + "\n" + time_line

def pretty_table(per_process):
    """Print per-process metrics in aligned columns."""
    headers = ["PID", "Arr", "Burst", "Prio", "Comp", "Turn", "Wait", "Resp"]
    header_line = "{:<5} {:<5} {:<5} {:<5} {:<5} {:<5} {:<5} {:<5}".format(*headers)
    print(header_line)
    print("-"*len(header_line))

    for pid, row in sorted(per_process.items(), key=lambda x: x[0]):
        print("{:<5} {:<5} {:<5} {:<5} {:<5} {:<5} {:<5} {:<5}".format(
            pid,
            row["arrival"],
            row["burst"],
            row["priority"],
            row["completion"],
            row["turnaround"],
            row["waiting"],
            row["response"]
        ))

def pretty_metrics_custom(metrics):
    """Print scheduler metrics in aligned format, excluding jain_fairness_wait and makespan."""
    exclude_keys = {"jain_fairness_wait", "makespan"}
    print("\nMetrics")
    print("-"*40)
    for k, v in metrics.items():
        if k not in exclude_keys: 
            print(f"{k:<25}: {v}")

def main():
    parser = argparse.ArgumentParser(description="CPU Scheduler Simulator with custom DABP")
    parser.add_argument("--algo", type=str, required=True,
                        choices=["FCFS","SJF","RR","PRIORITY","DABP"],
                        help="Scheduling algorithm")
    parser.add_argument("--workload", type=str, required=True, help="Path to workload JSON")
    parser.add_argument("--rr_q", type=int, default=4, help="RR quantum")
    parser.add_argument("--alpha", type=float, default=0.5, help="DABP: exponential smoothing factor for burst prediction")
    parser.add_argument("--gamma", type=float, default=0.2, help="DABP: linear aging weight per time unit")
    parser.add_argument("--sjf_weight", type=float, default=1.0, help="DABP: weight for 1/tau in score")
    parser.add_argument("--tau0", type=float, default=-1.0, help="DABP: initial tau (<=0 to use mean burst)")
    args = parser.parse_args()

    procs = load_workload(args.workload)
    params = {
        "rr_q": args.rr_q,
        "alpha": args.alpha,
        "gamma": args.gamma,
        "sjf_weight": args.sjf_weight,
    }
    if args.tau0 > 0:
        params["tau0"] = args.tau0

    result = simulate(procs, args.algo, params)

    # Print Gantt chart
    print("\nGantt Chart")
    print("-"*60)
    print(pretty_gantt_custom(result.timeline))

    # Print per-process table
    print("\nPer-Process Metrics")
    print("-"*40)
    pretty_table(result.per_process)

    # Print overall metrics
    pretty_metrics_custom(result.metrics)

if __name__ == "__main__":
    main()
