### 🐦 Humming Bird
A small scale UDP&TCP based performance monitoring tool. This tool will be a great fit for monitoring
`CPU%, MEM%, DISK-READ%, DISK-WRITE%, NETWORK-UPLOAD%` and `NETWORK-DOWNLOAD%`. This project has two core components "server" and "client".
It Continuously sends the performance metrics to the server. If any of the above metrics touches 95% an alert is sent to the server. The server would then show the time-series analysis of the performance metrics upto past 120 data points.

`NOTE: If you have high end machines you can customize the data points as you need.`

---
### Key Features
- UDP-based performance monitoring
- Reliable TCP alerts
- Concurrent client handling upto 500
---
### 1. Client
The client is a lightweight program runs on any linux based systems. The client collects the performance metrics from
machine with an interval of `5.0` seconds. It uses python's `psutil` standard library to read this metrics.
As I have mentioned before if any of the metric reaches 95% a new thread will be created. The thread establishes a TCP
connection with the server on `PORT 5001` and sends the alert message. It ensures reliable transmission only on alert phase.
The rest of the data will be sent over UDP with sequence number. The limitation here is that whenever the data or ack
drops it just ignore it. In the future, I will try implement `selective-ARQ` flow control protocol.
---
#### 1.1 Running Client
In this case the client machine cannot be a Desktop computer essentially. This is actually intended for *servers* running
services. In linux based systems you can start the `client.py` as a background process, even if you start it as an
interactive process you see nothing. To start the process in background you just need to add `&` in a conventional way of running.

```bash
$ python3 Client/client.py &
```
---
### 2. Server
The server is a little bit memory heavy program. Before running the server make sure you have at-least
`~0.3 GB` of memory. The server only can handle **500** active TCP connections not because of computation capability.
For simplicity, I have used the `dict` with a deque of 120 limit. (i.e) ```storage = {"client_ip_address": dequeue(maxlen=120)}```.
So all the data coming from the client will be on memory. In the future, I will be implementing
a indexed database for the storage.
---
#### 2.1 Handle more clients
If you want to handle more clients > 500. Change the constant `CONNECTION_LIMIT` to whatever you want. But make sure,
you have enough memory to store that much data. I personally don't recommend to change this constant.
But if you are aware of the consequences you can go with it. You should also
consider the python's object overhead. In the future, I am planning to write this whole project in `C/C++` to reduce the
memory overhead introduced by python's object.
---
#### 2.2 Running Server
```bash
$ python3 Server/Server.py
```
Running the server as a interactive process would be good as you can see the logs. There is 
also a separate log file for both client and server.

---

### 3. Project Structure
```md
HummingBird/
├── Client/                # Client-side code for telemetry/alert probes
├── Server/                # Server-side code for receiving & processing data
├── .gitignore             # Files/folders to ignore in Git
├── DOCUMENTATION.md       # Detailed project documentation
├── LICENSE                # MIT License file
├── README.md              # Project overview and quick start
├── requirements.txt       # Python dependencies

```