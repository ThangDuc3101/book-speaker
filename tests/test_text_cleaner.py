import pytest
from src.core.text_cleaner import TextCleaner

def test_page_number_removal():
    cleaner = TextCleaner()
    text = "Page 10"
    cleaned = cleaner.clean_text(text)
    assert cleaned == ""
    
    text = "- 5 -"
    cleaned = cleaner.clean_text(text)
    assert cleaned == ""

def test_clean_text_normal():
    cleaner = TextCleaner()
    text = "Hello\nWorld"
    cleaned = cleaner.clean_text(text)
    assert cleaned == "Hello World"

def test_split_sentences():
    cleaner = TextCleaner()
    text = "Hello world. How are you?"
    sentences = cleaner.split_sentences(text)
    assert len(sentences) == 2
    assert sentences[0] == "Hello world."
    assert sentences[1] == "How are you?"

def test_vietnamese_chars():
    cleaner = TextCleaner()
    text = "Xin chào. Tôi là AI."
    sentences = cleaner.split_sentences(text)
    assert len(sentences) == 2
    assert sentences[0] == "Xin chào."
