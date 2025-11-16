# client.py
import socket
import threading
import pickle
from queue import Queue
import struct

class Network:
    def __init__(self, server_ip=None, port=5555, host=False):
        self.server_ip = server_ip if server_ip else self._get_lan_ip()
        self.port = port
        self.host = host
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.msg_queue = Queue()
        self.running = False

    def _get_lan_ip(self):
        """return LAM IP address of the current machine (server)"""
        try:
            s = socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
            s.connect(("8.8.8.8",80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except Exception:
            return "127.0.0.1"

    # --- Internal helper: receive exact number of bytes ---
    def _recv_all(self, length):
        data = b""
        while len(data) < length:
            packet = self.sock.recv(length - len(data))
            if not packet:
                return None
            data += packet
        return data

    def start_host(self):
        try:
            self.sock.bind(("0.0.0.0", self.port))
            self.sock.listen()
            print("Waiting for connection...")
            conn, addr = self.sock.accept()
            print(f"Connected by {addr}")
            self.sock = conn
            self.running = True
            threading.Thread(target=self._listen, daemon=True).start()
            return True
        except Exception as e:
            print("Host error:", e)
            return False

    def connect(self):
        try:
            self.sock.connect((self.server_ip, self.port))
            print("Connected to host!")
            self.running = True
            threading.Thread(target=self._listen, daemon=True).start()
            return True
        except Exception as e:
            print("Connection error:", e)
            return False

    def _listen(self):
        while self.running:
            try:
                header = self._recv_all(4)
                if not header:
                    self.running = False
                    break

                msg_len = struct.unpack(">I", header)[0]
                data = self._recv_all(msg_len)
                if not data:
                    self.running = False
                    break

                msg = pickle.loads(data)
                self.msg_queue.put(msg)

            except Exception as e:
                print("Listen error:", e)
                self.running = False
                break

    # receive data
    def get_message(self):
        return self.msg_queue.get_nowait() if not self.msg_queue.empty() else None

    #send data
    def send_msg(self, msg):
        try:
            data = pickle.dumps(msg)
            header = struct.pack(">I", len(data))
            self.sock.sendall(header + data)
        except Exception as e:
            print("Send error:", e)

    def close(self):
        self.running = False
        try:
            self.sock.shutdown(socket.SHUT_RDWR)
        except:
            pass
        try:
            self.sock.close()
        except:
            pass