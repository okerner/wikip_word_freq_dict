from flask_restx import Namespace, fields


def error(namespace: Namespace):
    return namespace.model('Error', {
        "errors": fields.String,
    })

