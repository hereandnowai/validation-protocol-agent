# VPA: Validation Protocol Agent

**HERE AND NOW AI** · AI is Good

**Your AI assistant for equipment validation.** A Microsoft Copilot Studio agent, with a local companion app, for learning how AI can help with equipment qualification (DQ, IQ, OQ, PQ) in medical device manufacturing. The example company is **HERE AND NOW Medical Technology Company**, which is fictional. By [HERE AND NOW AI](https://www.hereandnowai.com).

> Classroom proof of concept. All equipment data is fictional. It is not validated software and not a product of, or endorsed by, any manufacturer or by Microsoft. Every output is a DRAFT that requires review and approval.

## What is in this repository

| Folder | Contents |
|---|---|
| [docs/](docs/) | Agent instructions, architecture, requirements, design, class guide, limitations |
| [knowledge/](knowledge/) | The documents the agent learns from |
| [skills/](skills/) | Eight skills to upload to the agent |
| [tools/](tools/) | The tools that can be connected to it |
| [vpa/](vpa/), [tests/](tests/), [scripts/](scripts/) | Local companion app and its tests |
| [examples/](examples/) | Sample protocols, traceability matrix and report made by the app |

## Build the agent in Copilot Studio

1. Create an agent named `VPA Validation Protocol Agent`.
2. Paste [docs/instructions/agent-instructions.md](docs/instructions/agent-instructions.md) into **Instructions**.
3. Remove the default **Work IQ** tool and **Search all websites** knowledge.
4. Upload the files in [knowledge/](knowledge/) and the [skills](skills/).
5. Save, then test in **Preview** with the prompts in the [class guide](docs/07-copilot-studio-configuration-guide.md).

## Run the local app

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m vpa demo        # the 13-step workflow, writes examples/
.venv/bin/python -m vpa serve       # screens at http://127.0.0.1:8765
.venv/bin/python -m pytest -q
```

The app and the agent are **not connected**. The app shows the rules and records that Dataverse and Power Automate would handle in a real deployment. It listens on your own computer only and has no sign-in.

## Status

See [DEVELOPMENT_STATUS.md](DEVELOPMENT_STATUS.md) for what works, what is only designed, and the test results.

## License

MIT, see [LICENSE](LICENSE). Microsoft, Copilot Studio, SharePoint, Dataverse and Teams are trademarks of the Microsoft group of companies. ISO standards are copyrighted by ISO and are not reproduced here.

## HERE AND NOW AI

HERE AND NOW AI helps people take AI to production. To work with us: [info@hereandnowai.com](mailto:info@hereandnowai.com) · +91 996 296 1000

[Website](https://hereandnowai.com) · [Blog](https://hereandnowai.com/blog) · [YouTube](https://youtube.com/@hereandnow_ai) · [LinkedIn](https://www.linkedin.com/company/hereandnowai/) · [Instagram](https://instagram.com/hereandnow_ai) · [X](https://x.com/hereandnowai) · [Facebook](https://www.facebook.com/hereandnowai) · [GitHub](https://github.com/hereandnowai) · [WhatsApp channel](https://whatsapp.com/channel/0029VbDZAwfJ3juzZVehEB1x)
