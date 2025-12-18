import socket

HOST = "localhost"
PORT = 5001

server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
server.bind((HOST, PORT))

while True:

    data, addr = server.recvfrom(1024)
    print("Received message:", list(data))
    seq, seg_type, cpu, mem, disk_r, disk_w, net_u, net_d = list(data)

    server.sendto(f"ACK-{seq + 1}".encode(), addr)
    print(f"ACK-{seq + 1} sent.")




