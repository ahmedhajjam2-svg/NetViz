import urllib.request
import folium
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QFrame
from PyQt6.QtWebEngineWidgets import QWebEngineView
from core.geo_locator import GeoLocator


class MapWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.markers = {}
        self.my_location = self._get_my_location()
        self.init_ui()
        self.refresh_map()

    def _get_my_location(self):
        try:
            with urllib.request.urlopen("https://api.ipify.org", timeout=3) as resp:
                public_ip = resp.read().decode("utf-8").strip()
            geo = GeoLocator()
            loc = geo.lookup(public_ip)
            geo.close()
            if loc.get("latitude") is not None and loc.get("longitude") is not None:
                loc["ip"] = public_ip
                return loc
        except Exception:
            pass
        return None

    def init_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(8)
        self.setLayout(main_layout)

        title_label = QLabel("External Connections Map")
        title_label.setStyleSheet("""
            QLabel {
                font-size: 16px;
                font-weight: bold;
                color: #111827;
                padding-bottom: 6px;
            }
        """)
        main_layout.addWidget(title_label)

        container = QFrame()
        container.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #e5e7eb;
                border-radius: 12px;
            }
        """)

        container_layout = QVBoxLayout()
        container_layout.setContentsMargins(8, 8, 8, 8)

        self.web_view = QWebEngineView()
        container_layout.addWidget(self.web_view)

        container.setLayout(container_layout)
        main_layout.addWidget(container)

    def add_external_connection(self, packet):
        """
        packet is the dictionary produced by packet_parser.py
        """
        if not packet.get("dst_is_external", False):
            return

        latitude = packet.get("dst_latitude")
        longitude = packet.get("dst_longitude")

        if latitude is None or longitude is None:
            return

        key = packet["dst_ip"]

        self.markers[key] = {
            "ip": packet["dst_ip"],
            "host": packet["dst_host"],
            "country": packet["dst_country"],
            "city": packet["dst_city"],
            "protocol": packet["protocol"],
            "latitude": latitude,
            "longitude": longitude
        }

    def refresh_map(self):
        world_map = folium.Map(
            location=[20, 0],
            zoom_start=2,
            
            tiles="https://basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}.png?key=cb1_5x4i_1_7e281788cf74147478ec8a70",
            attr="CartoDB",
            API_key="cb1_5x4i_1_7e281788cf74147478ec8a70",

        )

        if self.my_location:
            my_popup = f"""
            <b>Your Location</b><br>
            <b>Public IP:</b> {self.my_location['ip']}<br>
            <b>Country:</b> {self.my_location['country']}<br>
            <b>City:</b> {self.my_location['city']}
            """
            folium.Marker(
                location=[self.my_location["latitude"], self.my_location["longitude"]],
                popup=folium.Popup(my_popup, max_width=300),
                tooltip="Your Location",
                icon=folium.Icon(color="red", icon="home")
            ).add_to(world_map)

        for marker_data in self.markers.values():
            popup_html = f"""
            <b>Destination IP:</b> {marker_data['ip']}<br>
            <b>Host:</b> {marker_data['host']}<br>
            <b>Country:</b> {marker_data['country']}<br>
            <b>City:</b> {marker_data['city']}<br>
            <b>Protocol:</b> {marker_data['protocol']}
            """

            folium.Marker(
                location=[marker_data["latitude"], marker_data["longitude"]],
                popup=folium.Popup(popup_html, max_width=300),
                tooltip=marker_data["host"],
                icon=folium.Icon(color="blue", icon="info-sign")
            ).add_to(world_map)

        html = world_map._repr_html_()
        self.web_view.setHtml(html)

    def reset(self):
        self.markers.clear()
        self.refresh_map()