"""Cliente mínimo para a API oficial do MyAnimeList (v2).

Para dados públicos de anime basta o Client ID, enviado no header
X-MAL-CLIENT-ID. A chave é lida da variável de ambiente MAL_CLIENT_ID
(nunca coloque a chave no código nem no repositório).

O limite de requisições da API não é documentado; usamos 1 requisição por
segundo por padrão e, em 429/5xx/erro de rede, backoff exponencial.
"""
import logging
import os
import time

import requests

BASE_URL = "https://api.myanimelist.net/v2"
log = logging.getLogger("mal")


class MalError(Exception):
    """Falha definitiva numa requisição (404, 400, 403 ou tentativas esgotadas)."""

    def __init__(self, status, url, body=""):
        super().__init__(f"HTTP {status} em {url}: {str(body)[:200]}")
        self.status = status
        self.url = url


class MalClient:
    def __init__(self, client_id=None, min_interval=1.0, max_retries=6,
                 timeout=30, session=None):
        self.client_id = client_id or os.environ.get("MAL_CLIENT_ID")
        if not self.client_id:
            raise SystemExit("Defina a variável de ambiente MAL_CLIENT_ID.")
        self.min_interval = min_interval
        self.max_retries = max_retries
        self.timeout = timeout
        self.session = session or requests.Session()
        self.session.headers.update({
            "X-MAL-CLIENT-ID": self.client_id,
            "User-Agent": "UFV-CCF427-rede-de-franquias/2.0 (projeto academico)",
        })
        self._last = 0.0
        self.n_requests = 0

    def _throttle(self):
        dt = time.monotonic() - self._last
        if dt < self.min_interval:
            time.sleep(self.min_interval - dt)
        self._last = time.monotonic()

    def get(self, path, params=None):
        """GET em BASE_URL + path. Devolve o JSON ou levanta MalError."""
        url = BASE_URL + path
        status, body = None, ""
        for attempt in range(self.max_retries + 1):
            self._throttle()
            self.n_requests += 1
            retry_after = None
            try:
                r = self.session.get(url, params=params, timeout=self.timeout)
            except requests.RequestException as e:
                status, body = None, repr(e)
            else:
                if r.status_code == 200:
                    return r.json()
                status, body = r.status_code, r.text
                if status in (400, 401, 403, 404):  # repetir não resolve
                    raise MalError(status, url, body)
                retry_after = r.headers.get("Retry-After")

            if attempt == self.max_retries:
                break
            wait = min(2 ** attempt * 2, 120)
            if retry_after and str(retry_after).isdigit():
                wait = max(wait, int(retry_after))
            log.warning("falha (%s) em %s; tentativa %d/%d, aguardando %ds",
                        status, url, attempt + 1, self.max_retries, wait)
            time.sleep(wait)
        raise MalError(status, url, body)
