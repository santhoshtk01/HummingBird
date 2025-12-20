import logging
import socket
import select
import threading
from collections import deque
from utils import handle_alert

logging.basicConfig(filename='server.log', level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')


HOST = "localhost"
UDP_PORT = 5000
TCP_PORT = 5001
CONNECTION_LIMIT = 500
METRICS_MAPPING = {
    0: "CPU",
    1: "MEM",
    2: "DISK-R",
    3: "DISK-W",
    4: "NET-U",
    5: "NET-D",
}

# "ipv4-address" : deque with limit=120
storage = {}

server_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
server_udp.bind((HOST, UDP_PORT))
logging.info(f"UDP server listening on {HOST}:{UDP_PORT}")


def start_tcp_server():

    active_connections = 0

    # Create an epoll object
    epoll = select.epoll()

    server_tcp = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_tcp.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_tcp.bind((HOST, TCP_PORT))

    server_tcp.listen()
    server_tcp.setblocking(False)
    logging.info(f"TCP server listening on {HOST}:{TCP_PORT}")

    # Register the server on the epoll
    epoll.register(server_tcp.fileno(), select.EPOLLIN)

    fd_to_socket = {
        server_tcp.fileno(): server_tcp
    }

    fd_to_client_addr = {}

    while True:

        # Pick only the File Descriptors that has an event.
        events = epoll.poll()

        for fd, event in events:
            sock = fd_to_socket[fd]

            # If the sock is the server, then the event is a new connection.
            if sock is server_tcp:

                # Check if maximum limit is reached.
                if active_connections < CONNECTION_LIMIT:
                    client_socket, client_addr = server_tcp.accept()
                    client_socket.setblocking(False)
                    epoll.register(client_socket.fileno(), select.EPOLLIN)

                    # Mapping the File descriptors with client socket and client address
                    fd_to_socket[client_socket.fileno()] = client_socket
                    fd_to_client_addr[client_socket.fileno()] = client_addr[0]
                    active_connections += 1

            # If the sock is not the server and event=1 the sock might have data.
            elif event & select.EPOLLIN:
                alert = sock.recv(1024)

                if alert == b'':
                    # client disconnected
                    epoll.unregister(fd)
                    sock.close()
                    del fd_to_socket[fd]
                    del fd_to_client_addr[fd]
                    active_connections -= 1
                else:
                    alert_type, percent = list(alert)

                    # Start a new thread to show the time series
                    threading.Thread(target=handle_alert, args=(METRICS_MAPPING[alert_type], storage[fd_to_client_addr[fd]])).start()
                    logging.info(f"Received {alert_type} with {percent}%")

# Start the TCP server as a thread
threading.Thread(target=start_tcp_server).start()

while True:

    data, addr = server_udp.recvfrom(1024)

    # Create an entry in storage if not exist
    if addr[0] not in storage.keys():
        storage[addr[0]] = deque(maxlen=120)
    storage[addr[0]].append(list(data[2:]))
    seq = list(data)[0]
    server_udp.sendto(f"ACK-{seq + 1}".encode(), addr)
    logging.info(f"ACK-{seq + 1} sent.")

