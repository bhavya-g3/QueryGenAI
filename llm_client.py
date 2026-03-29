# llm_client.py

import requests
import time
import random


class LLMClient:
    def __init__(
        self,
        base_url="http://127.0.0.1:1234/v1",
        model="meta-llama-3.1-8b-instruct",
        timeout=45,
        max_retries=4,
        backoff_base=0.5,
    ):
        self.base_url = base_url.rstrip("/")
        self.url = f"{self.base_url}/chat/completions"
        self.model = model
        self.timeout = timeout
        self.max_retries = max_retries
        self.backoff_base = backoff_base
        self.session = requests.Session()

    def call_llm(self, prompt):
        """
        Sends a prompt to LM Studio using /v1/chat/completions (chat API).
        Returns the generated text.
        """

        payload = {
            "model": self.model,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "temperature": 0,
            "max_tokens": 256
        }

        retries = 0

        while True:
            try:
                response = self.session.post(
                    self.url,
                    json=payload,
                    timeout=self.timeout,
                    headers={"Content-Type": "application/json"},
                )

                if response.status_code == 200:
                    data = response.json()
                    return data["choices"][0]["message"]["content"]

                # Retry on transient errors
                if response.status_code in (429, 500, 502, 503, 504):
                    raise Exception(f"Transient HTTP {response.status_code}")

                # Non-retryable error
                raise Exception(f"HTTP {response.status_code}: {response.text}")

            except Exception as e:
                retries += 1
                if retries > self.max_retries:
                    raise RuntimeError(f"LLM request failed after retries: {e}")

                backoff = self.backoff_base * (2 ** (retries - 1)) + random.uniform(0, 0.3)
                print(f"[Retry {retries}] Error: {e} — retrying in {backoff:.1f}s")
                time.sleep(backoff)
