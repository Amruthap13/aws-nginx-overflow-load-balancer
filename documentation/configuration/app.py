"""Demo application used for the load-balancing test.

Each request takes two seconds so concurrent requests stay open long enough
to observe the Nginx connection limit during load testing.
"""
import socket
import time

from flask import Flask

app = Flask(__name__)


@app.route('/')
def home():
    time.sleep(2)
    return 'Served by ' + socket.gethostname() + '\n'
