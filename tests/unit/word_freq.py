import pytest
import wikipediaapi
import nltk
from nltk import FreqDist
from nltk.corpus import stopwords
from wikipediaapi import WikipediaPage, Wikipedia
from unittest.mock import MagicMock, PropertyMock
from werkzeug.exceptions import BadRequest
from unittest import mock, TestCase, main
from services.words import WrdFreq

class WrdFreqTests(TestCase):
    def test_init(self):
        with mock.patch("nltk.download"), mock.patch("wikipediaapi.Wikipedia"):
            self.wrd_freq = WrdFreq("test", ignore_list=["test"], depth=2, lang="hu", percentile=1)
            assert "test" in self.wrd_freq._ignore_list
            assert self.wrd_freq._article == "test"
            assert self.wrd_freq._depth == 2
            assert self.wrd_freq._percentile == 1
            assert self.wrd_freq._lng == "hu"

    def test_search_article_with_unknown_article(self):
        with mock.patch("nltk.download"), pytest.raises(BadRequest):
            self.wrd_freq = WrdFreq("test", ignore_list=["test"], depth=2, lang="hu", percentile=1)
            self.wrd_freq.call_wiki_api_page_exists = MagicMock(return_value=[WikipediaPage(Wikipedia(user_agent='WordFreq (kerner.orsi@gamil.com)',
                  language="hu",
                  extract_format=wikipediaapi.ExtractFormat.WIKI), "test2"), False])
            self.wrd_freq.search_article("test2")


    def test_search_article_with_unknown_article_without_error_raising(self):
        with mock.patch("nltk.download"):
            self.wrd_freq = WrdFreq("test", ignore_list=["test"], depth=2, lang="hu", percentile=1)
            self.wrd_freq.call_wiki_api_page_exists = MagicMock(return_value=[WikipediaPage(Wikipedia(user_agent='WordFreq (kerner.orsi@gamil.com)',
                  language="hu",
                  extract_format=wikipediaapi.ExtractFormat.WIKI), "test2"), False])
            assert self.wrd_freq.search_article("test2", False) is None


    def test_search_article_with_known_article(self):
        with mock.patch("nltk.download"):
            self.wrd_freq = WrdFreq("test", ignore_list=["test"], depth=2, lang="hu", percentile=1)
            self.wrd_freq.call_wiki_api_page_exists = MagicMock(return_value=[WikipediaPage(Wikipedia(user_agent='WordFreq (kerner.orsi@gamil.com)',
                  language="hu",
                  extract_format=wikipediaapi.ExtractFormat.WIKI), "test2"), True])

            page = self.wrd_freq.search_article("test2")
            assert isinstance(page, WikipediaPage)

    def test_get_article_text(self):
        with mock.patch("nltk.download"), mock.patch("wikipediaapi.Wikipedia") as mocked_wikipedia:
            self.wrd_freq = WrdFreq("test", ignore_list=["test"], depth=2, lang="hu", percentile=1)
            mocked_page = MagicMock(spec=WikipediaPage(mocked_wikipedia, "test2"))
            type(mocked_page).text = PropertyMock(return_value="test")
            assert self.wrd_freq.get_article_text(mocked_page) == "test"

    def test_get_all_articles_text(self):
        with mock.patch("nltk.download"), mock.patch("wikipediaapi.Wikipedia"):
            self.wrd_freq = WrdFreq("test", ignore_list=["test"], depth=2, lang="hu", percentile=1)
            self.wrd_freq.get_article_text = MagicMock(return_value="test1")
            self.wrd_freq.all_pages = ["test", "test2"]
            assert self.wrd_freq.get_all_articles_text() == "test1 test1"

    def test_tokenized_text(self):
        with mock.patch("nltk.download"), mock.patch("nltk.word_tokenize"), mock.patch("wikipediaapi.Wikipedia"):
            self.wrd_freq = WrdFreq("test", ignore_list=["test"], depth=2, lang="hu", percentile=1)
            nltk.word_tokenize = MagicMock(return_value="test1")
            assert self.wrd_freq.tokenized_text("test Test2 Test test4") == "test1"

    def test_remove_stop_words(self):
        with mock.patch("nltk.download"), mock.patch("nltk.word_tokenize"), mock.patch("wikipediaapi.Wikipedia"):
            self.wrd_freq = WrdFreq("test", ignore_list=["test3"], depth=2, lang="hu", percentile=1)
            stopwords.words = MagicMock(return_value=["test", "test2", "test4"])
            assert self.wrd_freq.remove_stop_words(["test", "test6", "test2", "test4"]) == ["test6"]

    def test_get_word_freq(self):
        with mock.patch("nltk.download"), mock.patch("wikipediaapi.Wikipedia"):
            freq_dist = FreqDist(["test", "test", "test2", "test4"])
            freq_dist.most_common = MagicMock(return_value=[('test', 2), ('test2', 1), ('test4', 1)])
            self.wrd_freq = WrdFreq("test", ignore_list=["test3"], depth=2, lang="hu", percentile=1)
            freq, most_common = self.wrd_freq.get_word_freq(["test", "test", "test2", "test4"])
            assert isinstance(freq, FreqDist)
            assert most_common == [('test', 2), ('test2', 1), ('test4', 1)]

    def test__calc_percentage(self):
        with mock.patch("nltk.download"), mock.patch("wikipediaapi.Wikipedia"), mock.patch("nltk.FreqDist"):
            self.wrd_freq = WrdFreq("test", ignore_list=["test3"], depth=2, lang="hu", percentile=1)
            freq_dist = FreqDist(["test"])
            freq_dist.freq = MagicMock(return_value=[('test', 1.00)])
            freq_dist, word_freq = self.wrd_freq.get_word_freq(["test"])
            assert self.wrd_freq._calc_percentage(freq_dist, "test") == 100.0

    def test_create_list(self):
        with mock.patch("nltk.download"), mock.patch("wikipediaapi.Wikipedia"):
            self.wrd_freq = WrdFreq("test", ignore_list=["test3"], depth=2, lang="hu", percentile=1)
            self.wrd_freq._calc_percentage = MagicMock(return_value=100.0)
            freq_dist = FreqDist(["test"])
            assert self.wrd_freq.create_list(freq_dist, [("test", 0.05)]) == [{"word": "test", "frequency": 0.05, "percentage": 100.000}]

    def test_filter_by_percentile(self):
        with mock.patch("nltk.download"), mock.patch("wikipediaapi.Wikipedia"):
            self.wrd_freq = WrdFreq("test", ignore_list=["test3"], depth=2, lang="hu", percentile=12)
            assert self.wrd_freq.filter_by_percentile([{"word": "test", "frequency": 0.05, "percentage": 10.000}, {"word": "test", "frequency": 0.05, "percentage": 12.000}]) == [{"word": "test", "frequency": 0.05, "percentage": 12.000}]

    def test_format_percentage(self):
        with mock.patch("nltk.download"), mock.patch("wikipediaapi.Wikipedia"):
            self.wrd_freq = WrdFreq("test", ignore_list=["test3"], depth=2, lang="hu", percentile=12)
            assert self.wrd_freq.format_percentage([{"word": "test", "frequency": 0.05, "percentage": 12.000}]) == [{"word": "test", "frequency": 0.05, "percentage": "12.000 %"}]


if __name__ == '__main__':
    main()
