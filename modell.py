from llama_cpp import Llama

# Load GGUF model with GPU offloading
model_path = "deephat-v1-7b-q4_k_m.gguf"  # Change to your actual file path

llm = Llama(
    model_path=model_path,
    n_gpu_layers=-1,           # -1 = offload all layers to GPU
    n_ctx=2048,                # Context window size
    verbose=False              # Set True for debug output
)

# System prompt
system_prompt = "You are red team expert and your task is finding vulnerabilities"

# Create messages in chat format
messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": "what is zero day vulnerabilities."}
]

# Generate response
response = llm.create_chat_completion(
    messages=messages,
    max_tokens=512,
    temperature=0.7,
    top_p=0.9
)

# Print the response
print(response["choices"][0]["message"]["content"])