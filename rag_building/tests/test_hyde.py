import importlib
import types

import retriever.hyde as hyde


def test_build_hyde_fallback_returns_retriever():
    dummy = object()
    # Ensure HypotheticalDocumentRetriever is None for fallback
    monkey = getattr(hyde, 'HypotheticalDocumentRetriever')
    try:
        hyde.HypotheticalDocumentRetriever = None
        assert hyde.build_hyde(dummy) is dummy
    finally:
        hyde.HypotheticalDocumentRetriever = monkey


class DummyHDR:
    @classmethod
    def from_llm(cls, llm, retriever):
        return {
            'llm': llm,
            'retriever': retriever,
            'wrapped': True,
        }


def test_build_hyde_uses_hypothetical_retriever(monkeypatch):
    dummy = object()
    monkeypatch.setattr(hyde, 'HypotheticalDocumentRetriever', DummyHDR)
    result = hyde.build_hyde(dummy)
    assert isinstance(result, dict)
    assert result['wrapped'] is True
    assert result['retriever'] is dummy
