from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
PROMPTS_DIR = BASE_DIR / "prompts"


def get_promtp(prompt_index: int, **kwargs: str) -> str:
    with open(PROMPTS_DIR / f"prompt{prompt_index}.txt", "r") as f:
        prompt = f.read()

    return prompt.format(**kwargs)
