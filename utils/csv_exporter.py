import csv


def export_packets_to_csv(file_path, packets):
    headers = [
        "Time",
        "Source IP",
        "Source Host",
        "Destination IP",
        "Destination Host",
        "Protocol",
        "Size",
        "Country",
        "City",
        "External Destination"
    ]

    with open(file_path, mode="w", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(headers)

        for packet in packets:
            writer.writerow([
                packet.get("time", ""),
                packet.get("src_ip", ""),
                packet.get("src_host", ""),
                packet.get("dst_ip", ""),
                packet.get("dst_host", ""),
                packet.get("protocol", ""),
                packet.get("size", ""),
                packet.get("dst_country", ""),
                packet.get("dst_city", ""),
                "Yes" if packet.get("dst_is_external", False) else "No"
            ])