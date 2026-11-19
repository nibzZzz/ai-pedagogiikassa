"""Exercise generation: builds the prompts, asks the LLM for drafts and keeps only the
statements that pass the checks below. Model choice and API calls live in llm_service."""
import logging
import os
import random
import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import TypeVar

from pydantic import BaseModel, ValidationError

from schemas import (FalseStatementDraft, OpenQuestionDraft, OpenQuestionExercise, OpenQuestionsDraft,
                     TrueFalseDraft, TrueFalseExercise, TrueStatementDraft)
from services.llm_service import EXERCISE_LOCAL_MODEL, OLLAMA_OPTIONS, call_llm

logger = logging.getLogger(__name__)

PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"
EXERCISES_DIR = PROMPTS_DIR / "exercises"
EXERCISE_ATTEMPTS = 2  # one retry if the model returns JSON that doesn't fit the schema
EXTRA_STATEMENTS = 1  # asked for on top of the requested count, to replace ones filtered out
EXTRA_QUESTIONS = 1  # the same for open questions
NEGATION_WORDS = {"ei", "en", "et", "emme", "ette", "eivät"}
# With these, swapping the number may not make a statement false ("yli 450" -> "yli 100")
RANGE_WORDS = {"yli", "alle", "vähintään", "ainakin", "enintään", "korkeintaan"}
NUMBER_PATTERN = re.compile(r"\d+(?:\s\d{3})*(?:,\d+)?")
FACT_STEM_LENGTH = 4  # letters compared when checking a fact appears in a statement
# Ignored when checking whether a question already contains its own answer
ANSWER_FILLER_WORDS = {"koska", "sillä", "siksi", "että", "jotta", "kun", "hän", "he", "se", "ne",
                       "on", "oli", "ovat", "olivat", "ja", "myös"}


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8").strip()


def build_true_false_prompt(text: str, level: str, true_count: int, false_count: int) -> tuple[str, str]:
    """System prompt + user prompt from prompts/exercises/. The language of the statements
    follows the same level description as the adapted text (prompts/levels/), and
    prompts/exercises/levels/ says what the statements test at each level."""
    system = _read(EXERCISES_DIR / "true_false_system.txt")
    user_template = _read(EXERCISES_DIR / "true_false_user.txt")
    language_spec = _read(PROMPTS_DIR / "levels" / f"{level}.txt")
    exercise_spec = _read(EXERCISES_DIR / "levels" / f"{level}.txt")
    user = (user_template.replace("{LANGUAGE_SPEC}", language_spec)
            .replace("{EXERCISE_SPEC}", exercise_spec)
            .replace("{LEVEL}", level)
            .replace("{TRUE_COUNT}", str(true_count))
            .replace("{FALSE_COUNT}", str(false_count))
            .replace("{TEXT}", text.strip()))
    return system, user


def _normalize(s: str) -> str:
    """Lowercase, single spaces, no trailing punctuation: for comparing sentences loosely."""
    return " ".join(s.lower().split()).strip(" .!?\"'")


def _words(s: str) -> list[str]:
    return [w for w in (w.strip(".,!?;:\"'()–-") for w in s.lower().split()) if w]


def _numbers(s: str) -> set[str]:
    """Numbers as written in Finnish: "3 500" and "3,2" count as one number each."""
    return {re.sub(r"\s", "", n) for n in NUMBER_PATTERN.findall(s)}


def _has_negation(s: str) -> bool:
    return not NEGATION_WORDS.isdisjoint(_words(s))


def _mentions(fact: str, statement: str) -> bool:
    """Loosely checks that every word of `fact` appears in `statement`. Finnish inflects words,
    so only the first few letters are compared ("Tampereella" ~ "Tampere"). Numbers must match
    exactly. Consonant gradation ("äiti" ~ "äidille") can cause a false miss; the item is
    then dropped, which is the safe direction."""
    statement_words = _words(statement)
    for word in _words(fact):
        if word.isdigit():
            if word not in statement_words:
                return False
        elif len(word) >= 3:
            stem = word[:FACT_STEM_LENGTH]
            if not any(w.startswith(stem) for w in statement_words):
                return False
    return True


@dataclass
class _Used:
    """What the kept statements already cover, shared between the true and false lists.
    One sentence may give several statements, but each fact is tested only once
    (otherwise e.g. "asuu Tampereella" (true) and "asuu Helsingissä" (false) give each other away)."""
    statements: set[str] = field(default_factory=set)
    facts: dict[str, list[str]] = field(default_factory=dict)  # source sentence -> key facts

    def has_fact(self, source: str, key_fact: str) -> bool:
        return any(_mentions(f, key_fact) or _mentions(key_fact, f)
                   for f in self.facts.get(source, []))

    def add(self, draft: TrueStatementDraft | FalseStatementDraft) -> None:
        self.statements.add(_normalize(draft.statement))
        self.facts.setdefault(_normalize(draft.source_sentence), []).append(draft.key_fact)


def _rejection_reason(draft: TrueStatementDraft | FalseStatementDraft, is_false: bool,
                      used: _Used) -> str | None:
    statement = _normalize(draft.statement)
    source = _normalize(draft.source_sentence)
    if not statement or not draft.key_fact.strip():
        return "empty"
    if statement in used.statements:
        return "repeats a statement"
    if used.has_fact(source, draft.key_fact):
        return "tests a fact already used"
    if not is_false:
        # A true statement that lost its key fact has usually been blurred or changed
        return None if _mentions(draft.key_fact, draft.statement) else "key fact missing"
    if statement == source or _normalize(draft.replacement) == _normalize(draft.key_fact):
        return "nothing changed"
    if _has_negation(statement) and not _has_negation(source):
        return "false only by negation"  # weak exercise, and the model does it despite the prompt
    if not RANGE_WORDS.isdisjoint(_words(statement)):
        # "yli 450" -> "yli 100" is actually true and "yli 600" is undecided
        return "range word makes it ambiguous"
    if not _numbers(draft.key_fact) and len(_numbers(statement) & _numbers(source)) >= 2:
        # Keeping both ends of a change while swapping its direction gives a contradiction:
        # "nousee 35 eurosta 40 euroon" -> "laskee 35 eurosta 40 euroon"
        return "contradictory: changed a word but kept both numbers"
    if not _mentions(draft.replacement, draft.statement):
        return "replacement missing"
    if _mentions(draft.key_fact, draft.statement):
        return "key fact still present"
    return None


def _same_word(a: str, b: str) -> bool:
    """Loosely the same word despite inflection: the shared start may differ from the
    shorter word by at most 3 letters ("Tampere" ~ "Tampereella", "Virtanen" ~ "Virtasen",
    but not "Virtanen" ~ "Virtusen")."""
    shared = len(os.path.commonprefix([a, b]))
    return shared >= max(3, min(len(a), len(b)) - 3)


def _unknown_name(statement: str, text_words: list[str], allowed: str) -> str | None:
    """A capitalised word (usually a name) that is not in the text, e.g. "Virtanen" written as
    "Virtusen". The first word is skipped, as every sentence starts with a capital.
    `allowed` is a false statement's replacement, which is new on purpose."""
    for raw in statement.split()[1:]:
        word = raw.strip(".,!?;:\"'()")
        if not word[:1].isupper() or (allowed and _mentions(word, allowed)):
            continue
        if not any(_same_word(word.lower(), t) for t in text_words):
            return word
    return None


def _clean_drafts(drafts: list, wanted: int, text: str, is_false: bool, used: _Used) -> list:
    """Keeps up to `wanted` drafts that pass the checks in _rejection_reason and _unknown_name."""
    norm_text = _normalize(text)
    text_words = _words(text)
    kept = []
    for draft in drafts:
        if len(kept) == wanted:
            break  # later drafts don't use up facts they won't be shown for
        reason = _rejection_reason(draft, is_false, used)
        name = None if reason else _unknown_name(
            draft.statement, text_words, draft.replacement if is_false else "")
        if name:
            reason = f"name not in text: {name}"
        if reason:
            logger.info("Dropped %s statement (%s): %r", "false" if is_false else "true",
                        reason, draft.model_dump())
            continue
        if _normalize(draft.source_sentence) not in norm_text:
            logger.warning("Source sentence not found in text: %r", draft.source_sentence)
        used.add(draft)
        kept.append(draft)
    return kept


DraftT = TypeVar("DraftT", bound=BaseModel)


async def _ask_for_draft(prompt: str, system: str, draft_model: type[DraftT]) -> DraftT:
    """Asks the LLM for JSON that fits `draft_model`, retrying if it doesn't."""
    schema = draft_model.model_json_schema()
    for attempt in range(1, EXERCISE_ATTEMPTS + 1):
        raw = await call_llm(prompt, system, OLLAMA_OPTIONS, schema, EXERCISE_LOCAL_MODEL)
        try:
            return draft_model.model_validate_json(raw)
        except ValidationError:
            logger.warning("Exercise JSON invalid (attempt %d/%d): %r", attempt, EXERCISE_ATTEMPTS, raw)
    raise RuntimeError("The model did not return valid exercise JSON.")


async def generate_true_false(text: str, level: str, count: int) -> list[TrueFalseExercise]:
    false_count = count // 2
    true_count = count - false_count
    system, prompt = build_true_false_prompt(
        text, level, true_count + EXTRA_STATEMENTS, false_count + EXTRA_STATEMENTS)
    draft = await _ask_for_draft(prompt, system, TrueFalseDraft)

    used = _Used()
    trues = _clean_drafts(draft.true_statements, true_count, text, False, used)
    falses = _clean_drafts(draft.false_statements, false_count, text, True, used)
    exercises = (
        [TrueFalseExercise(statement=d.statement.strip(), answer=True, evidence=d.source_sentence.strip()) for d in trues]
        + [TrueFalseExercise(statement=d.statement.strip(), answer=False, evidence=d.source_sentence.strip()) for d in falses]
    )
    if not exercises:
        raise RuntimeError("The model returned no usable statements.")
    random.shuffle(exercises)
    return exercises


# --- Open questions (B levels) ---------------------------------------------------------

def build_open_question_prompt(text: str, level: str, count: int) -> tuple[str, str]:
    """System prompt + user prompt for open questions. Like true/false: the language follows
    prompts/levels/, and prompts/exercises/open_question_levels/ says what is asked at each level."""
    system = _read(EXERCISES_DIR / "open_question_system.txt")
    user_template = _read(EXERCISES_DIR / "open_question_user.txt")
    language_spec = _read(PROMPTS_DIR / "levels" / f"{level}.txt")
    exercise_spec = _read(EXERCISES_DIR / "open_question_levels" / f"{level}.txt")
    user = (user_template.replace("{LANGUAGE_SPEC}", language_spec)
            .replace("{EXERCISE_SPEC}", exercise_spec)
            .replace("{LEVEL}", level)
            .replace("{COUNT}", str(count))
            .replace("{TEXT}", text.strip()))
    return system, user


def _gives_away(answer: str, question: str) -> bool:
    """True if every content word of the model answer is already in the question
    ("Miksi Kalle myöhästyi bussista ja käveli?" / "Koska hän myöhästyi bussista.")."""
    content = [w for w in _words(answer) if w not in ANSWER_FILLER_WORDS]
    return bool(content) and _mentions(" ".join(content), question)


def _open_question_rejection_reason(draft: OpenQuestionDraft, text_words: list[str],
                                    used_questions: set[str]) -> str | None:
    question = _normalize(draft.question)
    if not question or not draft.model_answer.strip() or not draft.source_sentences.strip():
        return "empty"
    if not draft.question.strip().endswith("?"):
        return "not a question"
    if question in used_questions:
        return "repeats a question"
    if _gives_away(draft.model_answer, draft.question):
        return "answer given away in the question"
    for field_text in (draft.question, draft.model_answer):
        name = _unknown_name(field_text, text_words, "")
        if name:
            return f"name not in text: {name}"
    # TODO: more checks once we see what goes wrong in practice, e.g.
    # - two questions about the same source sentences and the same thing
    # - an "inference" question whose answer is copied word for word from the text
    #   (it is then really a cause_effect / fact question)
    # - a question about the student's own opinion despite the prompt
    return None


def _position_in_text(source: str, norm_text: str) -> int:
    """Where the question's source sentences start in the text, for ordering questions in
    reading order. Only the start is matched, as sentences from different parts of the text
    are not contiguous. Not found -> after everything else."""
    pos = norm_text.find(_normalize(source)[:40])
    return pos if pos >= 0 else len(norm_text)


async def generate_open_questions(text: str, level: str, count: int) -> list[OpenQuestionExercise]:
    system, prompt = build_open_question_prompt(text, level, count + EXTRA_QUESTIONS)
    draft = await _ask_for_draft(prompt, system, OpenQuestionsDraft)

    norm_text = _normalize(text)
    text_words = _words(text)
    used_questions: set[str] = set()
    kept: list[OpenQuestionDraft] = []
    for q in draft.questions:
        if len(kept) == count:
            break
        reason = _open_question_rejection_reason(q, text_words, used_questions)
        if reason:
            logger.info("Dropped open question (%s): %r", reason, q.model_dump())
            continue
        if _normalize(q.source_sentences) not in norm_text:
            logger.warning("Source sentences not found in text: %r", q.source_sentences)
        used_questions.add(_normalize(q.question))
        kept.append(q)

    if not kept:
        raise RuntimeError("The model returned no usable questions.")
    # TODO: the level prompts ask for a mix of question types; if the model ignores that,
    # ask for the missing types here (or rebalance) instead of only logging it.
    logger.info("Open question types: %s", dict(Counter(q.question_type for q in kept)))

    kept.sort(key=lambda q: _position_in_text(q.source_sentences, norm_text))
    return [OpenQuestionExercise(question=q.question.strip(), question_type=q.question_type,
                                 model_answer=q.model_answer.strip(),
                                 evidence=q.source_sentences.strip())
            for q in kept]
