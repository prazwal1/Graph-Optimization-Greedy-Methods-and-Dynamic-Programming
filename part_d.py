"""
Part D: Dynamic Programming Scheduling
D1: Greedy interval scheduling (maximize number of non-overlapping jobs)
D2: Weighted interval scheduling with DP (maximize total reward)
Uses jobs.csv
"""

import csv
import bisect


def load_jobs(filepath):
    jobs = []
    with open(filepath) as f:
        reader = csv.DictReader(f)
        for row in reader:
            jobs.append({
                'id':     row['job_id'],
                'start':  int(row['start']),
                'finish': int(row['finish']),
                'reward': int(row['reward']),
            })
    return jobs


# ──────────────────────────────────────────────
# D1: Greedy — Maximize number of jobs
# ──────────────────────────────────────────────

def greedy_interval_scheduling(jobs):
    """
    Classic greedy algorithm: always pick the job with the earliest finish time
    that does not overlap with the last selected job.
    Maximizes the *count* of non-overlapping jobs.
    Time complexity: O(n log n) due to sorting.
    """
    sorted_jobs = sorted(jobs, key=lambda j: j['finish'])
    selected = []
    last_finish = -1

    for job in sorted_jobs:
        if job['start'] >= last_finish:   # no overlap
            selected.append(job)
            last_finish = job['finish']

    return selected


def run_greedy(filepath):
    print("=" * 60)
    print("D1: Greedy Interval Scheduling (Maximize Count)")
    print("=" * 60)
    jobs = load_jobs(filepath)
    selected = greedy_interval_scheduling(jobs)
    print("Selected jobs (sorted by finish time):")
    print(f"  {'Job':<8} {'Start':<8} {'Finish':<8} {'Reward'}")
    print("  " + "-" * 36)
    for j in selected:
        print(f"  {j['id']:<8} {j['start']:<8} {j['finish']:<8} {j['reward']}")
    print(f"\nTotal jobs selected: {len(selected)}")
    total_reward = sum(j['reward'] for j in selected)
    print(f"Total reward (incidental): {total_reward}")
    print()


# ──────────────────────────────────────────────
# D2: Weighted Interval Scheduling — DP
# ──────────────────────────────────────────────

def compute_p(jobs):
    """
    p(j) = index of last job that finishes before job j starts (0 = none).
    jobs must be sorted by finish time (1-indexed in logic, 0-indexed in list).
    Uses binary search for O(n log n).
    """
    finish_times = [j['finish'] for j in jobs]
    p = []
    for j in jobs:
        # Find rightmost job whose finish <= j['start']
        idx = bisect.bisect_right(finish_times, j['start']) - 1
        p.append(idx)   # -1 means no compatible predecessor
    return p


def weighted_interval_scheduling(jobs):
    """
    DP for weighted interval scheduling.
    Recurrence:
        OPT(j) = max( reward[j] + OPT(p(j)),  OPT(j-1) )
    where p(j) is the index of the latest non-overlapping predecessor.
    OPT(0) = 0 (base case, no jobs).
    Time complexity: O(n log n).
    """
    # Sort by finish time
    sorted_jobs = sorted(jobs, key=lambda j: j['finish'])
    n = len(sorted_jobs)
    p = compute_p(sorted_jobs)

    # dp[j] = max reward using jobs from {1..j} (1-indexed, dp[0]=0 is base)
    dp = [0] * (n + 1)
    for j in range(1, n + 1):
        job = sorted_jobs[j - 1]
        pred_val = dp[p[j - 1] + 1] if p[j - 1] >= 0 else dp[0]
        dp[j] = max(job['reward'] + pred_val, dp[j - 1])

    # Reconstruct optimal set
    selected = []
    j = n
    while j > 0:
        job = sorted_jobs[j - 1]
        pred_val = dp[p[j - 1] + 1] if p[j - 1] >= 0 else dp[0]
        if job['reward'] + pred_val >= dp[j - 1]:
            selected.append(job)
            j = p[j - 1] + 1 if p[j - 1] >= 0 else 0
        else:
            j -= 1

    selected.reverse()
    return dp, sorted_jobs, p, selected


def run_dp(filepath):
    print("=" * 60)
    print("D2: Weighted Interval Scheduling — DP")
    print("=" * 60)
    jobs = load_jobs(filepath)
    dp, sorted_jobs, p, selected = weighted_interval_scheduling(jobs)
    n = len(sorted_jobs)

    print("Jobs sorted by finish time:")
    print(f"  {'#':<5} {'Job':<8} {'Start':<8} {'Finish':<8} {'Reward':<8} {'p(j)'}")
    print("  " + "-" * 48)
    for i, (job, pi) in enumerate(zip(sorted_jobs, p)):
        pred_label = sorted_jobs[pi]['id'] if pi >= 0 else "None"
        print(f"  {i+1:<5} {job['id']:<8} {job['start']:<8} {job['finish']:<8} {job['reward']:<8} {pred_label}")

    print("\nRecurrence: OPT(j) = max( reward[j] + OPT(p(j)), OPT(j-1) )")
    print("Base case:  OPT(0) = 0\n")

    print("DP Table:")
    print(f"  {'j':<6}" + "".join(f"OPT({i})={dp[i]:<4}" for i in range(n + 1)))

    print(f"\nMaximum total reward: {dp[n]}")
    print("\nOptimal job selection:")
    print(f"  {'Job':<8} {'Start':<8} {'Finish':<8} {'Reward'}")
    print("  " + "-" * 36)
    for j in selected:
        print(f"  {j['id']:<8} {j['start']:<8} {j['finish']:<8} {j['reward']}")
    print(f"\nTotal reward: {sum(j['reward'] for j in selected)}")
    print()


# ──────────────────────────────────────────────
# Main
# ──────────────────────────────────────────────

if __name__ == '__main__':
    run_greedy('data/jobs.csv')
    run_dp('data/jobs.csv')
