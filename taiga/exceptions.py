import json


class TaigaException(Exception):  # noqa: N818
    pass


class TaigaRestException(TaigaException):  # noqa: N818
    def __init__(self, uri, status_code, message="", method="GET"):
        self.uri = uri
        self.status_code = status_code
        self.method = method
        try:
            json_message = json.loads(message)
        except ValueError:
            pass
        if not message:
            message = "Status: {} on URI: {}".format(status_code, uri)
        super().__init__(message)
