import serial

def send_with_ack(port, baudrate, command):
    """
    发送串口数据包
    :param port: 串口号
    :param baudrate: 波特率
    :param command: 命令字节
    :param content: 内容字节数组
    """
    # 计算包长和校验和
    pkg_len = 0
    checksum = 0
    
    # 构造数据包
    packet = bytearray()
    packet.extend([0xA5, 0xB1])  # 包头
    packet.append(command)       # 命令
    packet.append(pkg_len)       # 包长
    packet.append(checksum)      # 校验和
    try:
        with serial.Serial(port, baudrate, timeout=1) as ser:
            ser.write(packet)
            while(True):
                data_len = ser.in_waiting()
                if data_len > 0:
                    bytes = ser.read(data_len)
                    print(str(bytes))
                    break
    except Exception as e:
        print(f"串口发送失败: {str(e)}")

def send_serial_data(port, baudrate, command, content):
    """
    发送串口数据包
    :param port: 串口号
    :param baudrate: 波特率
    :param command: 命令字节
    :param content: 内容字节数组
    """
    # 计算包长和校验和
    pkg_len = len(content)
    checksum = sum(content) & 0xFF
    
    # 构造数据包
    packet = bytearray()
    packet.extend([0xA5, 0xB1])  # 包头
    packet.append(command)       # 命令
    packet.append(pkg_len)       # 包长
    packet.extend(content)       # 内容
    packet.append(checksum)      # 校验和
    
    # 打开串口并发送
    try:
        with serial.Serial(port, baudrate, timeout=1) as ser:
            ser.write(packet)
            print(f"数据包发送成功: {packet.hex(' ')}")
    except Exception as e:
        print(f"串口发送失败: {str(e)}".encode('utf-8'))

def set_ssid_pwd(ssid, pwd):
    c = []
    c.append(ssid)  
    c.append(pwd)
    d='#'.join(c)
    send_serial_data("COM6", 115200, 0x01, d.encode('utf-8'))

def get_ssid_pwd():
    d=''
    send_serial_data("COM6", 115200, 0x02, d.encode('utf-8'))

# 使用示例
if __name__ == "__main__":
    # 示例数据
    set_ssid_pwd('ACCELaser-HD1_aa:b5:8e:ae:0a:4a', 'Yeesu123456')
    # get_ssid_pwd()