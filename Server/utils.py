import random
from collections import deque
import matplotlib.pyplot as plt


def handle_alert(alert_type: str, segments: deque):
    data = list(segments)
    plot_timeseries(alert_type + " Alert.", data)

def plot_timeseries(title, segments):
    """
    Plots CPU, MEM, DISK-R, DISK-W, NET-U, NET-D
    each in separate stacked subplots.
    """

    cpu     = [s[0] for s in segments]
    mem     = [s[1] for s in segments]
    disk_r  = [s[2] for s in segments]
    disk_w  = [s[3] for s in segments]
    net_u   = [s[4] for s in segments]
    net_d   = [s[5] for s in segments]

    x = range(len(segments))

    fig, axes = plt.subplots(6, 1, figsize=(12, 14), sharex=True)
    fig.suptitle(title, fontsize=16)

    # Section plots with colors
    axes[0].plot(x, cpu, color="red")
    axes[0].set_ylabel("CPU %")

    axes[1].plot(x, mem, color="blue")
    axes[1].set_ylabel("MEM %")

    axes[2].plot(x, disk_r, color="green")
    axes[2].set_ylabel("DISK-R")

    axes[3].plot(x, disk_w, color="orange")
    axes[3].set_ylabel("DISK-W")

    axes[4].plot(x, net_u, color="purple")
    axes[4].set_ylabel("NET-U")

    axes[5].plot(x, net_d, color="brown")
    axes[5].set_ylabel("NET-D")
    axes[5].set_xlabel("Samples")

    for ax in axes:
        ax.grid(True, linestyle="--", alpha=0.4)

    plt.tight_layout(rect=[0, 0, 1, 0.97])
    plt.show()
    plt.close()


def generate_sample_segments(n=60):
    """Generate n sample segments of [cpu, mem, dr, dw, nu, nd]."""
    segments = []
    for _ in range(n):
        cpu = random.randint(1, 100)
        mem = random.randint(1, 100)
        dr  = random.randint(0, 100)
        dw  = random.randint(0, 100)
        nu  = random.randint(0, 100)
        nd  = random.randint(0, 100)

        segments.append([cpu, mem, dr, dw, nu, nd])
    return segments


if __name__ == '__main__':
    # Example usage:
    segments = generate_sample_segments(120)
    plot_timeseries("Last 10 Minutes - Separate Metrics", segments)
