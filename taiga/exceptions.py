import json


class TaigaException(Exception):  # noqa: N818
    pass


class TaigaRestException(TaigaException):

    def __init__(self, uri, status_code, message='', method='GET'):
        """TODO: Implement this function"""
        self.uri = uri
        self.status_code = status_code
        self.message = message
        self.method = method
        error_msg = f"{method} {uri} failed with status {status_code}"
        if message:
            error_msg += f": {message}"
        super().__init__(error_msg)
