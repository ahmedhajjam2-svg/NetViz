import ipaddress
from geoip2.database import Reader
from geoip2.errors import AddressNotFoundError


class GeoLocator:
    def __init__(self, db_path="resources/GeoLite2-City.mmdb"):
        self.db_path = db_path
        self.reader = None
        self.cache = {}

        try:
            self.reader = Reader(self.db_path)
        except Exception:
            self.reader = None

    def is_external_ip(self, ip_string):
        try:
            ip_obj = ipaddress.ip_address(ip_string)

            if ip_obj.is_private:
                return False
            if ip_obj.is_loopback:
                return False
            if ip_obj.is_multicast:
                return False
            if ip_obj.is_link_local:
                return False
            if ip_obj.is_reserved:
                return False

            return True
        except ValueError:
            return False

    def lookup(self, ip_string):
        if not self.reader:
            return {
                "is_external": False,
                "country": "N/A",
                "city": "N/A",
                "latitude": None,
                "longitude": None
            }

        if ip_string in self.cache:
            return self.cache[ip_string]

        if not self.is_external_ip(ip_string):
            result = {
                "is_external": False,
                "country": "Local/Private",
                "city": "N/A",
                "latitude": None,
                "longitude": None
            }
            self.cache[ip_string] = result
            return result

        try:
            response = self.reader.city(ip_string)

            result = {
                "is_external": True,
                "country": response.country.name or "Unknown",
                "city": response.city.name or "Unknown",
                "latitude": response.location.latitude,
                "longitude": response.location.longitude
            }

        except AddressNotFoundError:
            result = {
                "is_external": True,
                "country": "Unknown",
                "city": "Unknown",
                "latitude": None,
                "longitude": None
            }
        except Exception:
            result = {
                "is_external": True,
                "country": "Unknown",
                "city": "Unknown",
                "latitude": None,
                "longitude": None
            }

        self.cache[ip_string] = result
        return result

    def close(self):
        if self.reader:
            self.reader.close()