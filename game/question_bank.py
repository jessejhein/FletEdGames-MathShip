"""
Question generation for MathShip.
"""

import json
import random
from dataclasses import dataclass
from pathlib import Path

from .config import GameConfig, QuestionType

FACTS_FILE = Path(__file__).resolve().parent.parent / "data" / "multiplication_5_9.json"
FACTOR_RANGE = range(5, 10)


@dataclass(frozen=True)
class Question:
    """Single math prompt ready for presentation."""

    question: str
    answer: int
    options: tuple[int, ...]
    fact: str
    left_factor: int
    right_factor: int


class QuestionPool:
    """Manages question generation, draw order, and recycling."""

    def __init__(self, config: GameConfig, rng: random.Random | None = None) -> None:
        self.config = config
        self.rng = rng or random.Random()
        self._templates = self._load_templates()
        self._remaining = self._build_question_sequence(target_count=config.question_count)

    def _load_templates(self) -> tuple[dict[str, int | str], ...]:
        """Load the multiplication fact templates from disk."""
        with FACTS_FILE.open("r", encoding="utf-8") as file_handle:
            raw_data = json.load(file_handle)

        return tuple(raw_data["facts"])

    def _build_question_sequence(self, target_count: int) -> list[Question]:
        """
        Build the playable question sequence.

        Counts larger than the 25 base facts are supported by cycling through
        shuffled passes of the template set so repeated facts stay spaced out.
        """
        questions: list[Question] = []
        templates = list(self._templates)
        last_fact = ""

        while len(questions) < target_count:
            self.rng.shuffle(templates)
            if templates and templates[0]["fact"] == last_fact:
                templates.append(templates.pop(0))

            for template in templates:
                question = self._create_question(template=template)
                questions.append(question)
                last_fact = question.fact
                if len(questions) >= target_count:
                    break

        return questions

    def _create_question(self, template: dict[str, int | str]) -> Question:
        """Create a question from a fact template."""
        left_factor = int(template["left_factor"])
        right_factor = int(template["right_factor"])
        answer = int(template["answer"])
        question_text = self._build_question_text(
            template=template,
            left_factor=left_factor,
            right_factor=right_factor,
        )
        options = ()
        if self.config.question_type == QuestionType.MULTIPLE_CHOICE:
            options = self._generate_options(
                left_factor=left_factor,
                right_factor=right_factor,
                answer=answer,
            )

        return Question(
            question=question_text,
            answer=answer,
            options=options,
            fact=str(template["fact"]),
            left_factor=left_factor,
            right_factor=right_factor,
        )

    def _build_question_text(
        self,
        template: dict[str, int | str],
        left_factor: int,
        right_factor: int,
    ) -> str:
        """Return the prompt text for a question."""
        if self.config.math_only_mode:
            return f"{left_factor}x{right_factor}"

        variants = template.get("variants", [template.get("question", "")])
        return str(self.rng.choice(variants))

    def _generate_options(self, left_factor: int, right_factor: int, answer: int) -> tuple[int, ...]:
        """Generate five answer choices with factor-mutated distractors."""
        distractors = self._generate_distractors(
            left_factor=left_factor,
            right_factor=right_factor,
            answer=answer,
        )
        options = distractors[:4] + [answer]
        self.rng.shuffle(options)
        return tuple(options)

    def _generate_distractors(self, left_factor: int, right_factor: int, answer: int) -> list[int]:
        """Generate mathematically related distractors."""
        candidate_products: set[int] = set()
        mutations = [
            (left_factor + 1, right_factor),
            (left_factor - 1, right_factor),
            (left_factor, right_factor + 1),
            (left_factor, right_factor - 1),
            (left_factor + 1, right_factor - 1),
            (left_factor - 1, right_factor + 1),
            (left_factor + 1, right_factor + 1),
            (left_factor - 1, right_factor - 1),
        ]

        for mutated_left, mutated_right in mutations:
            if mutated_left not in FACTOR_RANGE or mutated_right not in FACTOR_RANGE:
                continue
            candidate_products.add(mutated_left * mutated_right)

        if self.config.distractor_mode == "hard":
            for other_left in FACTOR_RANGE:
                for other_right in FACTOR_RANGE:
                    candidate_products.add(other_left * other_right)

        candidate_products.discard(answer)
        sorted_candidates = sorted(candidate_products, key=lambda value: (abs(value - answer), value))

        if len(sorted_candidates) < 4:
            for other_left in FACTOR_RANGE:
                for other_right in FACTOR_RANGE:
                    product = other_left * other_right
                    if product != answer:
                        sorted_candidates.append(product)
            deduped: list[int] = []
            seen: set[int] = set()
            for value in sorted_candidates:
                if value in seen:
                    continue
                seen.add(value)
                deduped.append(value)
            sorted_candidates = deduped

        return sorted_candidates[:4]

    def draw(self) -> Question | None:
        """Draw the next question, if any remain."""
        if not self._remaining:
            return None
        return self._remaining.pop(0)

    def recycle(self, question: Question) -> None:
        """Reinsert a missed question later in the sequence."""
        insert_at = len(self._remaining)
        if self._remaining:
            insert_at = self.rng.randint(1, len(self._remaining))
        self._remaining.insert(insert_at, question)

    @property
    def remaining_count(self) -> int:
        """Return the number of queued questions."""
        return len(self._remaining)
