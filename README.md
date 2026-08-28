---
title: B.L.A.H_Journal
app_file: app.py
sdk: gradio
sdk_version: 6.14.0
---
# B.L.A.H Journal

Gradio deployment package for Hugging Face Spaces.

## Files

- `app.py`: Gradio interface
- `RAG3.py`: retrieval and multi-agent generation logic
- `final_academic_dataset.csv`: academic reference dataset
- `published_papers.csv`: starter public archive data
- `requirements.txt`: Python dependencies for Spaces

## Hugging Face Space settings

Create a Gradio Space and add this Secret in **Settings > Variables and secrets**:

```text
HF_TOKEN=your_hugging_face_token
```

Optional variable:

```text
HF_MODEL=Qwen/Qwen2.5-72B-Instruct
```

If you choose another model, pick one available through Hugging Face Inference Providers.
