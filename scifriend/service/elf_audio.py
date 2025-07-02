import os
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
import re
import string
import asyncio
SYMBOLS_MAPPING = {
    "‘": "'",
    "’": "'",
}
END_PUNCTUATIONS = {".", "!", "?", "。", "！", "？", ",", "，", "；", ";", "”。"," "}
REPLACE_SYMBOL_REGEX = re.compile(
    "|".join(re.escape(p) for p in SYMBOLS_MAPPING.keys())
)
EMOJI_REGEX = re.compile(
    "["
    "\U0001F600-\U0001F64F"  # emoticons
    "\U0001F300-\U0001F5FF"  # symbols & pictographs
    "\U0001F680-\U0001F6FF"  # transport & map symbols
    "\U0001F1E0-\U0001F1FF"  # flags (iOS)
    "]+",
    flags=re.UNICODE,
)

def utf_8_len(text: str):
    return len(text.encode("utf-8"))

def break_text(texts, length, splits: set):
    for text in texts:
        if utf_8_len(text) <= length:
            yield text
            continue

        curr = ""
        for char in text:
            curr += char

            if char in splits:
                yield curr
                curr = ""

        if curr:
            yield curr


def break_text_by_length(texts, length):
    for text in texts:
        if utf_8_len(text) <= length:
            yield text
            continue

        curr = ""
        for char in text:
            curr += char

            if utf_8_len(curr) >= length:
                yield curr
                curr = ""

        if curr:
            yield curr

def add_cleaned(curr, segments):
    curr = curr.strip()
    if curr and not all(c.isspace() or c in string.punctuation for c in curr):
        segments.append(curr)
    
def clean_text(text):
    # Clean the text
    text = text.strip()

    # Replace all chinese symbols with their english counterparts
    text = REPLACE_SYMBOL_REGEX.sub(lambda x: SYMBOLS_MAPPING[x.group()], text)

    # Remove emojis
    text = EMOJI_REGEX.sub(r"", text)

    # Remove continuous periods (...) and commas (,,,)
    text = re.sub(r"[,]{2,}", lambda m: m.group()[0], text)

    return text


class LLMChain:
    def __init__(self, api_key):
        self.local_chunk = ''
        self.llm = ChatOpenAI(
            model="deepseek-ai/DeepSeek-V3",
            temperature=0.5,
            streaming=True,
            openai_api_key=api_key,
            openai_api_base="https://api.siliconflow.cn/v1"
        )
        # 后面需要修改的Prompt
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", "我是人工智能对话机器人"),  # 系统提示
            ("human", "{input}"),  # 用户输入
        ])
        self.chain = self.prompt | self.llm


    async def stream_out(self, text_queue: asyncio.Queue, input_text, length=100):
        flag = 0
        async for chunk in self.chain.astream({"input": input_text}, chunk_size=20):
            length = 100 if flag == 1 else 30
            self.local_chunk = self.local_chunk + chunk.content
            if utf_8_len(self.local_chunk) > length and bool(set(chunk.content) & END_PUNCTUATIONS):
                texts = self.local_chunk.replace('\n', ' ')
                texts = re.sub(r'([.。！？，#*\- ])\1+', r'\1', texts)
                texts = re.sub(r'([#@$^~“”‘’"-*《》])', '', texts)
                texts = re.sub(r'-+', ' ', texts)
                texts = [texts]
                texts = break_text(texts, length, {".", "!", "?", "。", "！", "？", " ", ",", "，"})
                texts = list(texts)
                self.local_chunk = ''
                if texts[-1][-1] not in END_PUNCTUATIONS:
                    self.local_chunk = texts[-1]
                    texts = texts[:-1]
                curr = ""
                for text in texts:
                    if utf_8_len(curr) + utf_8_len(text) <= length:
                        curr += text
                    else:
                        curr = curr.strip()
                        if curr and not all(c.isspace() or c in string.punctuation for c in curr):
                            curr = clean_text(curr)
                            await text_queue.put(curr) 
                            flag = 1
                        curr = text
                if curr:
                    self.local_chunk = curr + self.local_chunk
        self.local_chunk = clean_text(self.local_chunk) 
        await text_queue.put(self.local_chunk) 
        await text_queue.put(None) 
        self.local_chunk = ''
