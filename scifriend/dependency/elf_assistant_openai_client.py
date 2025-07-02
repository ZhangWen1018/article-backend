import functools

from openai import AsyncOpenAI

from scifriend.config import settings


@functools.lru_cache
def get_elf_openai_client() -> AsyncOpenAI:
    return AsyncOpenAI(
        base_url=settings.elf_assistant_settings.openai_base_url,
        api_key=settings.elf_assistant_settings.openai_api_key
    )
