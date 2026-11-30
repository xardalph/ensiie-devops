import statistics
import time
from concurrent.futures import ThreadPoolExecutor

from config import LLM_MODEL, chat_client

QUESTIONS = [
    "Quel a été le meilleur jour de ventes ?",
    "Quel est le chiffre d'affaires total ?",
    "Qui est notre meilleur client ?",
    "La qualité des données est-elle bonne ?",
] * 4  # 16 requêtes


def one_request(question: str) -> dict:
    """Mesure le temps avant le premier token (TTFT), la durée totale et le nombre de tokens générés."""
    start = time.perf_counter()
    ttft, tokens = None, 0
    stream = chat_client.chat.completions.create(
        model=LLM_MODEL,
        temperature=0,
        stream=True,
        stream_options={"include_usage": True},
        messages=[{"role": "user", "content": question}],
    )  # TODO : réutiliser le prompt RAG de ask.py
    for chunk in stream:
        if ttft is None and chunk.choices and chunk.choices[0].delta.content:
            ttft = time.perf_counter() - start
        if chunk.usage:
            tokens = chunk.usage.completion_tokens
    return {"ttft": ttft, "total": time.perf_counter() - start, "tokens": tokens}


def percentiles(valeurs: list[float]) -> tuple[float, float]:
    q = statistics.quantiles(valeurs, n=100)
    return q[49], q[94]


def print_result(workers: int, results: list[dict], wall: float) -> None:
    totaux = [r["total"] for r in results]
    first_token_time = [r["ttft"] for r in results if r["ttft"] is not None]
    tokens_total = sum(r["tokens"] for r in results)
    itl = [
        (r["total"] - r["ttft"]) / (r["tokens"] - 1)
        for r in results
        if r["ttft"] is not None and r["tokens"] > 1
    ]

    total_p50, total_p95 = percentiles(totaux)
    ttft_p50, ttft_p95 = percentiles(first_token_time)
    itl_moyen = statistics.mean(itl) if itl else float("nan")
    debit = tokens_total / wall

    print("\n")
    print(f"    Avec {workers} worker(s) et {len(results)} requêtes : \n")
    print(f"Durée totale de toutes les requêtes : {wall:8.2f} s")
    print(f"nb de token généré par secondes : {debit:8.2f} tokens/s")
    print(f"nb token généré (total)  : {tokens_total:8d}")

    print(f"total p50 : {total_p50:.3f}/s p95: {total_p95:.3f}/s")
    print(f"ttft p50  : {ttft_p50:.3f}/s p95: {ttft_p95:.3f}/s")
    print(f"ITL moyen (s/token) : {itl_moyen:8.4f}/s")
    print()


one_request(
    QUESTIONS[0]
)  # échauffement : la première requête charge le modèle en mémoire

for workers in (1, 4):  # une requête à la fois, puis 4 en parallèle
    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(one_request, QUESTIONS))
    wall = time.perf_counter() - start
    print_result(workers, results, wall)

    # TODO : afficher p50 et p95 de "total" et de "ttft" (statistics.quantiles(valeurs, n=100)[49] et [94])
    # TODO : afficher le débit du serveur : somme des tokens / wall
    # TODO : afficher l'ITL moyen (temps entre deux tokens) : (total - ttft) / (tokens - 1), pour les réponses de plus d'un token
