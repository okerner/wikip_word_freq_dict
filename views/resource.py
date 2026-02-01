from flask_restx import Resource
from http import HTTPStatus
from error_models import error

def create_resource(namespace):
    @namespace.response(HTTPStatus.BAD_REQUEST, model=error(namespace), description='Bad Request')
    @namespace.response(HTTPStatus.INTERNAL_SERVER_ERROR, model=error(namespace),
                              description='Internal Server Error')
    class MyResource(Resource):
        def __init__(self, api=None, *args, **kwargs):
            super(MyResource, self).__init__(api, *args, **kwargs)

    return MyResource
