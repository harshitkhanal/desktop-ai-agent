import json
import inspect
from tools import ToolError,read_file_helper
from dispatcher import TOOLS
from sys_prompt import SYSTEM_PROMPT
from parsing import extract_json

class BadCall(Exception):
    pass

def run_tool(call):
    
    if "tool" not in call or  "args" not in call: 
        raise  BadCall('Error Calling a tool requires a json with two keys tool and args. Kindly follow this format : {"tool":<toolname> , "args":{"<argname1>":value , "<argname2>":value}}')
    
    if call["tool"] not in TOOLS.keys(): 
        raise BadCall(f"Error No tool '{call['tool']}' found. Tools available: " + ",".join(TOOLS.keys()))
    
    try:
        s = inspect.signature(TOOLS[call["tool"]]) 
        s.bind(**call["args"])
    except TypeError as e : 
        raise BadCall("Error with your response:  " + str(e) + f". The tool '{call['tool']}' has arguments: {s}")
    tool_rtn = TOOLS[call["tool"]](**call["args"])
    if call["tool"] == "read_file":
        return read_file_helper(tool_rtn) ,tool_rtn["next_start"]
    else:
        return str(tool_rtn),None

class Agent:

    def __init__(self,model,max_steps=7):
        self.model = model
        self.max_steps = max_steps
        self.messages = [{"role":"system","content":SYSTEM_PROMPT}]

    def run(self,question):
        self.messages.append({"role":"user","content":question})
        prev = None 

        for step in range(self.max_steps):
            reply= self.model.ask(self.messages)
            print(reply)
            parsed = extract_json(reply)
            if parsed is None: 
                self.messages.append({"role":"user","content":"Your reply had no valid JSON object. Kindly reply again with a valid format"})
                continue
            
            self.messages.append({"role":"assistant","content":json.dumps(parsed,ensure_ascii=False)})
            if parsed == prev:
                self.messages.append({"role":"user","content":"You have already called this tool. Dont run the tool again ,instead try something different or give a final answer from the information you have collected or just say you couldnt"})
                continue 

            
            prev = parsed
            
            if "final" in parsed: 
                return parsed["final"]
            print(f"Calling {parsed["tool"]} tool...\n")
            
            
            try:
                tool_msg,next_start = run_tool(parsed)
                if parsed["tool"] =="read_file":
                    if next_start is not None:
                        tool_msg += (
                            f"\n\n[Note: File reading was truncated. "
                            f"To read the next chunk, call 'read_file' again with "
                            f"'path': '{parsed['args']['path']}' and 'start': {next_start}.]"
                        )
                    else: 
                        tool_msg += "\n[STATUS: Reached the end of the file.]"
                self.messages.append({"role":"user","content":tool_msg})
            except BadCall as e : 
                print(str(e))
                self.messages.append({"role":"user","content":str(e)})
            except ToolError as e : 
                print(str(e))
                self.messages.append({"role":"user","content":str(e)})
        return f"No final answer was recieved from the model. Used Steps: {self.max_steps}"
    
    def reset(self):
        self.messages = [
            {"role":"system","content":SYSTEM_PROMPT}
        ]





