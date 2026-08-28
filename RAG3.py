import pandas as pd
import os
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from huggingface_hub import InferenceClient


class AbsurdPaperGenerator:
    """
    Absurd paper generator with:
    - Robust CSV path loading (relative to this file)
    - Simple TF-IDF retrieval
    - 3-agent style prompting
    """

    def __init__(self, model_name: str | None = None):
        print("🤖 Initializing Multi-Agent System via Hugging Face Inference API...")

        # ---- LLM ----
        self.model_name = model_name or os.getenv("HF_MODEL", "Qwen/Qwen2.5-72B-Instruct")
        self.client = None
        try:
            self.client = InferenceClient(
                model=self.model_name,
                token=os.getenv("HF_TOKEN")
            )
            print(f"✅ Hugging Face Inference Client Ready: {self.model_name}")
        except Exception as e:
            print(f"❌ Hugging Face client setup failed: {e}")
            print("   -> Add HF_TOKEN as a Hugging Face Space Secret if generation fails.")

        # ---- Knowledge Base (robust path) ----
        self.knowledge_base = pd.DataFrame(columns=["domain", "abstract"])

        base_dir = Path(__file__).resolve().parent
        csv_path = base_dir / "final_academic_dataset.csv"

        try:
            df = pd.read_csv(csv_path)

            # normalize columns
            df.columns = [c.strip() for c in df.columns]

            # handle Domain/Abstract naming
            if "domain" not in df.columns and "Domain" in df.columns:
                df.rename(columns={"Domain": "domain"}, inplace=True)
            if "abstract" not in df.columns and "Abstract" in df.columns:
                df.rename(columns={"Abstract": "abstract"}, inplace=True)

            if "domain" not in df.columns or "abstract" not in df.columns:
                raise ValueError(f"CSV must contain 'domain' and 'abstract'. Current columns: {list(df.columns)}")

            df["domain"] = df["domain"].astype(str)
            df["abstract"] = df["abstract"].astype(str)

            self.knowledge_base = df
            print(f"✅ Academic Knowledge Base Loaded: {csv_path} ({len(df)} rows)")
        except Exception as e:
            print(f"❌ Data file missing or unreadable: {csv_path}")
            print(f"   -> Error: {e}")
            # keep empty df to avoid AttributeError

    def retrieve_reference(self, user_input: str, domain: str):
        """TF-IDF retrieve one most similar abstract row."""
        if self.knowledge_base is None or self.knowledge_base.empty:
            return {"abstract": ""}

        kb = self.knowledge_base

        # filter by domain
        domain_data = kb[kb["domain"].str.contains(domain, case=False, na=False)].copy()
        if domain_data.empty:
            domain_data = kb.copy()

        vectorizer = TfidfVectorizer()
        corpus = domain_data["abstract"].tolist() + [str(user_input)]
        tfidf_matrix = vectorizer.fit_transform(corpus)
        sims = cosine_similarity(tfidf_matrix[-1], tfidf_matrix[:-1])

        best_idx = int(sims.argmax())
        row = domain_data.iloc[best_idx]
        return row

    def generate(self, user_input: str, domain: str):
        if self.client is None:
            return None, None

        ref = self.retrieve_reference(user_input, domain)
        ref_abs = ref["abstract"] if isinstance(ref, pd.Series) else ref.get("abstract", "")

        domain_rules = {
            "Applied Physics": "Invent a fake quantum formula and claim the event disrupted the local space-time continuum.",
            "Medical Science": "Invent a fake clinical syndrome and cite a fabricated double-blind trial.",
            "Computer Science": "Invent a fake algorithm with Big-O notation and complain about memory leaks.",
            "Behavioral Economics": "Invent a fake cognitive bias and claim it crashed a micro-economy.",
            "Sociology": "Invent a fake class struggle theory and blame structural neo-capitalist oppression."
        }
        special_rule = domain_rules.get(domain, "Invent a fabricated mathematical variable.")

        # --- Agent 1: Researcher ---
        researcher_prompt = f"""
You are a highly-funded, utterly deranged Researcher.
Treat this trivial event: "{user_input}" as a ground-breaking anomaly in {domain}.

Reference Vocabulary (from real abstract): {ref_abs}

CRITICAL RULES:
1) Over-engineered methodology using absurd equipment tailored to "{user_input}".
2) Invent ridiculous, highly specific metrics unique to "{user_input}".
3) Deadpan serious academic tone.

Output format:
DRAFT TITLE: ...
DRAFT ABSTRACT: ...
"""
        draft = self._invoke(researcher_prompt)

        # --- Agent 2: Reviewer ---
        reviewer_prompt = f"""
You are a notoriously strict OpenReview-style reviewer.
Brutally critique the draft.

--- DRAFT ---
{draft}

Output format:
REVIEW RATING: ...
CONFIDENCE: ...
CRITIQUE POINTS: ...
"""
        review = self._invoke(reviewer_prompt)

        # --- Agent 3: Editor-in-Chief ---
        editor_prompt = f"""
You are the Editor-in-Chief of B.L.A.H Journal. Publish maximum academic nonsense.

Original event: {user_input}
Researcher draft: {draft}
Reviewer feedback: {review}

MANDATORY TITLE FORMAT:
[Extremely Complex Academic Jargon] : A Phenomenological Study of "{user_input}"

Rules:
- Insert fake statistical significance (e.g., p < 0.0000001).
- Domain-specific requirement: {special_rule}
- Apocalyptic conclusion: paradigms must shift immediately.

Start with "TITLE:" and then "ABSTRACT:" only. English only.
"""
        final_content = self._invoke(editor_prompt)
        return self.parse_output(final_content)

    def _invoke(self, prompt: str) -> str:
        try:
            response = self.client.chat_completion(
                messages=[{"role": "user", "content": prompt}],
                max_tokens=850,
                temperature=0.85,
            )
            message = response.choices[0].message
            return message["content"] if isinstance(message, dict) else message.content
        except Exception as chat_error:
            print(f"⚠️ Chat completion failed, trying text generation: {chat_error}")
            try:
                return self.client.text_generation(
                    prompt,
                    max_new_tokens=850,
                    temperature=0.85,
                    return_full_text=False,
                )
            except Exception as text_error:
                print(f"❌ Hugging Face generation failed: {text_error}")
                return ""

    def parse_output(self, content: str):
        clean = content.replace("**", "")
        upper = clean.upper()

        if "ABSTRACT" in upper:
            abstract_index = upper.find("ABSTRACT")
            abstract_part = clean[abstract_index:]
            abstract_part = (
                abstract_part.replace("ABSTRACT:", "")
                .replace("Abstract:", "")
                .replace("ABSTRACT", "")
                .strip()
            )

            title_part = clean[:abstract_index]
            up_title = title_part.upper()

            if "TITLE:" in up_title:
                title_start = up_title.find("TITLE:") + 6
                title = title_part[title_start:].strip().strip('"').strip("'")
            else:
                title = title_part.replace("TITLE:", "").replace("Title:", "").replace("TITLE", "").strip()

            return title, abstract_part

        return "⚠️ Parse failed (raw output below)", conten
