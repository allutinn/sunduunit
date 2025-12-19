import sys
import tiktoken
from pathlib import Path


def count_tokens(text: str) -> int:
    """
    Returns the token count for a given string using the tokenizer
    """
    encoding = tiktoken.get_encoding("cl100k_base")
    return len(encoding.encode(text))


if __name__ == "__main__":
    input_file_path = "../static/almpartners/https_careers_almpartners_fi_en_jobs.html"
    input = Path(input_file_path).read_text(encoding="utf-8")
    token_count = count_tokens(input)
    print(f"Token count: {token_count}")
