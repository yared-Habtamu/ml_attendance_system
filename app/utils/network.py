import socket

def get_lan_ip() -> str:
    """
    Finds the primary local IP address of the server machine.
    """
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # Attempt to connect to a public DNS IP (doesn't send any packets)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    except Exception:
        try:
            # Fallback for offline environments
            ip = socket.gethostbyname(socket.gethostname())
            if ip.startswith("127."):
                # If host resolution returns localhost, try to find another interface
                hostname, aliases, ip_list = socket.gethostbyname_ex(socket.gethostname())
                for address in ip_list:
                    if not address.startswith("127."):
                        ip = address
                        break
        except Exception:
            ip = "127.0.0.1"
    finally:
        s.close()
    return ip
