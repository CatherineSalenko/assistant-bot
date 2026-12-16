from enum import Enum


class ErrorCode(Enum):
    NO_NETWORK = "no_network"
    OUTSIDE_SERVICE_ERROR = "outside_service_error"
    CITY_NOT_FOUND = "city_not_found"
