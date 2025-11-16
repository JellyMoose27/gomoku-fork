import socket
from _thread import *
import sys
# Server configuration
HOST = '192.168.1.13'  # Accept all connections
PORT = 5555

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

try:
    s.bind((HOST, PORT))
except socket.error as e:
    str(e)

s.listen(2)
print("Listening for connection")

def threaded_client(conn):
    
    reply = ""
    while True:
        try:
            data = conn.recv(4069)
            reply = data.decode("utf-8")

            if not data:
                print("Disconnected")
                break
            else:
                print("Received: ", reply)
                print("Sending: ", reply)

            conn.sendall(str.encode(reply))
        except:
            break


while True:
    conn, addr = s.accept()
    print("Connect to:", addr)

    start_new_thread(threaded_client, (conn))

