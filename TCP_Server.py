import socket
import struct
import threading

# 创建 TCP Server
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind(('192.168.196.86', 8888))  # 绑定 IP 和端口
server_socket.listen(1)  # 监听连接
print("等待客户端连接...")

conn, addr = server_socket.accept()
print(f"客户端已连接：{addr}")

def create_packet(command, data): # 创建数据包  AA 66 04 01 02 03 04 0A
    header = b'\xAA\x66'  # 包头 
    length = len(data) + 1  # 包长（数据长度 + 命令长度）  01:设置转速  02:获取气压  03:获取电流
    checksum = (sum(data) + command) % 256  # 校验 
    packet = struct.pack(f'!2sB{length}sB', header, length, bytes([command]) + data, checksum)# 数据包结构 
    return packet

def parse_packet(packet): # 解析数据包
    header, length, payload, checksum = struct.unpack(f'!2sB{len(packet) - 4}sB', packet) 
    command = payload[0] 
    data = payload[1:] 
    if header != b'\xAA\x66' or checksum != (sum(data) + command) % 256: 
        raise ValueError("校验失败或包头错误") 
    return command, data

def handle_receive():
    while True:
        data = conn.recv(1024)  # 接收数据
        if not data:
            break
        try: 
            command, payload = parse_packet(data) 
            print(f"收到命令：{command}, 数据：{payload}") 
            if command == 1:  # 设置转速 
                print(f"设置转速为：{int.from_bytes(payload, 'big')}") 
            elif command == 2:  # 获取气压 
                response_data = b'\x00\x64'  # 模拟气压数据 
                response_packet = create_packet(2, response_data) 
                conn.sendall(response_packet) 
            elif command == 3:  # 获取电流 
                response_data = b'\x00\x32'  # 模拟电流数据 
                response_packet = create_packet(3, response_data) 
                conn.sendall(response_packet) 
            else: print("未知命令") 
        except Exception as e: 
            print(f"解析数据时出错：{e}")

def handle_send():
    while True:
        cmd = input("请输入要发送的命令(1=设置转速,2=请求气压,3=请求电流,exit=退出）：")
        if cmd == "exit":
            break
        elif cmd == "1":
            rpm = int(input("请输入转速数值(0-100整数):"))
            rpm_bytes = rpm.to_bytes(1, 'big')  # 假设转速用1字节表示
            packet = create_packet(1, rpm_bytes)
            conn.sendall(packet)
        elif cmd == "2":
            packet = create_packet(2, b'')  # 请求气压，不含数据
            conn.sendall(packet)
        elif cmd == "3":
            packet = create_packet(3, b'')  # 请求电流，不含数据
            conn.sendall(packet)
        else:
            print("未知命令")

# 使用线程分别处理接收和发送
recv_thread = threading.Thread(target=handle_receive)
send_thread = threading.Thread(target=handle_send)
recv_thread.start()
send_thread.start()
recv_thread.join()
send_thread.join()
# 关闭连接
conn.close()
server_socket.close()