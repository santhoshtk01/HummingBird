import logging
import socket
import time
import threading
from utils import read_perf_metrics

logging.basicConfig(filename='client.log', level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')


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
def send_alert(metric_id, metric_value):
    # Create a TCP connection
    client_tcp = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_tcp.connect((HOST, TCP_PORT))

    # Pack the alert message
    alert = bytes([metric_id, metric_value])
    client_tcp.send(alert)
    client_tcp.close()
    logging.info(f"Alert sent.")


def monitor_metrics(metrics: tuple):
    for i in range(6):
        if metrics[i] >= THRESHOLD:
            # Create a thread and send
            alert_thread = threading.Thread(target=send_alert, args=(i, metrics[i]))
            alert_thread.start()
            break

while True:

    data_segment = read_perf_metrics()
    monitor_metrics(data_segment)
    segment = bytes(((sequence_number,) + data_segment))

    # Send the current segment
    client_udp.sendto(segment, (HOST, UDP_PORT))
    sequence_number = (sequence_number + 1) % MAX_SEQUENCE

    time.sleep(5.0)

    ack, address = client_udp.recvfrom(1024)

    if ack and ack.decode() == f"ACK-{sequence_number}":
        logging.info(f"ACK-{sequence_number} received.")


