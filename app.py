from dataclasses import dataclass
import json
from pathlib import Path
import re
import unicodedata

import fitz
from flask import Flask, jsonify, render_template, request, send_from_directory, url_for

ROOT = Path(__file__).resolve().parent
NO_ANSWER = "Nie znalazłam odpowiedzi w dokumentach."
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16_384


def read_json(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8-sig"))


def normalize(text):
    text = unicodedata.normalize("NFKD", text.lower().replace("ł", "l"))
    return "".join(char for char in text if not unicodedata.combining(char))


@dataclass(frozen=True)
class Evidence:
    document: str
    page: int
    quote: str
    groups: list
    answer: str

    def matches(self, words):
        for group in self.groups:
            required = [stem for stem in group if not stem.endswith("!")]
            excluded = [stem[:-1] for stem in group if stem.endswith("!")]
            if any(word.startswith(stem) for word in words for stem in excluded):
                return False
            if required and not any(word.startswith(stem) for word in words for stem in required):
                return False
        return True


SOURCES = {key: (title, url) for key, title, url in read_json("sources.json")}


def load_evidence():
    pages = {}
    for key in SOURCES:
        with fitz.open(ROOT / "documents" / f"{key}.pdf") as pdf:
            pages[key] = [" ".join(page.get_text().split()) for page in pdf]
    entries = []
    for key, groups, answer, pattern in read_json("topics.json"):
        hits = [
            (number, match.group())
            for number, page in enumerate(pages[key], 1)
            for match in re.finditer(pattern, page, re.IGNORECASE)
        ]
        if len(hits) != 1:
            raise ValueError(f"Oczekiwano jednego cytatu: {key}, {pattern}. Wyników: {len(hits)}")
        number, quote = hits[0]
        entries.append(Evidence(key, number, quote, groups, answer))
    return entries


EVIDENCE = load_evidence()


def find_answer(question):
    years = set(re.findall(r"\b20\d{2}\b", question))
    words = re.findall(r"[a-z]+|%", normalize(question))
    matches = [
        item for item in EVIDENCE
        if item.matches(words)
        and (
            not years
            or years == {"2026", "2027"} and item.document != "studia"
            or item.document == "harmonogram" and years <= set(re.findall(r"20\d{2}", item.quote))
            or item.document == "stypendia" and years <= {"2026", "2027"}
        )
    ]
    return matches[0] if len(matches) == 1 else None


@app.get("/")
def index():
    return render_template("index.html", sources=SOURCES)


@app.post("/api/answer")
def answer():
    data = request.get_json(silent=True)
    question = data.get("question") if isinstance(data, dict) else None
    if not isinstance(question, str) or not 1 <= len(question.strip()) <= 400:
        return jsonify(error="Wpisz pytanie o długości od 1 do 400 znaków."), 400
    item = find_answer(question)
    if item is None:
        return jsonify(answer=NO_ANSWER, citation=None)
    title, official_url = SOURCES[item.document]
    return jsonify(
        answer=item.answer,
        citation={
            "document": item.document,
            "title": title,
            "page": item.page,
            "quote": item.quote,
            "pdf": url_for("document", name=item.document) + f"#page={item.page}",
            "official_url": official_url + f"#page={item.page}",
        },
    )


@app.get("/documents/<name>.pdf")
def document(name):
    if name not in SOURCES:
        return "", 404
    return send_from_directory(ROOT / "documents", f"{name}.pdf")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000)

