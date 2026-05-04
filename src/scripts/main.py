import asyncio
from pathlib import Path
from time import strftime, time
from typing import Any, Dict

import pandas as pd

from src.scripts.llm_client import call_llm_async

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = BASE_DIR / "src" / "data"
INPUT_DATA = "pmp_modern_eco_dataset_5000.csv"
MODEL = "gpt-4.1-mini"
MAX_CONCURRENT = 10  # max simultaneous LLM calls (tune to avoid rate-limit)


def get_result_path(prompt_index: int) -> Path:
    return BASE_DIR / f"pmp_results_prompt{prompt_index}.csv"


async def _process_row(
    sem: asyncio.Semaphore,
    index: int,
    row: Dict[str, Any],
    model: str,
    prompt_index: int = 1,
) -> Dict[str, Any]:
    try:
        result = await call_llm_async(
            sem=sem,
            prompt_index=prompt_index,
            model=model,
            question=str(row["question"]),
            option_a=str(row["option_a"]),
            option_b=str(row["option_b"]),
            option_c=str(row["option_c"]),
            option_d=str(row["option_d"]),
            domain=str(row["domain"]),
            approach=str(row["approach"]),
        )
        print(f"[{strftime('%H:%M:%S')}] ✓ Row {index}")
        return {"index": index, "result": result, "error": None}
    except Exception as exc:
        print(f"[{strftime('%H:%M:%S')}] ✗ Row {index}: {exc}")
        return {"index": index, "result": None, "error": str(exc)}


async def evaluate_async(
    save: bool = False,
    limit: int | None = None,
    prompt_index: int = 1,
) -> pd.DataFrame:
    df = pd.read_csv(DATA_DIR / INPUT_DATA)

    try:
        if limit is not None:
            df = df.head(limit)

        df["llm_CorrectOption"] = None
        df["llm_brief_explanation"] = None
        df["llm_error"] = None

        sem = asyncio.Semaphore(MAX_CONCURRENT)
        start_time = time()
        print(
            f"[{strftime('%H:%M:%S')}] Launching {len(df)} tasks "
            f"(prompt={prompt_index}, concurrency={MAX_CONCURRENT})..."
        )

        tasks = [
            _process_row(
                sem=sem,
                index=int(row["id"]),
                row=row,
                model=MODEL,
                prompt_index=prompt_index,
            )
            for _, row in df.iterrows()
        ]
        outcomes = await asyncio.gather(*tasks)

        # Write results back to df using original index
        id_to_iloc = {int(df.iloc[i]["id"]): i for i in range(len(df))}
        for outcome in outcomes:
            iloc = id_to_iloc[outcome["index"]]
            if outcome["result"] is not None:
                df.iloc[iloc, df.columns.get_loc("llm_CorrectOption")] = outcome[
                    "result"
                ].get("CorrectOption")
                df.iloc[iloc, df.columns.get_loc("llm_brief_explanation")] = outcome[
                    "result"
                ].get("brief_explanation")
            else:
                df.iloc[iloc, df.columns.get_loc("llm_error")] = outcome["error"]

        elapsed = time() - start_time
        print(f"[{strftime('%H:%M:%S')}] Done. {len(df)} rows in {int(elapsed)}s.")

        if save:
            out = get_result_path(prompt_index)
            df.to_csv(out, index=False)
            print(f"[{strftime('%H:%M:%S')}] Saved to {out}")

        return df
    except Exception as exc:
        print(f"[{strftime('%H:%M:%S')}] Error: {exc}")

        if save:
            out = get_result_path(prompt_index)
            df.to_csv(out, index=False)
            print(f"[{strftime('%H:%M:%S')}] Saved to {out}")

        return df


def evaluate(
    save: bool = False, limit: int | None = None, prompt_index: int = 1
) -> pd.DataFrame:
    return asyncio.run(
        evaluate_async(save=save, limit=limit, prompt_index=prompt_index)
    )


async def retry_errors_async(
    result_path: str,
    save: bool = True,
    prompt_index: int = 1,
) -> pd.DataFrame:
    df = pd.read_csv(result_path)

    failed = df[df["llm_error"].notna()].copy()
    print(f"[{strftime('%H:%M:%S')}] Found {len(failed)} failed rows to retry.")

    if failed.empty:
        print(f"[{strftime('%H:%M:%S')}] Nothing to retry.")
        return df

    sem = asyncio.Semaphore(MAX_CONCURRENT)
    start_time = time()

    tasks = [
        _process_row(
            sem=sem,
            index=int(row["id"]),
            row=row,
            model=MODEL,
            prompt_index=prompt_index,
        )
        for _, row in failed.iterrows()
    ]
    outcomes = await asyncio.gather(*tasks)

    id_to_iloc = {int(df.iloc[i]["id"]): i for i in range(len(df))}
    retried, still_failed = 0, 0
    for outcome in outcomes:
        iloc = id_to_iloc[outcome["index"]]
        if outcome["result"] is not None:
            df.iloc[iloc, df.columns.get_loc("llm_CorrectOption")] = outcome[
                "result"
            ].get("CorrectOption")
            df.iloc[iloc, df.columns.get_loc("llm_brief_explanation")] = outcome[
                "result"
            ].get("brief_explanation")
            df.iloc[iloc, df.columns.get_loc("llm_error")] = None
            retried += 1
        else:
            df.iloc[iloc, df.columns.get_loc("llm_error")] = outcome["error"]
            still_failed += 1

    elapsed = time() - start_time
    print(
        f"[{strftime('%H:%M:%S')}] Retry done in {int(elapsed)}s — recovered: {retried}, still failing: {still_failed}."
    )

    if save:
        df.to_csv(result_path, index=False)
        print(f"[{strftime('%H:%M:%S')}] Saved back to {result_path}")

    return df


def retry_errors(
    result_path: str, save: bool = True, prompt_index: int = 1
) -> pd.DataFrame:
    return asyncio.run(
        retry_errors_async(
            result_path=result_path, save=save, prompt_index=prompt_index
        )
    )


if __name__ == "__main__":
    evaluate(save=True, prompt_index=1)
