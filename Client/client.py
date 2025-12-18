import socket
import time
from utils import read_perf_metrics

HOST = "localhost"
PORT = 5001

# Using 2 bytes for sequence number
MAX_SEQUENCE = 65536

# Buffer holds upto 5 un-acknowledged segment
BUFFER = {}

sequence_number = 0

# Create a UDP client socket
client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
client.connect((HOST, PORT))
client.setblocking(False)

while True:

    data_segment = read_perf_metrics()
    segment = bytes(((sequence_number,) + data_segment))

    # If `BUFFER` has data send it along with the current segment.
    if BUFFER:
        for seq_number, seg in BUFFER.items():
            client.sendto(seg, (HOST, PORT))

    # Send the current segment
    client.sendto(segment, (HOST, PORT))
    sequence_number = (sequence_number + 1) % MAX_SEQUENCE

    time.sleep(5.0)

    ack = None
    # Wait for ACK
    try:
        ack, address = client.recvfrom(1024)
    except BlockingIOError:
        pass

    if ack and ack.decode() == f"ACK-{sequence_number}":
        # If the segment was buffered.
        if sequence_number - 1 in BUFFER:
            del BUFFER[sequence_number - 1]
        print(f"ACK-{sequence_number} received.")
    else:
        BUFFER[sequence_number - 1] = segment

        if len(BUFFER) == 5:
            break

