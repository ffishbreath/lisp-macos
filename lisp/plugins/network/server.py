# This file is part of Linux Show Player
#
# Copyright 2018 Francesco Ceruti <ceppofrancy@gmail.com>
#
# Linux Show Player is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# Linux Show Player is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with Linux Show Player.  If not, see <http://www.gnu.org/licenses/>.

import logging
import socket
import socketserver
import sys
from threading import Thread
from wsgiref.simple_server import (
    WSGIServer,
    make_server,
    WSGIRequestHandler,
)

from lisp.ui.ui_utils import translate

logger = logging.getLogger(__name__)


class APIServer(WSGIServer):
    """WSGIServer that does not block on reverse DNS lookups on macOS.

    ``HTTPServer.server_bind()`` resolves the configured host name with
    ``socket.getfqdn()``. On macOS that lookup can go through mDNS and block
    the application startup for tens of seconds.
    """

    def server_bind(self):
        socketserver.TCPServer.server_bind(self)
        host, port = self.server_address[:2]
        if sys.platform == "darwin":
            self.server_name = host
        else:
            self.server_name = socket.getfqdn(host)
        self.server_port = port
        self.setup_environ()


class APIServerThread(Thread):
    def __init__(self, host, port, api):
        super().__init__(daemon=True)
        self.wsgi_server = make_server(
            host,
            port,
            api,
            server_class=APIServer,
            handler_class=APIRequestHandler,
        )

    def run(self):
        try:
            logger.info(
                translate(
                    "ApiServerInfo",
                    "Start serving network API at: http://{}:{}/",
                ).format(
                    self.wsgi_server.server_address[0],
                    self.wsgi_server.server_address[1],
                )
            )

            self.wsgi_server.serve_forever()

            logger.info(translate("APIServerInfo", "Stop serving network API"))
        except Exception:
            logger.exception(
                translate(
                    "ApiServerError", "Network API server stopped working."
                )
            )

    def stop(self):
        self.wsgi_server.shutdown()
        self.wsgi_server.server_close()

        self.join()


class APIRequestHandler(WSGIRequestHandler):
    """Implement custom logging."""

    def log_message(self, format, *args):
        logger.debug(format % args)
