from __future__ import annotations

from typing import Iterable

import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

from app.config import Settings


class BaseTranslator:
    def translate_many(self, texts: list[str]) -> list[str]:
        raise NotImplementedError


class IdentityTranslator(BaseTranslator):
    def translate_many(self, texts: list[str]) -> list[str]:
        return texts


class LocalNLLBTranslator(BaseTranslator):
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

        use_cuda = (
            self.settings.translation_device == "cuda" and torch.cuda.is_available()
        )
        self.device = torch.device("cuda" if use_cuda else "cpu")

        self.tokenizer = AutoTokenizer.from_pretrained(
            self.settings.translation_model,
            cache_dir=str(self.settings.model_cache_dir / "translation"),
        )
        self.model = AutoModelForSeq2SeqLM.from_pretrained(
            self.settings.translation_model,
            cache_dir=str(self.settings.model_cache_dir / "translation"),
        ).to(self.device)

        self.target_lang_id = self.tokenizer.convert_tokens_to_ids(
            self.settings.nllb_tgt_lang
        )

    def _batched(self, items: Iterable[str], size: int) -> Iterable[list[str]]:
        batch: list[str] = []
        for item in items:
            batch.append(item)
            if len(batch) >= size:
                yield batch
                batch = []
        if batch:
            yield batch

    def translate_many(self, texts: list[str]) -> list[str]:
        outputs: list[str] = []

        for batch in self._batched(texts, self.settings.translation_batch_size):
            normalized = [self._normalize_text(t) for t in batch]
            self.tokenizer.src_lang = self.settings.nllb_src_lang

            encoded = self.tokenizer(
                normalized,
                return_tensors="pt",
                padding=True,
                truncation=True,
                max_length=512,
            )
            encoded = {k: v.to(self.device) for k, v in encoded.items()}

            with torch.no_grad():
                generated_tokens = self.model.generate(
                    **encoded,
                    forced_bos_token_id=self.target_lang_id,
                    max_length=512,
                    num_beams=4,
                )

            decoded = self.tokenizer.batch_decode(
                generated_tokens,
                skip_special_tokens=True,
            )
            outputs.extend([self._postprocess_text(x) for x in decoded])

        return outputs

    @staticmethod
    def _normalize_text(text: str) -> str:
        return " ".join(text.strip().split()) or "..."

    @staticmethod
    def _postprocess_text(text: str) -> str:
        text = text.strip()
        text = text.replace(" ,", "，").replace(" .", "。")
        text = text.replace(" !", "！").replace(" ?", "？")
        return text
