from typing import List, Tuple
from rank_bm25 import BM25Okapi

# 입력된 문자열 토큰화 함수
def tokenize(text: str) -> List[str]:
    return [t.strip().lower() for t in text.replace("\n"," ").split() if t.strip()]


