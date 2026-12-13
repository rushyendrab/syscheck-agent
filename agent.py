import json, subprocess, urllib.request
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "syscheck" / "syscheck.sh"
TOOLS = [{"type": "function", "function": {
    "name": "syscheck",
    "description": "Get this computer's disk, memory, uptime and top processes",
    "parameters": {"type": "object", "properties": {}}}}]

def chat(messages):
    body = json.dumps({"model": "llama3.2", "messages": messages,
                       "tools": TOOLS, "stream": False}).encode()
    with urllib.request.urlopen("http://localhost:11434/api/chat", body) as r:
        return json.load(r)["message"]

messages = [{"role": "system", "content": "Answer in short, simple English. Use only numbers from the tool result."}]
while (question := input("\nYou (or 'exit'): ")) != "exit":
    messages.append({"role": "user", "content": question})
    reply = chat(messages)
    messages.append(reply)
    if reply.get("tool_calls"):
        for call in reply["tool_calls"]:
            name = call["function"]["name"]
            if name == "syscheck":
                print("[running syscheck]")
                result = subprocess.run(["bash", str(SCRIPT)],
                                        capture_output=True, text=True).stdout
            else:
                result = "Unknown tool"
            messages.append({"role": "tool", "tool_name": name, "content": result})
        reply = chat(messages)
        messages.append(reply)
    print("Agent:", reply["content"])
