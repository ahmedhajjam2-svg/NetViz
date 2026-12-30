import socket
import threading
from core.geo_locator import GeoLocator


class PacketParser:
    def __init__(self):
        self.hostname_cache = {}
        self.lock = threading.Lock()
        self.geo_locator = GeoLocator()

    def parse_packet(self, timestamp, src_ip, dst_ip, protocol, frame_len):
        src_ip = src_ip.strip() if src_ip else "N/A"
        dst_ip = dst_ip.strip() if dst_ip else "N/A"
        protocol = protocol.strip().upper() if protocol else "N/A"
        frame_len = frame_len.strip() if frame_len else "0"

        if src_ip == "N/A" and dst_ip == "N/A":
            return None

        if protocol == "N/A":
            return None

        try:
            size = int(frame_len)
        except ValueError:
            size = 0

        src_host = self.resolve_hostname(src_ip) if self.is_real_ip(src_ip) else src_ip
        dst_host = self.resolve_hostname(dst_ip) if self.is_real_ip(dst_ip) else dst_ip

        dst_geo = self.geo_locator.lookup(dst_ip) if self.is_real_ip(dst_ip) else {
            "is_external": False,
            "country": "N/A",
            "city": "N/A",
            "latitude": None,
            "longitude": None
        }

        packet = {
            "time": timestamp,
            "src_ip": src_ip,
            "dst_ip": dst_ip,
            "protocol": protocol,
            "size": size,
            "src_host": src_host,
            "dst_host": dst_host,
            "dst_is_external": dst_geo["is_external"],
            "dst_country": dst_geo["country"],
            "dst_city": dst_geo["city"],
            "dst_latitude": dst_geo["latitude"],
            "dst_longitude": dst_geo["longitude"]
        }

        return packet

    def is_real_ip(self, value):
        if not value or value == "N/A":
            return False

        if ":" in value:
            return False

        parts = value.split(".")
        if len(parts) != 4:
            return False

        try:
            return all(0 <= int(part) <= 255 for part in parts)
        except ValueError:
            return False

    def resolve_hostname(self, ip_address):
        with self.lock:
            if ip_address in self.hostname_cache:
                return self.hostname_cache[ip_address]

        try:
            hostname = socket.gethostbyaddr(ip_address)[0]
        except Exception:
            hostname = ip_address

        with self.lock:
            self.hostname_cache[ip_address] = hostname

        return hostname