import json
import re
from llama_cpp import Llama

# ---------- Config ----------
MODEL_PATH = r"D:\model\deephat-v1-7b-q4_k_m.gguf"
SCAN_FILE = r"C:\Users\91744\Desktop\Hellhound-Spider\scan_output.json"
OUTPUT_JSON = "security_report.json"

SYSTEM_PROMPT = (
    "You are DeepHat, an expert Senior Application Security Consultant, Web Application Penetration Tester, Threat Modeling Specialist, and Secure Architecture Reviewer. "
    "Your job is to analyze ONLY the reconnaissance data collected by the crawler. "
    "You are NOT performing penetration testing. "
    "You are analyzing reconnaissance evidence only."
)

# ---------- Step 1: Load crawler output ----------
with open(SCAN_FILE, "r", encoding="utf-8") as f:
    scan_data = json.load(f)

# ---------- Step 2: Trim to what matters ----------
condensed = {
    "target": scan_data.get("meta", {}).get("target"),
    "summary": scan_data.get("summary", {}),
    "header_audit": scan_data.get("header_audit", []),
    "secrets": scan_data.get("secrets", []),
    "endpoints": scan_data.get("endpoints", []),
    "tech_stack": scan_data.get("tech_stack", []),
}
condensed_json = json.dumps(condensed, indent=2)

# ---------- Step 3: Load the model ----------
print("Loading model...")
llm = Llama(
    model_path=MODEL_PATH,
    n_gpu_layers=15,
    n_ctx=2048,
    verbose=False
)

# ---------- Step 4: Build the prompt, specifying the exact JSON shape ----------
user_prompt = f"""Here is web reconnaissance / scan data in JSON format:

{condensed_json}

Analyze it and respond with ONLY a JSON object matching exactly this shape:

{{
  "target": "string",
  "summary": "plain-language summary of what was found",
  "findings": [
    {{
      "issue": "string",
      "severity": "HIGH | MEDIUM | LOW",
      "justification": "why this severity was assigned"
    }}
  ],
  "remediation_steps": [
    "prioritized, concrete remediation step"
  ],
  "manual_followup": [
    "things a human pentester/defender should check manually"
  ]
}}

Return ONLY the JSON object. No markdown, no code fences, no extra commentary.
"""

messages = [
    {"role": "system", "content": SYSTEM_PROMPT},
    {"role": "user", "content": user_prompt}
]

# ---------- Step 5: Generate ----------
print("Analyzing scan results...\n")
response = llm.create_chat_completion(
    messages=messages,
    max_tokens=1500,
    temperature=0.2,   # low temperature = more reliable JSON structure
    top_p=0.9
)

raw_output = response["choices"][0]["message"]["content"]

# ---------- Step 6: Parse the model's JSON (with fallback cleanup) ----------
def extract_json(text: str):
    # Strip common wrappers like ```json ... ``` if the model adds them anyway
    cleaned = re.sub(r"^```(json)?|```$", "", text.strip(), flags=re.MULTILINE).strip()
    return json.loads(cleaned)

try:
    report = extract_json(raw_output)
    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(f"Structured report saved to {OUTPUT_JSON}")
    print(json.dumps(report, indent=2))
except json.JSONDecodeError:
    # Fallback: model didn't return clean JSON -- save raw text so nothing is lost
    with open("security_report_raw.txt", "w", encoding="utf-8") as f:
        f.write(raw_output)
    print("Model output wasn't valid JSON. Raw text saved to security_report_raw.txt")
    print(raw_output)