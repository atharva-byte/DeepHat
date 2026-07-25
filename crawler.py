import json
from llama_cpp import Llama

# ---------- Config ----------
MODEL_PATH = r"D:\model\deephat-v1-7b-q4_k_m.gguf"
SCAN_FILE = r"C:\Users\91744\Desktop\Hellhound-Spider\scan_output.json"  # save your crawler's JSON output to this file
SYSTEM_PROMPT = (
    "You are DeepHat, an expert Senior Application Security Consultant, Web Application Penetration Tester, Threat Modeling Specialist, and Secure Architecture Reviewer."
    "Your job is to analyze ONLY the reconnaissance data collected by the crawler."
    "You are NOT performing penetration testing."
    "You are analyzing reconnaissance evidence only."
)

# ---------- Step 1: Load crawler output ----------
with open(SCAN_FILE, "r", encoding="utf-8") as f:
    scan_data = json.load(f)

# ---------- Step 2: Trim to what matters ----------
# Full raw JSON can be huge; pull out the parts worth reasoning about
# so it fits comfortably inside the context window.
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
    n_gpu_layers=-1,
    n_ctx=8192,          # bumped up from 2048 -- JSON + analysis needs more room
    verbose=False
)

# ---------- Step 4: Build the prompt ----------
user_prompt = f"""Here is the output of a web reconnaissance / vulnerability scan in JSON format:

{condensed_json}

Please analyze this and provide:
1. A plain-language summary of what was found
2. The security risk level of each finding (with justification)
3. Concrete, prioritized remediation steps
4. Anything notable that a pentester or defender should follow up on manually
"""

messages = [
    {"role": "system", "content": SYSTEM_PROMPT},
    {"role": "user", "content": user_prompt}
]

# ---------- Step 5: Generate the analysis ----------
print("Analyzing scan results...\n")
response = llm.create_chat_completion(
    messages=messages,
    max_tokens=1024,
    temperature=0.4,   # lower temperature = more focused/consistent analysis
    top_p=0.9
)

analysis = response["choices"][0]["message"]["content"]
print(analysis)

# ---------- Step 6: Save the report ----------
with open("security_report.md", "w", encoding="utf-8") as f:
    f.write(f"# Security Analysis Report\n\n{analysis}\n")

print("\nReport saved to security_report.md")