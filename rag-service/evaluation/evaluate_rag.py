import os
import json
import time
from pathlib import Path

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.embeddings import Embeddings

from ragas import evaluate, EvaluationDataset, SingleTurnSample
from ragas.llms import LangchainLLMWrapper
from ragas.embeddings import LangchainEmbeddingsWrapper
from ragas.run_config import RunConfig

from ragas.metrics import (
    Faithfulness,
    ResponseRelevancy,
    LLMContextPrecisionWithReference,
    LLMContextRecall
)

from app.rag.retriever import Retriever
from app.rag.generator import Generator
from app.rag.embeddings import EmbeddingModel


BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR.parent / ".env")


class LocalEmbeddings(Embeddings):

    def __init__(self):
        self.model = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
        self.embedding_model = EmbeddingModel()

    def embed_documents(self, texts):
        vectors = self.embedding_model.encode(texts)
        return [list(map(float, vector)) for vector in vectors]

    def embed_query(self, text):
        return self.embed_documents([text])[0]


def load_dataset():

    path = BASE_DIR / "test_dataset.json"

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


# Préparation des réponses et des contextes
def prepare_dataset():

    cache_path = BASE_DIR / "results" / "evaluation_samples.json"

    test_data = load_dataset()

    if cache_path.exists():

        with open(cache_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        if len(data) == len(test_data) and all(
            sample.get("user_input") == item["question"]
            and sample.get("reference") == item["reference"]
            for sample, item in zip(data, test_data)
        ):
            print("Using saved evaluation samples")

            return EvaluationDataset(
                samples=[SingleTurnSample(**item) for item in data]
            )

        print("Dataset changed. Preparing new samples.")

    retriever = Retriever()
    generator = Generator()

    samples = []

    for item in test_data:

        question = item["question"]

        print(f"\nQuestion {item['id']}: {question}")

        passages = retriever.retrieve(
            question=question,
            contextual_query=question,
            top_k=6
        )

        contexts = [
            passage["content"]
            for passage in passages
        ]

        if not contexts:
            raise RuntimeError("No contexts retrieved")

        answer = generator.generate(
            question,
            passages,
            []
        )

        if not answer or not answer.strip():
            raise RuntimeError("Empty generated answer")

        samples.append(
            SingleTurnSample(
                user_input=question,
                response=answer,
                retrieved_contexts=contexts,
                reference=item["reference"]
            )
        )

        print(f"Retrieved contexts: {len(contexts)}")
        print(f"Answer: {answer}")

        time.sleep(4)

    cache_path.parent.mkdir(parents=True, exist_ok=True)

    with open(cache_path, "w", encoding="utf-8") as file:
        json.dump(
            [sample.model_dump() for sample in samples],
            file,
            ensure_ascii=False,
            indent=4
        )

    return EvaluationDataset(samples=samples)


# Configuration du modèle évaluateur
def configure_evaluator():

    llm = ChatGoogleGenerativeAI(
        model=os.getenv(
            "RAGAS_GEMINI_MODEL",
            "gemini-3.7-flash"
        ),
        google_api_key=os.getenv("GEMINI_API_KEY"),
        max_output_tokens=8192,
        timeout=180,
        max_retries=3
    )

    print("Testing Gemini...")

    response = llm.invoke("Reply only with OK")

    print(response.content)

    evaluator_llm = LangchainLLMWrapper(llm)

    evaluator_embeddings = LangchainEmbeddingsWrapper(
        LocalEmbeddings()
    )

    return evaluator_llm, evaluator_embeddings


def main():

    print("========== RAG EVALUATION ==========")

    llm, embeddings = configure_evaluator()

    dataset = prepare_dataset()

    print(f"\nNumber of questions: {len(dataset.samples)}")

    metrics = [
        Faithfulness(),
        ResponseRelevancy(strictness=1),
        LLMContextPrecisionWithReference(),
        LLMContextRecall()
    ]

    print("\nStarting RAGAS evaluation with Gemini...")

    results = evaluate(
        dataset=dataset,
        metrics=metrics,
        llm=llm,
        embeddings=embeddings,
        run_config=RunConfig(
            timeout=300,
            max_retries=3,
            max_workers=1
        ),
        raise_exceptions=False
    )

    print("\n========== RESULTS ==========")

    print(results)

    results_dir = BASE_DIR / "results"

    results_dir.mkdir(parents=True, exist_ok=True)

    dataframe = results.to_pandas()

    output_path = results_dir / "evaluation_gemini_full.csv"

    dataframe.to_csv(
        output_path,
        index=False,
        encoding="utf-8-sig"
    )

    # Nombre de scores valides pour chaque métrique
    metric_columns = [
        "faithfulness",
        "answer_relevancy",
        "llm_context_precision_with_reference",
        "context_recall"
    ]

    print("\n========== EVALUATION SUMMARY ==========")

    for metric in metric_columns:

        if metric in dataframe.columns:

            scores = dataframe[metric].dropna()

            if scores.empty:
                print(f"{metric}: unavailable")
            else:
                print(
                    f"{metric}: {scores.mean():.4f} "
                    f"({len(scores)}/{len(dataframe)} valid scores)"
                )

    print(f"\nResults saved to: {output_path}")


if __name__ == "__main__":
    main()