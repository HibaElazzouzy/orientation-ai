import re
import unicodedata
from collections import defaultdict

from app.rag.embeddings import EmbeddingModel
from app.rag.vector_store import VectorStore


class Retriever:

    STOP_WORDS = {
        "le", "la", "les", "de", "du", "des", "un", "une", "et",
        "en", "au", "aux", "pour", "dans", "avec", "sur", "est",
        "sont", "que", "qui", "quel", "quelle", "quels", "quelles",
        "comment", "je", "mon", "ma", "mes", "peux", "veux", "suis",
        "avoir", "etre", "faire", "moi", "tu", "vous", "il", "elle",
        "ce", "ces", "cette", "pas", "plus", "profil", "correspondent",
        "souhaite"
    }

    CITIES = {
        "fes", "meknes", "rabat", "casablanca", "marrakech", "tanger",
        "agadir", "oujda", "tetouan", "kenitra", "safi", "nador",
        "settat", "berrechid", "khouribga", "errachidia", "ouarzazate",
        "taza", "laayoune", "dakhla", "essaouira", "guelmim", "mohammedia",
        "larache", "ifrane", "el jadida", "beni mellal", "al hoceima",
        "sidi kacem", "sidi slimane"
    }

    SCHOOLS = {
        "ensa", "ensam", "fst", "est", "cpge", "encg", "ensias", "inpt",
        "emi", "ens", "bts", "ofppt", "iscae", "ensad", "ensae", "ena",
        "iap", "ispits"
    }

    def __init__(self):
        self.embedding_model = EmbeddingModel()
        self.vector_store = VectorStore()

    def normalize(self, text: str) -> str:
        text = unicodedata.normalize("NFKD", text)
        return "".join(
            char for char in text if not unicodedata.combining(char)
        ).lower()

    def tokenize(self, text: str) -> set:
        words = re.findall(r"\b\w+\b", self.normalize(text))
        return {
            word for word in words
            if len(word) > 1 and word not in self.STOP_WORDS
        }

    def contains_term(self, text: str, term: str) -> bool:
        return bool(re.search(rf"\b{re.escape(term)}\b", self.normalize(text)))

    def extract_cities(self, text: str) -> set:
        return {city for city in self.CITIES if self.contains_term(text, city)}

    def calculate_score(
        self,
        question_words: set,
        context_words: set,
        cities: set,
        schools: set,
        content: str,
        metadata: dict,
        distance: float
    ) -> float:
        title = metadata.get("title") or ""
        text = f"{title} {content}"
        content_words = self.tokenize(text)
        title_words = self.tokenize(title)

        semantic_score = max(0.0, 1.0 - float(distance))
        keyword_score = len(question_words & content_words) / max(len(question_words), 1)
        title_score = len(question_words & title_words) / max(len(question_words), 1)
        context_score = len(context_words & content_words) / max(len(context_words), 1)

        score = (
            0.45 * semantic_score
            + 0.15 * keyword_score
            + 0.10 * title_score
            + 0.30 * context_score
        )

        # Priorite geographique moderee
        if cities:
            if any(self.contains_term(text, city) for city in cities):
                score += 0.05
            if any(self.contains_term(title, city) for city in cities):
                score += 0.02

        # Priorite aux etablissements recherches
        if schools:
            score += 0.10 * len(schools & content_words) / len(schools)
            if schools & title_words:
                score += 0.05

        if str(metadata.get("source_type", "")).lower() == "official":
            score += 0.05

        return score

    def retrieve(
        self,
        question: str,
        top_k: int = 6,
        contextual_query: str = ""
    ) -> list[dict]:
        count = self.vector_store.count()
        if count == 0 or top_k <= 0:
            return []

        question = question.strip()
        queries = [question]
        if contextual_query and contextual_query.strip() != question:
            queries.append(contextual_query.strip())

        question_words = self.tokenize(question)
        context_words = self.tokenize(contextual_query)
        cities = self.extract_cities(question)
        schools = question_words & self.SCHOOLS

        embeddings = self.embedding_model.encode(queries)
        results = self.vector_store.collection.query(
            query_embeddings=embeddings,
            n_results=min(top_k * 10, count),
            include=["documents", "metadatas", "distances"]
        )

        candidates = {}
        for query_index in range(len(queries)):
            for chunk_id, content, metadata, distance in zip(
                results["ids"][query_index],
                results["documents"][query_index],
                results["metadatas"][query_index],
                results["distances"][query_index]
            ):
                if not content:
                    continue
                metadata = metadata or {}
                score = self.calculate_score(
                    question_words, context_words, cities, schools,
                    content, metadata, distance
                )
                if query_index == 0:
                    score += 0.03

                passage = {
                    **metadata,
                    "content": content,
                    "distance": float(distance),
                    "score": score
                }
                previous = candidates.get(chunk_id)
                if previous is None or score > previous["score"]:
                    candidates[chunk_id] = passage

        passages = sorted(
            candidates.values(), key=lambda passage: passage["score"], reverse=True
        )
        selected = []
        document_counts = defaultdict(int)
        selected_contents = set()

        for passage in passages:
            document_id = (
                passage.get("document_id") or passage.get("url")
                or passage.get("source") or passage.get("title") or passage["content"]
            )
            if document_counts[document_id] >= 2:
                continue

            normalized_content = " ".join(self.normalize(passage["content"]).split())
            if normalized_content in selected_contents:
                continue

            selected.append(passage)
            selected_contents.add(normalized_content)
            document_counts[document_id] += 1
            if len(selected) >= top_k:
                break

        return selected
