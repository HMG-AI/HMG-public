# HMG for Python

[Source](hmg/__init__.py) · [Runnable example](../examples/quickstart.py) · [HTTP contract](../openapi/hmg-server.yaml) · [PyPI](https://pypi.org/project/hmg-sdk/)

Use `HMGClient` to read and update decisions through an HMG HTTP endpoint. The client in this checkout requires **Python 3.11+**. Check [pyproject.toml](pyproject.toml) for the source version. The PyPI release can differ.

## Install one version

In an active virtual environment, run `python -m pip install ./sdk-python` from the repository root for this source tree. For the registry build, use `python -m pip install hmg-sdk` and check its installed version with `python -m pip show hmg-sdk`.

## Read a decision

Set `HMG_URL` to your authorized HTTP endpoint and `HMG_TENANT` to your tenant ID. Substitute your workspace, repository and branch for the demo values.

```python
import os
from hmg import HMGClient, MemoryContext, ScopeRef

client = HMGClient(base_url=os.environ["HMG_URL"])
scope = ScopeRef.coding_agent(os.environ["HMG_TENANT"], "demo", "reports", "feature/export")
result = client.recall(
    query="How should we export reports?",
    context=MemoryContext(scope=scope),
)
if result.error:
    raise RuntimeError(result.error)
for atom in result.atoms:
    print(atom.id, atom.text)
```

## Choose a method

| Intent | Python client |
| --- | --- |
| Save and retrieve | `memorize` · `recall` · `recall_view` |
| Update and inspect | `correct` · `govern` · `history` |
| Inspect the store | `stats` · `graph_export` |

[Run a write and correction in a disposable store](../examples/README.md#python). For cross-session handoffs, use the [MCP walkthrough](../examples/continuity.md).

[Apache-2.0](../LICENSE)
