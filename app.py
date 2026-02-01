import logging
from flask import Flask, Blueprint, request, has_request_context
from flask_restx import Api

from views.word_frequency import wrd_freq_namespace
from views.keywords import keywords_namespace

def register_endpoints(app, restplus_api: Api, api_blueprint: Blueprint):
    restplus_api.add_namespace(wrd_freq_namespace)
    restplus_api.add_namespace(keywords_namespace)

    app.register_blueprint(api_blueprint)

def create_restplus_api():
    api_blueprint = Blueprint('api', __name__, url_prefix='')

    restplus_api = Api(api_blueprint, title='WORD-FREQ-WIKI-API', version='1.0',
                       description='Words from wiki API ', doc="v1")

    return restplus_api, api_blueprint

class RequestFormatter(logging.Formatter):
    def format(self, record):
        if has_request_context():
            record.method = request.method
            record.path = request.path
            record.remote_addr = request.remote_addr
        else:
            record.method = None
            record.path = None
            record.remote_addr = None

        return super().format(record)

def log_formatter():
    return RequestFormatter(
        fmt=" %(asctime)s.%(msecs)0.3d "
            "%(name)s "
            "%(remote_addr)s->(%(method)s)%(path)s "
            "[%(levelname)s] "
            "(%(pathname)s:%(lineno)d): "
            "%(message)s ",
        datefmt="%F %T")


def create_app():
    app = Flask(__name__)
    restplus_api, blueprint = create_restplus_api()
    register_endpoints(app, restplus_api, blueprint)

    formatter = log_formatter()

    streamhandler = logging.StreamHandler()
    streamhandler.setFormatter(formatter)
    root_logger = logging.getLogger()
    root_logger.setLevel("DEBUG")
    root_logger.addHandler(streamhandler)

    return app

if __name__ == '__main__':
    create_app().run(debug=True)
