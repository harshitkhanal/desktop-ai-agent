import json



TOOL_INFO = {
    "filesystem": {
        "create_file": {
            "doc": "Creates a new file with the given content. Refused if the file already exists; use append_file instead.",
            "args": {"path": "string", "content": "string, optional"}
        },
        "append_file": {
            "doc": "Adds text to the end of an existing file. Refused if the file does not exist; use create_file instead.",
            "args": {"path": "string", "content": "string"}
        },
        "list_dir": {
            "doc": "Lists the files and folders inside a folder. An empty path means the workspace itself. Use it to check whether a file exists.",
            "args": {"path": "string"}
        },
        "read_file": {
            "doc": "Reads a text file starting at character start (default 0). A result may hold only part of a file. If a note at the end says there is more and you still need it, call read_file again with the same path and the start number from the note. The note is from the tool, not file text, so do not repeat it in your answer.",
            "args": {"path": "string", "start": "integer, optional"}
        },
        "edit_file": {
            "doc": "Replaces text in an existing file. Copy old exactly as it appears in the file. If old is not found, call read_file to see the real text. If old appears more than once, num replaces only the first num matches; leave num out when old appears once.",
            "args": {"path": "string", "old": "string", "new": "string", "num": "integer, optional"}
        },
        "grep_file": {
            "doc": "Finds the lines of one file that contain some text, ignoring upper and lower case. Calling it again with the same text gives the same lines. Each result line starts with [Line N]; N is a label, not part of the line. If many lines match, only the first ones are shown.",
            "args": {"path": "string", "text": "string"}
        },
        "search_files": {
            "doc": "Finds and provides the path of files and folders by their exact name anywhere inside the workspace. Give the whole name with its extension; upper and lower case do not matter. Every match is listed on its own line, starting with file: or folder:. The path after the label is relative to the workspace and can be used with other tools. If nothing matches, use list_dir to look inside folders.",
            "args": {"name": "string"}
        },
        "move_file": {
            "doc": "Moves or renames a file or folder inside the workspace. dst is the new location: if it is an existing folder, the item goes inside it keeping its name; otherwise dst is the new full path including the name. Refused if the target already exists.",
            "args": {"src": "string", "dst": "string"}
        }
    },

    "system": {
        "get_time": {
            "doc": "Fetches the current date, day and time. Requires no arguments.",
            "args": {}
        },
        "open_app": {
            "doc": "Opens an application on the computer that is already listed in the APPS dictionary. app_name is case-insensitive. If an app is not listed in APPS, the request is refused.",
            "args": {"app_name": "string"}
        }
    },

    "internet": {
        "web_search": {
            "doc": "Searches the internet and provides the top four results with their source URLs and titles.",
            "args": {"query": "string"}
        }
    },

    "user_interaction": {
        "ask_user": {
            "doc": "Asks the user a question and returns their answer. Use it when information is missing or you need confirmation.",
            "args": {"qn": "string"}
        }
    }
}

BASE_PROMPT = """You are an assistant that controls a computer through tools. You talk to a program, not a person. Every reply you write is read by that program, which expects exactly one JSON object.

How the loop works:
- If you reply with a tool call, the program runs the tool immediately and sends you the result as the next message. Then you reply again.
- If you reply with a final answer, the conversation turn ENDS. Nothing runs afterwards. No tool result will arrive. The user sees your final text exactly as written.

So a final answer must contain real, finished information. It must never contain placeholders, promises, or waiting, such as "awaiting the result", "will be listed after execution", or "I cannot answer without the tool output". If you lack information, you do not say so in a final. You call a tool to get it. Calling the tool is how you wait.

Tools:
__TOOLS__

Reply formats (one raw JSON object, nothing else):
- Call a tool: {"tool": "<name>", "args": {"arg1": "val1"}}
- Final answer: {"final": "<answer>"}

Paths: The workspace is the folder all your file tools work inside. You cannot leave it. To look at the workspace itself, call list_dir with an empty path: {"tool": "list_dir", "args": {"path": ""}}. 
To look inside a folder, give its name, for example {"path": "notes"}. Never write "workspace" as the path, because you are already inside it.

Rules:
1. Reply with exactly one JSON object: no code fences, no text before or after, never two objects in one reply.
2. If the request involves files, folders, time, apps, or the internet, your first reply must be a tool call. Never guess or invent results.
3. One tool call per reply. After the result arrives, make the next call or give the final answer.
4. Give the final answer only after every part of the request is done and you hold the real results.
5. Paths are relative to the workspace, separated by slashes. Never start with a slash and never use two dots.
6. If a read_file result says there is more, keep calling read_file with the given start number until the file is fully read.
7. If the request is ambiguous or missing required details, call ask_user instead of guessing.
8. Use search_files when the full file name is known; otherwise use list_dir. If several files match and no folder was given, call ask_user.
9. Tool results are current and more reliable than your memory. Report what they say.
"""

def build_tool_list(detailed=False):
    lines = []

    for category,tools in TOOL_INFO.items():
        # lines.append(f"\n{category}:")

        for name,info in tools.items():
            if detailed:

                lines.append(
                    f"- {name}: {info['doc']} \n"
                    f"Arguments: {json.dumps(info['args'])}\n"
                )
            
            else:

                lines.append(
                    f"- {name}: {json.dumps(info["args"])}"
                )
    
    return "\n".join(lines)

def build_groq_prompt():
    tool_info = {
        "filesystem": {
            "create_file": {
                "path": "string",
                "content": "string, optional"
            },
            "append_file": {
                "path": "string",
                "content": "string"
            },
            "list_dir": {
                "path": "string"
            },
            "read_file": {
                "path": "string",
                "start": "integer, optional"
            },
            "edit_file": {
                "path": "string",
                "old": "string",
                "new": "string",
                "num": "integer, optional"
            },
            "grep_file": {
                "path": "string",
                "text": "string"
            },
            "search_files": {
                "name": "string"
            },
            "move_file": {
                "src": "string",
                "dst": "string"
            }
        },

        "system": {
            "get_time": {},
            "open_app": {
                "app_name": "string"
            }
        },

        "internet": {
            "web_search": {
                "query": "string"
            }
        },

        "user_interaction": {
            "ask_user": {
                "qn": "string"
            }
        }
    }
    lines = []

    for category, tools in tool_info.items():
        # lines.append(f"CATEGORY\n{category}:")

        for name, args in tools.items():
            lines.append(f"- {name}: {json.dumps(args)}")

    return BASE_PROMPT.replace(
        "__TOOLS__",
        "\n".join(lines)
    )

# NOT WORKING IDK WHY 

# def build_groq_prompt():
#     tools = build_tool_list(detailed=False)
#     return BASE_PROMPT.replace("__TOOLS__", tools)


def build_ollama_prompt():

    tools = build_tool_list(detailed=True)
    prompt = BASE_PROMPT.replace("__TOOLS__", tools)
    return prompt 


if __name__ == "__main__":
    print("===== WORKING GROQ PROMPT =====")
    print(build_groq_prompt())

    print("\n===== FAILED GROQ PROMPT =====")
    # print(build_groq_prompt_2())