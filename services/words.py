import logging
import nltk
from werkzeug.exceptions import BadRequest
from nltk.corpus import stopwords
from nltk import FreqDist
import wikipediaapi

logger = logging.getLogger(__name__)

class WrdFreq:
    def __init__(self, art, lang='en', depth=0, ignore_list=None, percentile=None):
        self._parse_params(art, lang, depth, ignore_list, percentile)
        nltk.download("punkt")
        nltk.download("averaged_perceptron_tagger")
        nltk.download("stopwords")
        self._wiki_wiki = wikipediaapi.Wikipedia(
            user_agent='WordFreq (kerner.orsi@gamil.com)',
            language=self._lng,
            extract_format=wikipediaapi.ExtractFormat.WIKI
        )

    def _parse_ignore_list(self, ignore_list):
        self._ignore_list = ignore_list if ignore_list is not None else []
        self._ignore_list.extend([',', '.', '(', ')', "''", '``', "'s"])
        logger.info('Ignore list: {}'.format(ignore_list))
        self._ignore_list = [word.lower() for word in self._ignore_list]


    def _parse_params(self, art, lang, depth, ignore_list, percentile):
        self._article = art
        self._lng = lang
        self._depth = depth
        self.all_titles = []
        self.all_pages = []
        self._parse_ignore_list(ignore_list)
        self._percentile = percentile if percentile is not None else 0
        self._limit_of_numbers_of_links = 10

    def call_wiki_api_page_exists(self, article):
        page = self._wiki_wiki.page(article)
        return page, page.exists()

    def search_article(self, article=None, raise_error=True):
        article = self._article if article is None else article
        page, page_exists = self.call_wiki_api_page_exists(article)
        if not page_exists:
            if raise_error:
                raise BadRequest("The article not found: {}".format(article))
            else:
                return None
        return page

    def get_article_text(self, page):
        return page.text

    def get_links(self, page, depth):
        if depth < self._depth:
            depth += 1
            links_counter = 1
            if page is not None:
                self.all_pages.append(page)
                links = page.links
                for title in sorted(links.keys()):
                    if (title not in self.all_titles and
                            title != self._article and
                            links_counter < int(self._limit_of_numbers_of_links)):
                        links_counter += 1
                        self.all_titles.append(title)
                        self.get_links(self.search_article(title, raise_error=False), depth)
        else:
            return depth

    def get_all_articles_text(self):
        all_texts = []
        for page in self.all_pages:
            all_texts.append(self.get_article_text(page))
        all_text_concat = " ".join(all_texts)
        return all_text_concat

    @staticmethod
    def tokenized_text(all_articles_text):
        word_tokens = nltk.word_tokenize(all_articles_text.lower())
        return word_tokens

    def remove_stop_words(self, tokenized_text):
        stop_words = stopwords.words('english')
        stop_words.extend(self._ignore_list)
        word_tokens_cleaned = [word for word in tokenized_text if word not in stop_words]
        return word_tokens_cleaned

    @staticmethod
    def get_word_freq(word_tokens_cleaned):
        frequency_distribution = FreqDist(word_tokens_cleaned)
        return frequency_distribution, frequency_distribution.most_common()

    @staticmethod
    def _calc_percentage(freq_dist, word):
        return freq_dist.freq(word) * 100

    def create_list(self, freq_dist, most_common_words):
        return [{"word": word[0], "frequency": word[1], "percentage": self._calc_percentage(freq_dist, word[0])} for word in most_common_words]

    def filter_by_percentile(self, list_of_words):
        return [word for word in list_of_words if word['percentage'] >= self._percentile]

    @staticmethod
    def format_percentage(list_of_words):
        return [{"word": word["word"], "frequency": word["frequency"], "percentage": "{:.3f} %".format(round(word["percentage"], 3))} for word in list_of_words]


