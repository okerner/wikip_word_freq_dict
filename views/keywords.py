import logging
import json

from flask_restx import Namespace, fields
from marshmallow import Schema, validate, fields as schema_fields
from flask import request, Response
from http import HTTPStatus
from views.resource import create_resource
from views.word_frequency import list_of_words
from services.words import WrdFreq

logger = logging.getLogger(__name__)

keywords_namespace = Namespace("", description="Keywords related operations")
MySwaggerResource = create_resource(keywords_namespace)

keywords_model = keywords_namespace.model('Keywords json request',{
    "article": fields.String(required=True,
                             description='The title of a wikipedia article',
                             example='Céline Dion'),
    "depth": fields.Integer(description='The depth of traversal within Wikipedia articles.',
                            example=1,
                            default=0),
    "language": fields.String(description='The language of Wikipedia articles.',
                              example='en',
                              default="en"),
    "ignore_list": fields.List(fields.String(),
                               example=['test', 'test2']),
    "percentile": fields.Integer(
        min=0,
        max=100,
        description='The percentile threshold for word frequency.',
        example=1,
        default=0)

}
)

class KeywordsSchema(Schema):
    article = schema_fields.String(required=True)
    depth = schema_fields.Integer(strict=True, validate=validate.Range(min=0, max=10))
    language = schema_fields.String()
    ignore_list = schema_fields.List(schema_fields.String())
    percentile = schema_fields.Integer(strict=True, validate=validate.Range(min=0, max=100))


@keywords_namespace.route("/keywords")
@keywords_namespace.doc("Keywords")
class Keywords(MySwaggerResource):
    @keywords_namespace.expect(keywords_model)
    @keywords_namespace.response(HTTPStatus.OK, description='Keywords listed', model=list_of_words)
    @keywords_namespace.doc('Keywords', description="Response a dictionary similar to the one returned"
                                                    " by /word-frequency, but excluding words in"
                                                    " the ignore list and filtered by the"
                                                    " specified percentile.")
    def post(self):
        logger.info('Started listing words with frequency and percentage by ignore list and percentile')
        logger.info('Request json: %r', request.json)
        request_body = KeywordsSchema().load(request.json)
        logger.info('Request body: %r', request_body)
        wrd_freq = WrdFreq(request_body["article"], request_body["language"],
                           request_body["depth"], request_body["ignore_list"],
                           request_body["percentile"])
        page = wrd_freq.search_article()
        wrd_freq.get_links(page, 0)
        logger.debug("All pages: %r", wrd_freq.all_pages)
        tokenized_text = wrd_freq.tokenized_text(wrd_freq.get_all_articles_text())
        cleaned_word_tokens = wrd_freq.remove_stop_words(tokenized_text)
        freq_dist, word_freq = wrd_freq.get_word_freq(cleaned_word_tokens)
        result = wrd_freq.format_percentage(wrd_freq.filter_by_percentile(wrd_freq.create_list(freq_dist, word_freq)))
        logger.info('Finished listing words with frequency and percentage by ignore list and percentile')
        return Response(json.dumps(result), 200)