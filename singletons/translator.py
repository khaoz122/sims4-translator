# -*- coding: utf-8 -*-

import html
import random
import re
import threading
import time
import requests
from collections import namedtuple
from typing import Callable, List, Optional

from singletons.config import config
from singletons.interface import interface
from singletons.languages import languages


Response = namedtuple('Response', 'status_code text')

_UA = (
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
    'AppleWebKit/537.36 (KHTML, like Gecko) '
    'Chrome/131.0.0.0 Safari/537.36'
)

_RETRYABLE = {429, 500, 502, 503, 504}


def _google_lang(code: Optional[str]) -> str:
    if not code:
        return 'auto'
    if '-' in code:
        lang, region = code.split('-', 1)
        return '{}-{}'.format(lang.lower(), region.upper())
    return code.lower()


def parse_gtx(payload) -> Optional[str]:
    """Join the translated segments of a translate_a/single JSON payload."""
    if not isinstance(payload, list) or not payload or not isinstance(payload[0], list):
        return None
    parts = []
    for seg in payload[0]:
        if isinstance(seg, list) and seg and isinstance(seg[0], str):
            parts.append(seg[0])
    text = ''.join(parts)
    return text if text else None


def clean_model_text(text: str) -> str:
    cleaned = text.strip()
    if cleaned.startswith('```'):
        cleaned = re.sub(r'^```[a-zA-Z0-9]*\s*', '', cleaned)
        cleaned = re.sub(r'\s*```$', '', cleaned).strip()
    if len(cleaned) >= 2 and cleaned[0] == cleaned[-1] and cleaned[0] in '"\'':
        inner = cleaned[1:-1]
        if '\n' not in cleaned[:1]:
            cleaned = inner
    return cleaned


class Translator:

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._next_at = {}
        self._gap = {
            'google': 0.9,
            'mymemory': 0.45,
            'deepl': 0.2,
            'ai': 0.3,
        }

    @property
    def engines(self) -> List[str]:
        engines = ['Google', 'MyMemory']
        if (config.value('api', 'deepl_key') or '').strip():
            engines.append('DeepL')
        if (config.value('api', 'ai_key') or '').strip():
            engines.append('AI')
        return engines

    @property
    def available(self) -> bool:
        return len(self.engines) > 0

    def _acquire(self, engine: str) -> None:
        while True:
            with self._lock:
                now = time.monotonic()
                wait = self._next_at.get(engine, 0) - now
                if wait <= 0:
                    self._next_at[engine] = now + self._gap.get(engine, 0.3)
                    return
            time.sleep(min(wait, 0.25))

    def _slow_down(self, engine: str) -> None:
        with self._lock:
            current = self._gap.get(engine, 0.5)
            self._gap[engine] = min(8.0, current * 1.8)

    def _fail(self, status: int) -> Response:
        return Response(
            status,
            interface.text('Errors', 'Translation failed with error code: {}').format(status),
        )

    def _call(self, engine: str, fn: Callable[[], Response]) -> Response:
        delay = 1.2
        last = self._fail(503)
        for attempt in range(4):
            self._acquire(engine)
            try:
                last = fn()
            except requests.Timeout:
                last = self._fail(503)
            except requests.RequestException as exc:
                last = Response(503, str(exc))
            if last.status_code not in _RETRYABLE:
                return last
            self._slow_down(engine)
            if attempt == 3:
                break
            time.sleep(delay + random.uniform(0, 0.35))
            delay = min(8.0, delay * 2)
        if last.status_code == 429:
            return Response(
                429,
                interface.text('Errors', 'Rate limit reached. This line was skipped after retrying.'),
            )
        return last

    @staticmethod
    def extract_placeholders(text):
        extracted_items = []

        def save_and_replace_pattern(match):
            extracted_items.append(match.group(0))
            return '({})'.format(len(extracted_items) - 1)

        modified_text = re.sub(r'{[A-Za-z]?\d+\.[^{}]+}|<[^>]+>', save_and_replace_pattern, text)
        return modified_text, extracted_items

    @staticmethod
    def insert_placeholders(text, placeholders):
        for i, placeholder in enumerate(placeholders):
            text = text.replace('({})'.format(i), placeholder)

        text = re.sub(r'(<[^/][^>]+>)\s+', r'\1', text)
        text = re.sub(r'\s+(</[^>]+>)', r'\1', text)
        return text

    def translate(self, engine: str, text: str) -> Response:
        modified_text, placeholders = self.extract_placeholders(text)
        modified_text = modified_text.replace('\\n', '\n')

        engine_name = (engine or '').lower()
        if engine_name == 'mymemory':
            response = self.__mymemory(modified_text)
        elif engine_name == 'deepl':
            response = self.__deepl(modified_text)
        elif engine_name == 'ai':
            response = self.__ai(modified_text)
        else:
            response = self.__google(modified_text)

        if response.status_code != 200:
            return response

        translated_text = response.text.replace('\n', '\\n')
        translated_text = self.insert_placeholders(translated_text, placeholders)
        return Response(response.status_code, translated_text)

    def _google_once(self, text: str, sl: str, tl: str, client: str) -> Response:
        url = 'https://translate.googleapis.com/translate_a/single'
        req = requests.get(
            url,
            params={'client': client, 'sl': sl, 'tl': tl, 'dt': 't', 'q': text},
            headers={'User-Agent': _UA},
            timeout=15,
        )
        if req.status_code != 200:
            return self._fail(req.status_code)
        try:
            parsed = parse_gtx(req.json())
        except ValueError:
            parsed = None
        if not parsed:
            return Response(
                502,
                interface.text('Errors', 'Could not read the translation service response.'),
            )
        return Response(200, html.unescape(parsed))

    def __google(self, text: str) -> Response:
        language = languages.destination
        if not (language and language.google):
            return Response(404, interface.text('Errors', 'Language code not found!'))

        source = languages.source
        sl = _google_lang(source.google) if source and source.google else 'auto'
        tl = _google_lang(language.google)

        def once() -> Response:
            last = self._fail(429)
            for client in ('gtx', 'dict-chrome-ex'):
                last = self._google_once(text, sl, tl, client)
                if last.status_code == 200 or last.status_code not in (429, 503, 502):
                    return last
            return last

        response = self._call('google', once)
        if response.status_code == 429 and len(text) <= 500:
            fallback = self.__mymemory(text)
            if fallback.status_code == 200:
                return fallback
        return response

    def __mymemory(self, text: str) -> Response:
        if len(text) > 500:
            return Response(404, interface.text('Errors', 'A maximum of 500 characters is allowed.'))

        src = languages.source
        dst = languages.destination
        if not (src and src.google and dst and dst.google):
            return Response(404, interface.text('Errors', 'Language code not found!'))

        payload = {'langpair': '{}|{}'.format(src.google, dst.google), 'q': text}
        url = 'https://api.mymemory.translated.net/get'

        def once() -> Response:
            req = requests.get(url, params=payload, headers={'User-Agent': _UA}, timeout=15)
            if req.status_code != 200:
                return self._fail(req.status_code)
            try:
                content = req.json()
                translated = content['responseData']['translatedText']
            except (ValueError, KeyError, TypeError):
                return Response(
                    502,
                    interface.text('Errors', 'Could not read the translation service response.'),
                )
            if not isinstance(translated, str):
                return Response(
                    502,
                    interface.text('Errors', 'Could not read the translation service response.'),
                )
            upper = translated.upper()
            if 'MYMEMORY WARNING' in upper or upper.startswith('QUERY LENGTH LIMIT'):
                return Response(456, interface.text('Errors', 'Your quota has exceeded!'))
            return Response(200, translated)

        return self._call('mymemory', once)

    def __deepl(self, text: str, xml_mode=True) -> Response:
        api_key = (config.value('api', 'deepl_key') or '').strip()
        if not api_key:
            return Response(401, interface.text('Errors', 'Invalid API key.'))

        src = languages.source
        dst = languages.destination
        if not (src and src.deepl and dst and dst.deepl):
            return Response(404, interface.text('Errors', 'Language code not found!'))

        payload = {
            'text': text,
            'source_lang': src.deepl,
            'target_lang': dst.deepl,
            'split_sentences': 1,
            'tag_handling': 'xml' if xml_mode else 'plain',
        }
        api_url = 'https://api-free.deepl.com/v2/translate' if ':fx' in api_key else 'https://api.deepl.com/v2/translate'

        def once() -> Response:
            resp = requests.post(
                api_url,
                data=payload,
                headers={'Authorization': 'DeepL-Auth-Key {}'.format(api_key)},
                timeout=20,
            )
            if resp.status_code == 200:
                try:
                    txt = resp.json()['translations'][0]['text']
                except (ValueError, KeyError, IndexError, TypeError):
                    return Response(
                        502,
                        interface.text('Errors', 'Could not read the translation service response.'),
                    )
                return Response(200, txt)
            if resp.status_code == 403:
                return Response(403, interface.text('Errors', 'Invalid API key.'))
            if resp.status_code == 456:
                return Response(456, interface.text('Errors', 'Your quota has exceeded!'))
            if resp.status_code == 500:
                return Response(
                    500,
                    interface.text('Errors', 'There was a temporary problem with the DeepL Service.'),
                )
            return self._fail(resp.status_code)

        return self._call('deepl', once)

    def __ai(self, text: str) -> Response:
        api_key = (config.value('api', 'ai_key') or '').strip()
        if not api_key:
            return Response(401, interface.text('Errors', 'AI API key is not set.'))

        base = (config.value('api', 'ai_base') or 'https://api.x.ai/v1').strip().rstrip('/')
        model = (config.value('api', 'ai_model') or 'grok-4.5').strip()
        src = languages.source
        dst = languages.destination
        src_name = src.locale if src else 'the source language'
        dst_name = dst.locale if dst else 'the destination language'
        system = (
            'You translate strings from The Sims 4. '
            'Translate from {src} to {dst}. '
            'Reply with only the translation. No quotes, labels, or notes. '
            'Keep tokens like (0) or (1), line breaks, and XML tags exactly as they are. '
            'If the input has several lines, return the same number of lines in the same order.'
        ).format(src=src_name, dst=dst_name)

        def once() -> Response:
            resp = requests.post(
                base + '/chat/completions',
                headers={
                    'Authorization': 'Bearer ' + api_key,
                    'Content-Type': 'application/json',
                },
                json={
                    'model': model,
                    'temperature': 0.2,
                    'messages': [
                        {'role': 'system', 'content': system},
                        {'role': 'user', 'content': text},
                    ],
                },
                timeout=90,
            )
            if resp.status_code == 200:
                try:
                    content = resp.json()['choices'][0]['message']['content']
                except (ValueError, KeyError, IndexError, TypeError):
                    return Response(
                        502,
                        interface.text('Errors', 'Could not read the translation service response.'),
                    )
                if isinstance(content, list):
                    chunks = []
                    for part in content:
                        if isinstance(part, str):
                            chunks.append(part)
                        elif isinstance(part, dict):
                            chunks.append(part.get('text') or '')
                    content = ''.join(chunks)
                if not isinstance(content, str) or not content.strip():
                    return Response(
                        502,
                        interface.text('Errors', 'Could not read the translation service response.'),
                    )
                return Response(200, clean_model_text(content))
            if resp.status_code in (401, 403):
                return Response(resp.status_code, interface.text('Errors', 'Invalid API key.'))
            detail = ''
            try:
                err = resp.json().get('error')
                if isinstance(err, dict):
                    detail = err.get('message') or ''
                elif isinstance(err, str):
                    detail = err
            except ValueError:
                detail = ''
            message = interface.text('Errors', 'Translation failed with error code: {}').format(resp.status_code)
            if detail:
                message = '{} ({})'.format(message, detail[:180])
            return Response(resp.status_code, message)

        return self._call('ai', once)


translator = Translator()
