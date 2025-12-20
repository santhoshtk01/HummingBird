import socket
import time
import threading

from utils import read_perf_metrics

HOST = "localhost"
UDP_PORT = 5000
TCP_PORT = 5001
MAX_SEQUENCE = 65536
THRESHOLD = 95

sequence_number = 0

# Create a UDP client socket
client_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
client_udp.connect((HOST, UDP_PORT))
client_udp.setblocking(False)


# Send Alert through TCP.
# A, Metric_name, 0-5%
def send_alert(metric: tuple[str, float]):
    # Create a TCP connection
    client_tcp = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_tcp.connect((HOST, TCP_PORT))

    # Pack the alert message
    alert = bytes(['A', *metric])
    client_tcp.send(alert)
    client_tcp.close()
    print(f"Alert sent.")


def monitor_metrics(metrics: tuple):
    metric_names = ["CPU", "MEM", "DISK-R", "DISK-W", "NET-U", "NET-D"]

    for i in range(6):
        if metrics[i] >= THRESHOLD:
            # Create a thread and send
            alert_thread = threading.Thread(target=send_alert, args=((metric_names[i], metrics[i])))
            alert_thread.start()
            break

# SIMPLE STOP-AND-WAIT
while True:

    data_segment = read_perf_metrics()
    segment = bytes(((sequence_number,) + data_segment))

    # Send the current segment
    client_udp.sendto(segment, (HOST, UDP_PORT))
    sequence_number = (sequence_number + 1) % MAX_SEQUENCE

    time.sleep(5.0)

    ack, address = client_udp.recvfrom(1024)

    if ack and ack.decode() == f"ACK-{sequence_number}":
        print(f"ACK-{sequence_number} received.")


