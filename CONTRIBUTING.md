# Contributing to Doge

Doge v5 is the active line. Start with the [v5 developer guide](doge-v5/README.md), [plugin architecture](doge-v5/PLUGIN_ARCHITECTURE.md), and [capability registry](doge-v5/plugins/doge_shared/resources/capability_registry.json).

- **New or changed commands:** update the handler and registry together. Use the [help generator](doge-v5/tools/generate_help_docs.py) to keep the public command reference aligned.
- **New tools:** reuse the existing service or command handler, and respect the target group's module settings.
- **Bug reports:** include the Doge and AstrBot versions, QQ transport, a minimal command or message, the expected result, and the observed result. Remove credentials and unrelated private conversation content.
- **Pull requests:** describe the visible behavior and include a focused regression test where possible. Keep v2–v4 migrations separate from normal v5 changes.

Run the relevant checks with your AstrBot environment's Python interpreter:

```bash
python -m unittest discover -s doge-v5/tests -p 'test_*.py'
git diff --check
```

[Open an issue](https://github.com/ChouYuanjue/doge-repo/issues/new) · [English README](README.md) · [中文 README](README.zh-CN.md)
