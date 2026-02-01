import json
import logging
from flask_restx import Namespace, fields, reqparse
from flask import Response
from http import HTTPStatus
from views.resource import create_resource
from services.words import WrdFreq

logger = logging.getLogger(__name__)

wrd_freq_namespace = Namespace("", description="Word frequency related operations")
MySwaggerResource = create_resource(wrd_freq_namespace)

web_arg_fields = {
    "customer_id": fields.String(missing=""),
}

word_freq = wrd_freq_namespace.model('Word_with_freq_and_percentage', {
    "word": fields.String(description='Word found in the traversed articles'),
    "frequency": fields.Integer(description='The count of word.'),
    "percentage": fields.Integer(description='The percentage'),
})

list_of_words = wrd_freq_namespace.model('Dictionary', {
    "words": fields.List(fields.Nested(word_freq))
})

word_freq_params = {
        'article': {
            'description': 'The title of a wikipedia article',
            'type': 'string',
            'required': True,
            'in': 'query',
            'example': 'Céline Dion'
        },
        'depth': {
            'description': 'The depth of traversal within Wikipedia articles.',
            'type': 'integer',
            'default': 0,
            'in': 'query',
            'example': 0
        },
        'language': {
            'description': 'The language of Wikipedia articles.',
            'type': 'string',
            'default': 'en',
            'in': 'query',
            'example': 'en'
        }
}

parser = reqparse.RequestParser()
parser.add_argument('article', type=str, required=True)
parser.add_argument('depth', type=int, default=0)
parser.add_argument('language', type=str, default='en')

@wrd_freq_namespace.route("/word-frequency")
@wrd_freq_namespace.doc('Word frequency related operations')
class WordFrequency(MySwaggerResource):
    @wrd_freq_namespace.response(HTTPStatus.OK, description='Word frequency', model=list_of_words)
    @wrd_freq_namespace.produces(['application/json'])
    @wrd_freq_namespace.doc(description="The query will display a list of word frequency",
                            params=word_freq_params)
    @wrd_freq_namespace.expect(parser)
    def get(self):
        logger.info('Started listing words with frequency and percentage')
        args = parser.parse_args()
        logger.info('Got args: %r', args)
        result = {}
        wrd_freq = WrdFreq(args.article, args.language, args.depth)
        page = wrd_freq.search_article()
        wrd_freq.get_links(page, 0)
        logger.debug("All pages: %r", wrd_freq.all_pages)
        tokenized_text = wrd_freq.tokenized_text(wrd_freq.get_all_articles_text())
        cleaned_word_tokens = wrd_freq.remove_stop_words(tokenized_text)
        freq_dist, word_freq = wrd_freq.get_word_freq(cleaned_word_tokens)
        result = wrd_freq.format_percentage(wrd_freq.create_list(freq_dist, word_freq))
        logger.info('Finished listing words with frequency and percentage')
        return Response(json.dumps(result), 200)