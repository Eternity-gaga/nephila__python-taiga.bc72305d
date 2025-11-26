import json


class TaigaException(object):  # noqa: N818
    pass


class TaigaRestException(TaigaException):  # noqa: N818
    def __init__(self, uri, status_code, message='', method='GET'):
        """TODO: Implement this function"""
        self.uri = uri
        self.status_code = status_code
        self.method = method
        super().__init__(message)
