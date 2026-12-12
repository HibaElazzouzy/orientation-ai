import os
import json
import time
from pathlib import Path

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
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


# Adaptation du modèle d'embeddings à RAGAS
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


# Préparation des données d'évaluation
def prepare_dataset():

    retriever = Retriever()
    generator = Generator()

    test_data = load_dataset()[:1]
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

        answer = generator.generate(
            question,
            passages,
            []
        )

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

    return EvaluationDataset(samples=samples)


# Configuration du modèle évaluateur
def configure_evaluator():

    llm = ChatOpenAI(
        model=os.getenv(
            "RAGAS_MODEL",
            "nvidia/nemotron-3.5-lightning:free"
        ),
        api_key=os.getenv("OPENROUTER_API_KEY"),
        base_url="https://openrouter.ai/api/v1",
        temperature=0,
        max_tokens=8192,
        timeout=180,
        max_retries=1
    )

    evaluator_llm = LangchainLLMWrapper(llm)

    evaluator_embeddings = LangchainEmbeddingsWrapper(
        LocalEmbeddings()
    )

    return evaluator_llm, evaluator_embeddings


def main():

    print("========== RAG EVALUATION ==========")

    dataset = prepare_dataset()

    llm, embeddings = configure_evaluator()

    metrics = [
    Faithfulness(),
    ResponseRelevancy(strictness=1)
    ]

    print("\nStarting RAGAS evaluation...")

    results = evaluate(
        dataset=dataset,
        metrics=metrics,
        llm=llm,
        embeddings=embeddings,
        run_config=RunConfig(
            timeout=300,
            max_retries=1,
            max_workers=1
        ),
        raise_exceptions=False
    )

    print("\n========== RESULTS ==========")
    print(results)

    results_dir = BASE_DIR / "results"
    results_dir.mkdir(exist_ok=True)

    dataframe = results.to_pandas()

    output_path = results_dir / "evaluation_retry.csv"

    dataframe.to_csv(
        output_path,
        index=False,
        encoding="utf-8-sig"
    )

    print(f"\nResults saved to: {output_path}")


if __name__ == "__main__":
    main()