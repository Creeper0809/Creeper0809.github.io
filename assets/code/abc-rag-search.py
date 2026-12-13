"""ABC 3·4주차. 가상 회고 한 편으로 문단 분할과 검색 순위를 비교한다.

python -m pip install numpy onnxruntime tokenizers
python abc-rag-search.py

첫 실행에는 공개 모델과 토크나이저를 사용자 캐시에 내려받는다.
로컬 파일을 쓸 때는 두 파일을 둔 디렉터리를 첫 번째 인자로 넘긴다.
"""
import sqlite3
import sys
from pathlib import Path
from urllib.request import urlopen
from shutil import copyfileobj

import numpy as np
from onnxruntime import InferenceSession
from tokenizers import Tokenizer

REVISION = "614241f622f53c4eeff9890bdc4f31cfecc418b3"
BASE = f"https://huggingface.co/intfloat/multilingual-e5-small/resolve/{REVISION}/"
TITLE = "새 버전 전환 중 게이트웨이 오류"
CHUNKS = [
    ("R1", "증상", "새 버전 배포 직후 게이트웨이의 502 응답이 증가했다."),
    ("R2", "장애 원인", "준비되지 않은 새 인스턴스에 요청이 전달됐다."),
    ("R3", "확인 순서", "헬스체크 성공 시각과 게이트웨이 대상 등록 시각을 비교한다. "
     "등록이 먼저였다면 준비 상태를 확인하기 전에 요청을 전달했는지 본다."),
    ("R4", "후속 작업", "배포 알림 채널과 회고 문서 양식을 정리했다."),
]
QUESTIONS = [
    "배포 직후 502가 늘었는데, 어디부터 확인해야 할까?",
    "새 버전으로 전환한 뒤 서비스 연결이 끊겼어. 어떤 시각을 비교해야 해?",
    "신입 사원의 노트북을 신청하는 절차는 뭐야?",
]


def model_file(name):
    if len(sys.argv) > 1:
        return Path(sys.argv[1]) / Path(name).name
    folder = Path.home() / ".cache" / "abc-rag" / REVISION
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / Path(name).name
    if not path.exists():
        temp = path.with_suffix(".part")
        with urlopen(BASE + name, timeout=120) as source, temp.open("wb") as target:
            copyfileobj(source, target)
        temp.replace(path)
    return path


def encode(texts, tokenizer, model):
    rows = tokenizer.encode_batch(texts)
    length = max(len(row.ids) for row in rows)
    if length > 512:
        raise ValueError("512토큰을 넘긴 입력은 먼저 분할하세요.")
    for row in rows:
        row.pad(length, pad_id=1, pad_token="<pad>")
    ids = np.array([row.ids for row in rows], dtype=np.int64)
    mask = np.array([row.attention_mask for row in rows], dtype=np.int64)
    inputs = {"input_ids": ids, "attention_mask": mask, "token_type_ids": np.zeros_like(ids)}
    hidden = model.run(None, {item.name: inputs[item.name] for item in model.get_inputs()})[0]
    # 패딩을 뺀 토큰 벡터의 평균을 구하고 길이가 1이 되도록 맞춘다.
    mean = (hidden * mask[:, :, None]).sum(1) / mask.sum(1)[:, None]
    return mean / np.linalg.norm(mean, axis=1, keepdims=True)


def fuse(*rankings):
    scores = {}
    for ranking in rankings:
        for rank, ref in enumerate(dict.fromkeys(ranking), 1):
            scores[ref] = scores.get(ref, 0) + 1 / (60 + rank)
    return sorted(scores.items(), key=lambda pair: (-pair[1], pair[0]))


def main():
    tok = Tokenizer.from_file(str(model_file("tokenizer.json")))
    tok.no_padding()
    tok.no_truncation()
    model = InferenceSession(str(model_file("onnx/model.onnx")),
                             providers=["CPUExecutionProvider"])
    queries = encode(["query: " + q for q in QUESTIONS], tok, model)
    first, second = CHUNKS[2][2].split(". ")
    split = CHUNKS[:2] + [("R3a", "확인 순서", first + "."),
                          ("R3b", "확인 순서", second)] + CHUNKS[3:]
    for label, rows, titles in [("소제목 단위", CHUNKS, True),
                                ("본문만", CHUNKS, False),
                                ("두 문장 분리", split, True)]:
        passages = [f"passage: {TITLE} > {heading}\n{body}" if titles
                    else f"passage: {body}" for _, heading, body in rows]
        print("\n", label)
        for (ref, _, body), passage in zip(rows, passages):
            print(ref, len(tok.encode(body).ids), len(tok.encode(passage).ids))
        scores = queries @ encode(passages, tok, model).T
        for question, values in zip(QUESTIONS, scores):
            order = values.argsort()[::-1]
            print(question, " ".join(f"{rows[i][0]}={values[i]:.4f}" for i in order))
        if label == "소제목 단위":
            vector = [rows[i][0] for i in scores[0].argsort()[::-1]]

    db = sqlite3.connect(":memory:")
    db.execute("CREATE VIRTUAL TABLE docs USING fts5(ref UNINDEXED, heading, body)")
    db.executemany("INSERT INTO docs VALUES (?, ?, ?)", CHUNKS)
    print("\nSQLite", sqlite3.sqlite_version, "벡터 순위", vector)
    for query in ["배포 OR 직후 OR 502가 OR 늘었는데 OR 어디부터 OR 확인해야 OR 할까",
                  "배포 OR 직후 OR 502 OR 확인", "502 OR 확인"]:
        keywords = [row[0] for row in db.execute(
            "SELECT ref FROM docs WHERE docs MATCH ? ORDER BY rank, ref", (query,)
        )]
        merged = fuse(vector, keywords)
        print(query, keywords, [(ref, round(score, 6)) for ref, score in merged])
    db.close()


if __name__ == "__main__":
    main()
