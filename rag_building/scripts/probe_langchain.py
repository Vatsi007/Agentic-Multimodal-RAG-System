import pkgutil
import importlib
import inspect
import sys

symbols = []
for finder, name, ispkg in pkgutil.walk_packages(importlib.import_module('langchain').__path__, prefix='langchain.'):
    try:
        m = importlib.import_module(name)
    except Exception:
        continue
    for n, obj in inspect.getmembers(m):
        if n == 'HypotheticalDocumentRetriever':
            print(name, n, obj)
            symbols.append((name, n))

# Also check common modules
candidates = ['langchain.retrievers', 'langchain.retrievers.hypothetical', 'langchain.chains', 'langchain.schema', 'langchain.vectorstores']
for c in candidates:
    try:
        m = importlib.import_module(c)
        if hasattr(m, 'HypotheticalDocumentRetriever'):
            print('found in', c)
    except Exception:
        pass

# Check ChatOpenAI
try:
    from langchain.chat_models import ChatOpenAI
    print('ChatOpenAI in langchain.chat_models')
except Exception as e:
    print('ChatOpenAI not in langchain.chat_models:', e)

try:
    import langchain_openai
    print('langchain_openai present')
except Exception as e:
    print('langchain_openai not found:', e)

print('done')
