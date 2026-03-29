import httpx
import json
import re
from config.settings import get_settings
from utils.logger import get_logger

settings = get_settings()
logger = get_logger(__name__)


class OllamaService:
    def __init__(self):
        self.base_url = settings.ollama_base_url
        self.model = settings.ollama_model
        self.timeout = 120.0   # Mistral 7B Q4 on RTX 4050 ~15-20s per call

    async def generate(self, prompt: str, system: str = "") -> str:
        """Send a prompt to Ollama and return the response text."""
        payload = {
            "model": self.model,
            "prompt": prompt,
            "system": system,
            "stream": False,
            "options": {
                "temperature": 0.7,
                "top_p": 0.9,
                "num_predict": 1024,
            },
        }
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/api/generate",
                    json=payload,
                )
                response.raise_for_status()
                data = response.json()
                return data.get("response", "").strip()
        except httpx.TimeoutException:
            logger.error("Ollama request timed out")
            raise
        except Exception as e:
            logger.error(f"Ollama error: {e}")
            raise

    async def generate_json(self, prompt: str, system: str = "") -> dict:
        """Generate and parse JSON response from Ollama."""
        json_system = (
            system + "\nRespond ONLY with valid JSON. No preamble, no markdown fences."
        )
        raw = await self.generate(prompt, json_system)
        candidate = self._extract_json_block(raw)
        try:
            return json.loads(candidate)
        except json.JSONDecodeError:
            repaired = self._repair_common_json_issues(candidate)
            try:
                return json.loads(repaired)
            except json.JSONDecodeError as e:
                logger.warning(f"JSON parse failed (first pass): {e}")

        # Retry once in Ollama JSON mode for stricter output.
        strict_raw = await self._generate_json_mode(prompt, json_system)
        strict_candidate = self._extract_json_block(strict_raw)
        try:
            return json.loads(strict_candidate)
        except json.JSONDecodeError:
            strict_repaired = self._repair_common_json_issues(strict_candidate)
            try:
                return json.loads(strict_repaired)
            except json.JSONDecodeError as e:
                logger.error(f"JSON parse failed: {e}\nRaw: {strict_raw[:300]}")
                return {}

    async def _generate_json_mode(self, prompt: str, system: str = "") -> str:
        """Use Ollama native JSON mode for stricter structured output."""
        payload = {
            "model": self.model,
            "prompt": prompt,
            "system": system,
            "stream": False,
            "format": "json",
            "options": {
                "temperature": 0.1,
                "top_p": 0.9,
                "num_predict": 768,
            },
        }
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.base_url}/api/generate",
                json=payload,
            )
            response.raise_for_status()
            data = response.json()
            return data.get("response", "").strip()

    def _extract_json_block(self, text: str) -> str:
        """Extract the first JSON object from model output, ignoring pre/postamble text."""
        cleaned = text.strip()

        # Remove markdown fences if present.
        if cleaned.startswith("```"):
            cleaned = cleaned.replace("```json", "").replace("```", "").strip()

        decoder = json.JSONDecoder()
        for idx, ch in enumerate(cleaned):
            if ch != "{":
                continue
            try:
                obj, end = decoder.raw_decode(cleaned[idx:])
                if isinstance(obj, dict):
                    return cleaned[idx:idx + end]
            except json.JSONDecodeError:
                continue

        return cleaned

    def _repair_common_json_issues(self, text: str) -> str:
        """Best-effort repair for common LLM JSON mistakes."""
        repaired = text

        # Escape stray backslashes like "\m" that break JSON parsers.
        repaired = re.sub(r'\\(?!["\\/bfnrtu])', r'\\\\', repaired)

        # Remove trailing commas before closing object/array.
        repaired = re.sub(r",\s*([}\]])", r"\1", repaired)

        return repaired

    async def health_check(self) -> bool:
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                r = await client.get(f"{self.base_url}/api/tags")
                return r.status_code == 200
        except Exception:
            return False


ollama_service = OllamaService()
