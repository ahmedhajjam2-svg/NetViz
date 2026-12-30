import subprocess
import threading
from core.packet_parser import PacketParser


class TsharkSniffer:
    def __init__(self, packet_callback=None, status_callback=None):
        self.packet_callback = packet_callback
        self.status_callback = status_callback
        self.process = None
        self.capture_thread = None
        self.is_running = False
        self.parser = PacketParser()

        # Change this if tshark is not in PATH
        self.tshark_path = "tshark"

    def get_interfaces(self):
        """
        Returns:
        [
            {"index": "1", "raw_name": "...", "display_name": "Wi-Fi"},
            {"index": "2", "raw_name": "...", "display_name": "Ethernet"}
        ]
        """
        try:
            result = subprocess.run(
                [self.tshark_path, "-D"],
                capture_output=True,
                text=True,
                check=True
            )

            lines = result.stdout.strip().splitlines()
            interfaces = []

            for line in lines:
                parts = line.split(".", 1)
                if len(parts) != 2:
                    continue

                index = parts[0].strip()
                raw_description = parts[1].strip()
                display_name = self._simplify_interface_name(raw_description)

                interfaces.append({
                    "index": index,
                    "raw_name": raw_description,
                    "display_name": display_name
                })

            return interfaces

        except Exception as e:
            if self.status_callback:
                self.status_callback(f"Error getting interfaces: {e}")
            return []

    def _simplify_interface_name(self, raw_description):
        """
        Convert long tshark interface strings into cleaner names.
        Example:
        '\\Device\\NPF_{...} (Wi-Fi)' -> 'Wi-Fi'
        """

        raw_description = raw_description.strip()

        if "(" in raw_description and ")" in raw_description:
            start = raw_description.rfind("(")
            end = raw_description.rfind(")")
            if start != -1 and end != -1 and end > start:
                clean_name = raw_description[start + 1:end].strip()
                if clean_name:
                    return clean_name

        return raw_description

    def start_capture(self, interface_index):
        if self.is_running:
            return

        command = [
            self.tshark_path,
            "-i", str(interface_index),
            "-l",
            "-T", "fields",
            "-E", "separator=|",
            "-E", "quote=n",
            "-e", "frame.time",
            "-e", "ip.src",
            "-e", "ip.dst",
            "-e", "_ws.col.Protocol",
            "-e", "frame.len"
        ]

        try:
            self.process = subprocess.Popen(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace"
            )
            self.is_running = True
            self.capture_thread = threading.Thread(target=self._read_output, daemon=True)
            self.capture_thread.start()

            if self.status_callback:
                self.status_callback("Capture started.")

        except Exception as e:
            if self.status_callback:
                self.status_callback(f"Failed to start capture: {e}")

    def stop_capture(self):
        if not self.is_running:
            return

        self.is_running = False

        if self.process:
            try:
                self.process.terminate()
            except Exception:
                pass
            self.process = None

        if self.status_callback:
            self.status_callback("Capture stopped.")

    def _read_output(self):
        try:
            while self.is_running and self.process and self.process.stdout:
                line = self.process.stdout.readline()
                if not line:
                    break

                line = line.strip()
                if not line:
                    continue

                parts = line.split("|")
                if len(parts) < 5:
                    continue

                timestamp = parts[0].strip()
                src_ip = parts[1].strip() if parts[1].strip() else "N/A"
                dst_ip = parts[2].strip() if parts[2].strip() else "N/A"
                protocol = parts[3].strip() if parts[3].strip() else "N/A"
                frame_len = parts[4].strip() if parts[4].strip() else "0"

                packet = self.parser.parse_packet(
                    timestamp=timestamp,
                    src_ip=src_ip,
                    dst_ip=dst_ip,
                    protocol=protocol,
                    frame_len=frame_len
                )

                if packet and self.packet_callback:
                    self.packet_callback(packet)

        except Exception as e:
            if self.status_callback:
                self.status_callback(f"Capture error: {e}")