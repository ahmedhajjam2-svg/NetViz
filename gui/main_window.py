from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QComboBox, QTableWidget, QTableWidgetItem,
    QMessageBox, QHeaderView, QFrame, QSplitter, QLineEdit,
    QFileDialog
)
from PyQt6.QtCore import Qt, QTimer
from core.tshark_sniffer import TsharkSniffer
from gui.charts_widget import ChartsWidget
from gui.map_widget import MapWidget
from utils.csv_exporter import export_packets_to_csv


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("NetViz - Real-Time Network Traffic Monitor")
        self.setGeometry(100, 100, 1550, 950)

        self.sniffer = TsharkSniffer(
            packet_callback=self.handle_packet,
            status_callback=self.update_status
        )

        self.pending_packets = []
        self.captured_packets = []
        self.max_rows = 500

        self.init_ui()
        self.load_interfaces()

        self.ui_timer = QTimer()
        self.ui_timer.timeout.connect(self.flush_pending_packets)
        self.ui_timer.start(200)

        self.chart_timer = QTimer()
        self.chart_timer.timeout.connect(self.charts_widget.refresh_charts)
        self.chart_timer.start(1000)

        self.map_timer = QTimer()
        self.map_timer.timeout.connect(self.map_widget.refresh_map)
        self.map_timer.start(10000)

    def init_ui(self):
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f0ebeb;
            }

            QWidget {
                color: #111827;
                font-size: 13px;
            }

            QLabel {
                color: #111827;
                font-size: 13px;
            }

            QPushButton {
                background-color: #2563eb;
                color: white;
                border: ;
                border-radius: 8px;
                padding: 8px 14px;
                font-size: 13px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #1d4ed8;
            }
            QPushButton:pressed {
                background-color: #1e40af;
            }

            QComboBox, QLineEdit {
                background-color: white;
                color: #111827;
                border: 1px solid #d1d5db;
                border-radius: 8px;
                padding: 6px 10px;
                min-height: 28px;
                font-size: 13px;
                selection-background-color: #2563eb;
                selection-color: white;
            }

            QComboBox QAbstractItemView {
                background-color: white;
                color: #111827;
                border: 1px solid #d1d5db;
                selection-background-color: #2563eb;
                selection-color: white;
                outline: 0;
            }

            QComboBox::drop-down {
                border: none;
                background: gray;
            }

            QTableWidget {
                background-color: white;
                color: #111827;
                alternate-background-color: #f9fafb;
                border: 1px solid #d1d5db;
                border-radius: 8px;
                gridline-color: #e5e7eb;
                font-size: 12px;
                selection-background-color: #dbeafe;
                selection-color: #111827;
            }

            QTableWidget::item {
                color: #111827;
                padding: 4px;
            }

            QHeaderView::section {
                background-color: #e5e7eb;
                color: #111827;
                padding: 6px;
                border: none;
                font-weight: bold;
            }
        """)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(14, 14, 14, 14)
        main_layout.setSpacing(12)

        title_label = QLabel("NetViz - Real-Time Network Traffic Monitor")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setStyleSheet("""
            QLabel {
                font-size: 22px;
                font-weight: bold;
                color: #111827;
                padding: 8px;
            }
        """)
        main_layout.addWidget(title_label)

        controls_card = QFrame()
        controls_card.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #e5e7eb;
                border-radius: 12px;
            }
        """)
        controls_layout = QHBoxLayout()
        controls_layout.setContentsMargins(14, 14, 14, 14)
        controls_layout.setSpacing(10)

        interface_label = QLabel("Interface:")
        interface_label.setStyleSheet("font-weight: 600;")

        self.interface_combo = QComboBox()
        self.interface_combo.setMinimumWidth(280)

        self.start_button = QPushButton("Start Capture")
        self.stop_button = QPushButton("Stop Capture")
        self.export_button = QPushButton("Export CSV")

        controls_layout.addWidget(interface_label)
        controls_layout.addWidget(self.interface_combo)
        controls_layout.addStretch()
        controls_layout.addWidget(self.start_button)
        controls_layout.addWidget(self.stop_button)
        controls_layout.addWidget(self.export_button)

        controls_card.setLayout(controls_layout)
        main_layout.addWidget(controls_card)

        top_splitter = QSplitter(Qt.Orientation.Horizontal)

        # ---------- Left: table ----------
        table_card = QFrame()
        table_card.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #e5e7eb;
                border-radius: 12px;
            }
        """)
        table_layout = QVBoxLayout()
        table_layout.setContentsMargins(12, 12, 12, 12)

        table_title = QLabel("Live Captured Connections")
        table_title.setStyleSheet("""
            QLabel {
                font-size: 16px;
                font-weight: bold;
                color: #111827;
                padding-bottom: 6px;
            }
        """)
        table_layout.addWidget(table_title)

        # ---------- Search/Filter Row ----------
        search_layout = QHBoxLayout()

        search_label = QLabel("Search:")
        search_label.setStyleSheet("font-weight: 600;")

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "Filter by IP, hostname, protocol, country, city..."
        )

        self.clear_filter_button = QPushButton("Clear Filter")
        self.clear_filter_button.setStyleSheet("""
            QPushButton {
                background-color: #6b7280;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px 14px;
                font-size: 13px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #4b5563;
            }
            QPushButton:pressed {
                background-color: #374151;
            }
        """)

        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_input)
        search_layout.addWidget(self.clear_filter_button)

        table_layout.addLayout(search_layout)

        self.packet_table = QTableWidget()
        self.packet_table.setColumnCount(9)
        self.packet_table.setHorizontalHeaderLabels([
            "Time",
            "Source IP",
            "Source Host",
            "Destination IP",
            "Destination Host",
            "Protocol",
            "Size",
            "Country",
            "City"
        ])

        header = self.packet_table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        self.packet_table.setAlternatingRowColors(True)
       

        table_layout.addWidget(self.packet_table)
        table_card.setLayout(table_layout)

        # ---------- Right: map ----------
        map_card = QFrame()
        map_card.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #e5e7eb;
                border-radius: 12px;
            }
        """)
        map_layout = QVBoxLayout()
        map_layout.setContentsMargins(12, 12, 12, 12)

        self.map_widget = MapWidget()
        map_layout.addWidget(self.map_widget)

        map_card.setLayout(map_layout)

        top_splitter.addWidget(table_card)
        top_splitter.addWidget(map_card)
        top_splitter.setSizes([950, 550])

        main_layout.addWidget(top_splitter, 3)

        metrics_card = QFrame()
        metrics_card.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #e5e7eb;
                border-radius: 12px;
            }
        """)

        metrics_layout = QVBoxLayout()
        metrics_layout.setContentsMargins(12, 12, 12, 12)

        self.charts_widget = ChartsWidget()
        metrics_layout.addWidget(self.charts_widget)

        metrics_card.setLayout(metrics_layout)
        main_layout.addWidget(metrics_card, 3)

        self.status_label = QLabel("Ready.")
        self.status_label.setStyleSheet("""
            QLabel {
                color: #374151;
                font-size: 12px;
                padding-left: 4px;
            }
        """)
        main_layout.addWidget(self.status_label)

        central_widget.setLayout(main_layout)

        self.start_button.clicked.connect(self.start_capture)
        self.stop_button.clicked.connect(self.stop_capture)
        self.export_button.clicked.connect(self.export_csv)
        self.search_input.textChanged.connect(self.apply_filter)
        self.clear_filter_button.clicked.connect(self.clear_filter)

    def load_interfaces(self):
        interfaces = self.sniffer.get_interfaces()

        if not interfaces:
            QMessageBox.critical(
                self,
                "Error",
                "No capture interfaces found. Check TShark installation."
            )
            return

        self.interface_combo.clear()

        for interface in interfaces:
            self.interface_combo.addItem(
                interface["display_name"],
                interface["index"]
            )

    def start_capture(self):
        interface_index = self.interface_combo.currentData()
        interface_name = self.interface_combo.currentText()

        if interface_index is None:
            self.update_status("No interface selected.")
            return

        self.packet_table.setRowCount(0)
        self.pending_packets.clear()
        self.captured_packets.clear()

        self.charts_widget.reset()
        self.charts_widget.set_interface_name(interface_name)
        self.map_widget.reset()

        self.sniffer.start_capture(interface_index)

    def stop_capture(self):
        self.sniffer.stop_capture()

    def handle_packet(self, packet):
        self.pending_packets.append(packet)

    def flush_pending_packets(self):
        if not self.pending_packets:
            return

        for packet in self.pending_packets:
            self.captured_packets.append(packet)
            self.charts_widget.add_packet(packet)

            if packet["dst_is_external"]:
                self.map_widget.add_external_connection(packet)

        self.pending_packets.clear()
        self.rebuild_table()

    def rebuild_table(self):
        filter_text = self.search_input.text().strip().lower()

        self.packet_table.setRowCount(0)

        packets_to_show = self.captured_packets
        if filter_text:
            packets_to_show = [
                packet for packet in self.captured_packets
                if self.packet_matches_filter(packet, filter_text)
            ]

        packets_to_show = packets_to_show[-self.max_rows:]

        for packet in packets_to_show:
            row = self.packet_table.rowCount()
            self.packet_table.insertRow(row)

            self.packet_table.setItem(row, 0, QTableWidgetItem(packet["time"]))
            self.packet_table.setItem(row, 1, QTableWidgetItem(packet["src_ip"]))
            self.packet_table.setItem(row, 2, QTableWidgetItem(packet["src_host"]))
            self.packet_table.setItem(row, 3, QTableWidgetItem(packet["dst_ip"]))
            self.packet_table.setItem(row, 4, QTableWidgetItem(packet["dst_host"]))
            self.packet_table.setItem(row, 5, QTableWidgetItem(packet["protocol"]))
            self.packet_table.setItem(row, 6, QTableWidgetItem(str(packet["size"])))
            self.packet_table.setItem(row, 7, QTableWidgetItem(packet["dst_country"]))
            self.packet_table.setItem(row, 8, QTableWidgetItem(packet["dst_city"]))

            if packet["dst_is_external"]:
                for col in range(self.packet_table.columnCount()):
                    item = self.packet_table.item(row, col)
                    if item:
                        item.setBackground(Qt.GlobalColor.yellow)
                        item.setForeground(Qt.GlobalColor.black)

        self.packet_table.scrollToBottom()

    def packet_matches_filter(self, packet, filter_text):
        searchable_values = [
            str(packet.get("time", "")),
            str(packet.get("src_ip", "")),
            str(packet.get("src_host", "")),
            str(packet.get("dst_ip", "")),
            str(packet.get("dst_host", "")),
            str(packet.get("protocol", "")),
            str(packet.get("size", "")),
            str(packet.get("dst_country", "")),
            str(packet.get("dst_city", ""))
        ]

        combined = " ".join(searchable_values).lower()
        return filter_text in combined

    def apply_filter(self):
        self.rebuild_table()

    def clear_filter(self):
        self.search_input.clear()

    def export_csv(self):
        if not self.captured_packets:
            QMessageBox.information(self, "Export CSV", "There is no captured data to export.")
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Export Captured Session",
            "netviz_capture.csv",
            "CSV Files (*.csv)"
        )

        if not file_path:
            return

        try:
            export_packets_to_csv(file_path, self.captured_packets)
            QMessageBox.information(self, "Export CSV", f"<span style='color:white; font-weight:bold;'>Captured session exported successfully:</span>\n<span style='color:white;'>{file_path}</span>")
        except Exception as e:
            QMessageBox.critical(self, "Export CSV", f"Failed to export CSV:\n{e}")

    def update_status(self, message):
        self.status_label.setText(message)