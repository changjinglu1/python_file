import socket
import struct
import threading
from typing import Optional

HOST = '192.168.177.86'
PORT = 8888

HEADER = b'\xAA\x66'
HEADER_LEN = 2

send_lock = threading.Lock()
stop_event = threading.Event()


# 协议：length = 1(命令) + N(数据)
# 校验：checksum = (command + sum(data)) % 256
def create_packet(command: int, data: bytes) -> bytes: # 创建数据包  AA 66 04 01 02 03 04 0A
    length = len(data) + 1  # 包长（数据长度 + 命令长度）  01:设置转速  02:获取气压  03:获取电流
    checksum = (sum(data) + command) % 256  # 校验 
    packet = struct.pack(f'!2sB{length}sB', HEADER, length, bytes([command]) + data, checksum)# 数据包结构 
    return packet

def parse_packet_exact(packet: bytes): # 解析数据包
    # 按 length 字段严格解包与校验
    if len(packet) < 4:
        raise ValueError("packet too short")
    header, length = struct.unpack('!2sB', packet[:3])
    if header != HEADER:
        raise ValueError("bad header")
    expected_total = 2 + 1 + length + 1
    if len(packet) != expected_total:
        raise ValueError("packet len mismatch")
    payload = packet[3:3+length]
    checksum = packet[3+length]
    command = payload[0]
    data = payload[1:]
    if checksum != ((command + sum(data)) % 256):
        raise ValueError("bad checksum")
    return command, data

class Framer: # 用于处理 TCP 流中的数据包
    def __init__(self):
        self.buf = bytearray()

    def feed(self, chunk: bytes):
        self.buf.extend(chunk)

    def next_packet(self) -> Optional[bytes]:
        # 寻找包头
        while True:
            idx = self.buf.find(HEADER)
            if idx == -1:
                # 只保留可能作为包头前缀的最后1字节（如果恰好是 0xAA）
                self.buf[:] = self.buf[-1:] if self.buf[-1:] == b'\xAA' else b''
                return None
            # 丢弃包头前的噪声
            if idx > 0:
                del self.buf[:idx]

            # 至少需要 3 字节拿到 length
            if len(self.buf) < 3:
                return None

            length = self.buf[2]
            total = 2 + 1 + length + 1
            if len(self.buf) < total:
                return None  # 不足一包，继续等数据

            packet = bytes(self.buf[:total])
            del self.buf[:total]
            return packet

def safe_send(conn: socket.socket, packet: bytes): # 线程安全发送数据
    with send_lock:
        conn.sendall(packet)

def handle_receive(conn: socket.socket): # 接收数据线程
    conn.settimeout(0.5)  # 周期性检查 stop_event
    framer = Framer()
    while not stop_event.is_set():
        try:
            chunk = conn.recv(1024)
            if not chunk:
                print("客户端关闭连接")
                break
            framer.feed(chunk)
            while True:
                pkt = framer.next_packet()
                if pkt is None:
                    break
                try:
                    command, payload = parse_packet_exact(pkt)
                    print(f"收到命令：{command}, 数据：{payload.hex()}")
                    if command == 1:
                        print(f"设置转速为：{int.from_bytes(payload, 'big')}")
                    elif command == 2:
                        # 回应气压示例
                        response_data = b'\x00\x64'
                        safe_send(conn, create_packet(2, response_data))
                    elif command == 3:
                        # 回应电流示例
                        response_data = b'\x00\x32'
                        safe_send(conn, create_packet(3, response_data))
                    else:
                        print("未知命令")
                except Exception as e:
                    print(f"解析数据时出错：{e}")
        except socket.timeout:
            continue
        except OSError as e:
            if not stop_event.is_set():
                print(f"接收异常：{e}")
            break
    print("接收线程退出")

def handle_send(conn: socket.socket): # 发送数据线程
    # 统一约定：转速 0..100，用 1 字节
    while not stop_event.is_set():
        try:
            cmd = input("请输入命令(1=设置转速[0-100], 2=请求气压, 3=请求电流, exit=退出)：").strip()
        except (EOFError, KeyboardInterrupt):
            print("输入中断，准备退出发送线程")
            break

        if not cmd:
            continue
        if cmd.lower() in ("exit", "quit"):
            break

        try:
            if cmd == "1":
                rpm_str = input("请输入转速数值(0-100 整数)：").strip()
                rpm = int(rpm_str)
                if not (0 <= rpm <= 100):
                    print("范围错误：必须在 0-100。")
                    continue
                payload = rpm.to_bytes(1, 'big', signed=False)
                safe_send(conn, create_packet(1, payload))
            elif cmd == "2":
                safe_send(conn, create_packet(2, b''))  # 请求气压
            elif cmd == "3":
                safe_send(conn, create_packet(3, b''))  # 请求电流
            else:
                print("未知命令")
        except ValueError:
            print("请输入合法整数。")
        except (BrokenPipeError, ConnectionResetError, OSError) as e:
            print(f"发送失败：{e}")
            break

    print("发送线程退出")
    stop_event.set()  # 通知接收线程收尾
    try:
        conn.shutdown(socket.SHUT_WR)
    except Exception:
        pass

def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((HOST, PORT))
        server_socket.listen(1)
        print("等待客户端连接...")
        conn, addr = server_socket.accept()
        print(f"客户端已连接：{addr}")
        with conn:
            rt = threading.Thread(target=handle_receive, args=(conn,), daemon=True)
            st = threading.Thread(target=handle_send, args=(conn,), daemon=True)
            rt.start(); st.start()
            st.join()  # 优先等待发送线程结束
            stop_event.set()
            try:
                conn.shutdown(socket.SHUT_RDWR)
            except Exception:
                pass
            rt.join(timeout=1.0)
    print("服务器退出")

if __name__ == "__main__":
    main()