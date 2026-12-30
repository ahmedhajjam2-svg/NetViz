import time
from collections import defaultdict

import psutil
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QSizePolicy, QScrollArea
)
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


class ChartsWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.current_interval_bytes = 0
        self.peak_bps = 0
        self.protocol_counter = defaultdict(int)
        self.last_update_time = time.time()
        self.current_interface_name = ""

        self.protocol_colors = [
            "#2563eb",  # blue
            "#10b981",  # green
            "#f59e0b",  # amber
            "#ef4444",  # red
            "#8b5cf6",  # violet
            "#6b7280"   # gray
        ]

        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setSpacing(14)
        self.setLayout(main_layout)

        # Top metrics row
        metrics_layout = QHBoxLayout()
        metrics_layout.setSpacing(12)

        self.current_bandwidth_card = self.create_metric_card(
            "Current Captured Bandwidth", "0 B/s"
        )
        self.current_bandwidth_value = self.current_bandwidth_card.findChild(QLabel, "value_label")

        self.peak_bandwidth_card = self.create_metric_card(
            "Peak Captured Bandwidth", "0 B/s"
        )
        self.peak_bandwidth_value = self.peak_bandwidth_card.findChild(QLabel, "value_label")

        self.interface_speed_card = self.create_metric_card(
            "Interface Link Speed", "Unknown"
        )
        self.interface_speed_value = self.interface_speed_card.findChild(QLabel, "value_label")

        metrics_layout.addWidget(self.current_bandwidth_card)
        metrics_layout.addWidget(self.peak_bandwidth_card)
        metrics_layout.addWidget(self.interface_speed_card)

        main_layout.addLayout(metrics_layout)

        # Bottom row: donut and legend
        bottom_layout = QHBoxLayout()
        bottom_layout.setSpacing(12)

        chart_card = QFrame()
        chart_card.setStyleSheet("""
            QFrame {
                background-color: #ffffff;
                border: 1px solid #e5e7eb;
                border-radius: 12px;
            }
        """)
        chart_layout = QVBoxLayout()
        chart_layout.setContentsMargins(1, 1, 1, 1)

        chart_title = QLabel("Protocol Distribution")
        chart_title.setStyleSheet("""
            QLabel {
                font-size: 16px;
                font-weight: bold;
                color: #111827;
                padding-bottom: 6px;
            }
        """)
        chart_layout.addWidget(chart_title)

        self.figure = Figure(figsize=(12, 12), facecolor="white")
        self.canvas = FigureCanvas(self.figure)
        self.canvas.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.ax = self.figure.add_subplot(111)

        chart_layout.addWidget(self.canvas)
        chart_card.setLayout(chart_layout)

        legend_card = QFrame()
        legend_card.setStyleSheet("""
            QFrame {
                background-color: #ffffff;
                border: 1px solid #e5e7eb;
                border-radius: 12px;
            }
        """)
        legend_layout = QVBoxLayout()
        legend_layout.setContentsMargins(1, 1, 1, 1)

        legend_title = QLabel("Protocol Legend")
        legend_title.setStyleSheet("""
            QLabel {
                font-size: 16px;
                font-weight: bold;
                color: #111827;
                padding-bottom: 6px;
            }
        """)
        legend_layout.addWidget(legend_title)

        self.legend_label = QLabel("No protocol data yet")
        self.legend_label.setWordWrap(True)
        self.legend_label.setTextFormat(Qt.TextFormat.RichText)
        self.legend_label.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.legend_label.setStyleSheet("""
            QLabel {
                font-size: 13px;
                color: #374151;
                line-height: 1.4;
                padding-right: 6px;
            }
        """)

        legend_scroll = QScrollArea()
        legend_scroll.setWidgetResizable(True)
        legend_scroll.setFrameShape(QFrame.Shape.NoFrame)
        legend_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        legend_scroll.setWidget(self.legend_label)

        legend_layout.addWidget(legend_scroll)

        legend_card.setLayout(legend_layout)

        bottom_layout.addWidget(chart_card, 2)
        bottom_layout.addWidget(legend_card, 2)

        main_layout.addLayout(bottom_layout)

    def create_metric_card(self, title, value):
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: #ffffff;
                border: 1px solid #e5e7eb;
                border-radius: 12px;
            }
        """)

        layout = QVBoxLayout()
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(6)

        title_label = QLabel(title)
        title_label.setStyleSheet("""
            QLabel {
                font-size: 13px;
                color: #6b7280;
                font-weight: 600;
            }
        """)

        value_label = QLabel(value)
        value_label.setObjectName("value_label")
        value_label.setStyleSheet("""
            QLabel {
                font-size: 24px;
                color: #111827;
                
            }
        """)

        layout.addWidget(title_label)
        layout.addWidget(value_label)
        card.setLayout(layout)

        return card

    def set_interface_name(self, interface_name):
        self.current_interface_name = interface_name
        self.update_interface_speed()

    def update_interface_speed(self):
        speed_text = "Unknown"

        try:
            stats = psutil.net_if_stats()
            if self.current_interface_name in stats:
                speed = stats[self.current_interface_name].speed
                if speed and speed > 0:
                    speed_text = f"{speed} Mbps"
        except Exception:
            speed_text = "Unknown"

        self.interface_speed_value.setText(speed_text)

    def add_packet(self, packet):
        try:
            size = int(packet["size"])
        except Exception:
            size = 0

        protocol = packet.get("protocol", "UNKNOWN")
        self.current_interval_bytes += size
        self.protocol_counter[protocol] += 1

    def refresh_charts(self):
        self.update_bandwidth_metrics()
        self.update_protocol_chart()

    def update_bandwidth_metrics(self):
        now = time.time()
        elapsed = max(now - self.last_update_time, 0.001)

        bytes_per_second = int(self.current_interval_bytes / elapsed)

        if bytes_per_second > self.peak_bps:
            self.peak_bps = bytes_per_second

        self.current_bandwidth_value.setText(self.format_rate(bytes_per_second))
        self.peak_bandwidth_value.setText(self.format_rate(self.peak_bps))

        self.current_interval_bytes = 0
        self.last_update_time = now
        self.update_interface_speed()

    def update_protocol_chart(self):
        self.ax.clear()

        if not self.protocol_counter:
            self.ax.text(
                0.5,
                0.5,
                "No protocol data yet",
                ha="center",
                va="center",
                fontsize=11,
                color="#6b7280"
            )
            self.ax.axis("off")
            self.canvas.draw()
            self.legend_label.setText("No protocol data yet")
            return

        sorted_protocols = sorted(
            self.protocol_counter.items(),
            key=lambda item: item[1],
            reverse=True
        )

        top_protocols = sorted_protocols[:5]
        other_count = sum(count for _, count in sorted_protocols[5:])

        labels = [proto for proto, _ in top_protocols]
        sizes = [count for _, count in top_protocols]

        if other_count > 0:
            labels.append("OTHER")
            sizes.append(other_count)

        colors = self.protocol_colors[:len(labels)]

        self.ax.pie(
            sizes,
            labels=None,
            startangle=90,
            colors=colors,
            wedgeprops={"width": 0.45, "edgecolor": "white"}
        )

        self.ax.set_title("Top Protocols", fontsize=12, color="#111827", pad=12)
        self.ax.axis("equal")
        self.canvas.draw()

        total = sum(sizes)
        legend_lines = []

        for i, (label, count) in enumerate(zip(labels, sizes)):
            percent = (count / total) * 100 if total else 0
            color = colors[i]

            legend_lines.append(
                f"<div style='margin-bottom:8px;'>"
                f"<span style='color:{color}; font-size:16px;'>●</span> "
                f"<b>{label}</b><br>"
                f"<span style='color:#6b7280;'>Count: {count} | {percent:.1f}%</span>"
                f"</div>"
            )

        self.legend_label.setText("".join(legend_lines))

    def reset(self):
        self.current_interval_bytes = 0
        self.peak_bps = 0
        self.protocol_counter.clear()
        self.last_update_time = time.time()

        self.current_bandwidth_value.setText("0 B/s")
        self.peak_bandwidth_value.setText("0 B/s")
        self.legend_label.setText("No protocol data yet")

        self.ax.clear()
        self.ax.text(
            0.5,
            0.5,
            "No protocol data yet",
            ha="center",
            va="center",
            fontsize=11,
            color="#6b7280"
        )
        self.ax.axis("off")
        self.canvas.draw()

    def format_rate(self, bytes_per_second):
        if bytes_per_second < 1024:
            return f"{bytes_per_second} B/s"
        elif bytes_per_second < 1024 * 1024:
            return f"{bytes_per_second / 1024:.1f} KB/s"
        else:
            return f"{bytes_per_second / (1024 * 1024):.2f} MB/s"