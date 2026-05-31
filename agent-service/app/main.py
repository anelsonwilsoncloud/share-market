# ── SSL / corporate-proxy bypass (MUST be before any network-related imports) ─
import os, ssl
ssl._create_default_https_context = ssl._create_unverified_context
os.environ["CURL_CA_BUNDLE"]     = ""
os.environ["REQUESTS_CA_BUNDLE"] = ""
os.environ["SSL_CERT_FILE"]      = ""
os.environ["PYTHONHTTPSVERIFY"]  = "0"

import httpx
import litellm

litellm.ssl_verify = False
# Do NOT follow redirects: Zscaler returns 307 to a block page; following it
# gives litellm raw HTML instead of an OpenAI object → 'str has no model_dump'.
# A clean 307/APIError is caught by the fallback in analysis_crew.py.
litellm.client_session  = httpx.Client(verify=False,  follow_redirects=False)
litellm.aclient_session = httpx.AsyncClient(verify=False, follow_redirects=False)
# ─────────────────────────────────────────────────────────────────────────────

import logging
import ssl
import os

# ── SSL fix: disable verification for corporate/proxy environments ────────────
# Must be done BEFORE any library that uses httpx/openai is imported.
ssl._create_default_https_context = ssl._create_unverified_context
os.environ["CURL_CA_BUNDLE"] = ""
os.environ["REQUESTS_CA_BUNDLE"] = ""
os.environ["SSL_CERT_FILE"] = ""
os.environ["PYTHONHTTPSVERIFY"] = "0"

import httpx

# litellm._get_openai_client() always calls:
#   OpenAI(http_client=litellm.client_session, ...)
#   AsyncOpenAI(http_client=litellm.aclient_session, ...)
# Setting these to pre-built no-verify httpx clients means every OpenAI call
# that litellm makes will skip SSL certificate verification — the correct,
# targeted fix for a corporate SSL-inspection proxy.
import litellm

litellm.ssl_verify = False
litellm.client_session = httpx.Client(verify=False, follow_redirects=True)
litellm.aclient_session = httpx.AsyncClient(verify=False, follow_redirects=True)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers.analysis import router as analysis_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
)

app = FastAPI(
    title="Share Market Agent Service",
    description="CrewAI multi-agent service for stock analysis (BUY/SELL/HOLD recommendations)",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(analysis_router)


@app.get("/health")
def health():
    return {"status": "UP"}
