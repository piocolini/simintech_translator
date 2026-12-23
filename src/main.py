import argparse
from dataclasses import dataclass
from xml.etree import ElementTree
from pathlib import Path
from enum import StrEnum

import tasks
from models import ReadInput
from constants import FILE_EXTENSIONS


class Language(StrEnum):
    RU = "ru"
    CH = "ch"
    EN = "en"


@dataclass
class ExtractedQuery:
    query: str
    xml_path: ElementTree.ElementTree
    position: tuple[int, int]


@dataclass
class TranslatedQuery(ExtractedQuery):
    translated_query: str


class QueryExtractor:
    def __init__(self):
        pass

    def extract(self, contents: ElementTree.ElementTree) -> list[ExtractedQuery]:
        pass


class Translator:
    def __init__(self, source_language: Language = Language.RU, target_language: Language = Language.CH):
        self.source_language = source_language
        self.target_language = target_language

    def translate(self, query: str) -> list[TranslatedQuery]:
        pass


def read_input(input: Path) -> dict[Path, ElementTree.ElementTree]:
    if input.is_file() and input.suffix in FILE_EXTENSIONS:
        return {input: ElementTree.parse(input)}
    contents = {}
    for extension in FILE_EXTENSIONS:
        for item in input.rglob(pattern=f"*{extension}"):
            contents = tasks.read_input.delay(ReadInput(item, contents))
    return contents


def argument_parser():
    parser = argparse.ArgumentParser()
    parser.add_argument("-i", "--input", type=Path, help="Путь к файлу или директории с файлами.")
    return parser


def main():
    args = argument_parser().parse_args()
    contents = read_input(args.input)
    print(contents)
    for key, value in contents.items():
        extracted_queries = QueryExtractor().extract(value)
        translated_queries = Translator().translate(extracted_queries)
