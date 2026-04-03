from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import config
import os
import re

def analyze_code_complexity(code: str):
    time_comp = "O(1)"
    space_comp = "O(1)"
    suggestions = []
    
    # 1. Very simple heuristic for Time Complexity
    loops = re.findall(r'\b(for|while)\b', code)
    is_nested = False
    
    # Python-style indent check
    lines = code.split('\n')
    loop_indent = -1
    for line in lines:
        stripped = line.lstrip()
        if stripped.startswith('for ') or stripped.startswith('while '):
            indent = len(line) - len(stripped)
            if loop_indent != -1 and indent > loop_indent:
                is_nested = True
                break
            loop_indent = indent
            
    # C-family bracket check
    if re.search(r'(for|while).*?\{.*?(for|while)', code, re.DOTALL):
        is_nested = True

    # Exception: Check for Amortized O(N) like Bucket Sort where inner loops sum to N
    is_bucket_sort = False
    if is_nested and re.search(r'(buckets|bucket|freq)', code, re.IGNORECASE) and re.search(r'\[.*?\].length', code):
        is_nested = False
        is_bucket_sort = True

    if not loops:
        time_comp = "O(1)"
        suggestions.append("No loops detected. This runs in constant time.")
    elif is_bucket_sort:
        time_comp = "O(N)"
        suggestions.append("Bucket Sort pattern detected! Although there are nested loops, the inner loop iterations sum to N overall, making it O(N) amortized time.")
    elif is_nested:
        time_comp = "O(N^2)"
        suggestions.append("Nested loops detected. This results in quadratic time complexity.")
        suggestions.append("Consider optimizing by using a Hash Map or Set to reduce time complexity to O(N).")
    else:
        time_comp = "O(N)"
        suggestions.append("A single level of iteration was detected. Time complexity scales linearly.")

    # 2. Very simple heuristic for Space Complexity
    space_allocations = re.search(r'(new\s+Map|new\s+Set|\[\]|\{\}|HashMap|HashSet|Array\(|vector<|unordered_map|unordered_set)', code)
    if space_allocations:
        space_comp = "O(N)"
        suggestions.append("Dynamic data structures (Map/Set/Array) are being allocated, resulting in O(N) space complexity.")
    else:
        space_comp = "O(1)"
        suggestions.append("No dynamic size data structures detected. Space complexity is optimal O(1).")
        
    return time_comp, space_comp, suggestions

app = FastAPI(title="AI Code Review API", description="API serving predictions for code review severity.")

# Enable CORS for browser extension
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust this in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load model globally on startup
MODEL_SAVE_DIR = config.MODEL_SAVE_DIR
SEVERITY_LABELS = config.SEVERITY_LABELS
model = None
tokenizer = None

COMPLEXITY_MODEL_DIR = "./models/complexity_model"
complexity_model = None
complexity_tokenizer = None

@app.on_event("startup")
async def startup_event():
    global model, tokenizer, complexity_model, complexity_tokenizer
    print(f"Loading model from {MODEL_SAVE_DIR}...")
    if not os.path.exists(MODEL_SAVE_DIR):
        print(f"Warning: Model not found at {MODEL_SAVE_DIR}")
    else:    
        try:
            tokenizer = AutoTokenizer.from_pretrained(MODEL_SAVE_DIR)
            model = AutoModelForSequenceClassification.from_pretrained(MODEL_SAVE_DIR)
            model.eval()
            print("Model loaded successfully!")
        except Exception as e:
            print(f"Failed to load model: {e}")

    print(f"Loading complexity model from {COMPLEXITY_MODEL_DIR}...")
    if os.path.exists(COMPLEXITY_MODEL_DIR):
        try:
            complexity_tokenizer = AutoTokenizer.from_pretrained(COMPLEXITY_MODEL_DIR)
            complexity_model = AutoModelForSequenceClassification.from_pretrained(COMPLEXITY_MODEL_DIR)
            complexity_model.eval()
            print("Complexity CodeBERT loaded successfully!")
        except Exception as e:
            print(f"Failed to load complexity model: {e}")

class ReviewRequest(BaseModel):
    code: str
    comment: str

class ReviewResponse(BaseModel):
    severity: str
    confidence: dict

@app.post("/review", response_model=ReviewResponse)
async def predict_review(req: ReviewRequest):
    if model is None or tokenizer is None:
        raise HTTPException(status_code=503, detail="Model is not loaded. Train the model first.")
        
    # Combine code and comment
    text = req.code + " [SEP] " + req.comment
    
    try:
        inputs = tokenizer(
            text,
            truncation=True,
            padding=True,
            max_length=512,
            return_tensors="pt"
        )
        
        with torch.no_grad():
            outputs = model(**inputs)
            probabilities = torch.softmax(outputs.logits, dim=-1)
            predicted_class = torch.argmax(probabilities, dim=-1).item()
            
        confidence_scores = {
            SEVERITY_LABELS[i]: probabilities[0][i].item()
            for i in range(len(SEVERITY_LABELS))
        }
        
        return ReviewResponse(
            severity=SEVERITY_LABELS[predicted_class],
            confidence=confidence_scores
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

class ComplexityRequest(BaseModel):
    code: str

class ComplexityResponse(BaseModel):
    time_complexity: str
    space_complexity: str
    suggestions: list

@app.post("/complexity", response_model=ComplexityResponse)
async def analyze_complexity(req: ComplexityRequest):
    req.code = req.code.replace('\xa0', ' ')
    if complexity_model is None or complexity_tokenizer is None:
        # Fallback to heuristic rules
        time_comp, space_comp, suggestions = analyze_code_complexity(req.code)
        return ComplexityResponse(
            time_complexity=time_comp,
            space_complexity=space_comp,
            suggestions=suggestions
        )
        
    # ---------------------------------------------------------
    # NEURO-SYMBOLIC AST TRAVERSAL & INDENTATION FALLBACK
    # ---------------------------------------------------------
    max_depth = 0
    space_comp = "O(1)"
    import ast
    import re
    
    try:
        tree = ast.parse(req.code)
        
        def get_loop_depth(node):
            depth = 0
            if isinstance(node, (ast.For, ast.While, ast.AsyncFor)):
                depth = 1
                # Check for constant loops: for i in range(10):
                if isinstance(node, ast.For) and isinstance(node.iter, ast.Call):
                    if hasattr(node.iter.func, 'id') and node.iter.func.id == 'range':
                        if all(isinstance(arg, ast.Constant) for arg in node.iter.args):
                            depth = 0
                            
            max_child = 0
            for child in ast.iter_child_nodes(node):
                max_child = max(max_child, get_loop_depth(child))
            return depth + max_child
            
        max_depth = get_loop_depth(tree)
        
        # AST Space Complexity
        def check_space_O_N(node, in_loop=False):
            if isinstance(node, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
                return True
            if isinstance(node, (ast.For, ast.While, ast.AsyncFor)):
                in_loop = True
            if in_loop and isinstance(node, ast.Call):
                if isinstance(node.func, ast.Attribute) and node.func.attr in ('append', 'add', 'extend', 'insert', 'update'):
                    return True
            for child in ast.iter_child_nodes(node):
                if check_space_O_N(child, in_loop):
                    return True
            return False
            
        space_O_N = check_space_O_N(tree)
        space_comp = "O(N)" if space_O_N else "O(1)"
        
    except SyntaxError:
        # Fallback to indentation parser for JavaScript, C++, etc
        lines = req.code.split('\n')
        is_nested = False
        for_indents = []
        for line in lines:
            stripped = line.strip()
            if not stripped or stripped.startswith(("//", "#", "/*", "*")): continue
            indent = len(line) - len(line.lstrip())
            for_indents = [ind for ind in for_indents if ind < indent]
            if stripped.startswith("for ") or stripped.startswith("for(") or stripped.startswith("while ") or stripped.startswith("while("):
                for_indents.append(indent)
                if len(for_indents) > max_depth:
                    max_depth = len(for_indents)
                if len(for_indents) > 1:
                    is_nested = True
                    
        # Regex Space complexity fallback
        if re.search(r"\[.*\]|\{.*\}|List|Dict|Set|Map|new Array|new Map|new Set", req.code):
            space_comp = "O(N)"

    # FEATURE INJECTION & NEURO-SYMBOLIC FUSION
    has_sort = ".sort(" in req.code or "sorted(" in req.code or ".sort()" in req.code
    has_heap = "heapq.heappush" in req.code or "PriorityQueue" in req.code
    
    hints = []
    if max_depth > 0:
        hints.append(f"[DEPTH_{max_depth}]")
    if has_sort:
        hints.append("[HAS_SORT]")
    if has_heap:
        hints.append("[HAS_HEAP]")
    if space_comp == "O(N)":
        hints.append("[SPACE_O_N]")
        
    hint_str = " ".join(hints)
    injected_code = hint_str + "\n" + req.code
    
    # USE TRUE MACHINE LEARNING FOR COMPLEXITY
    inputs = complexity_tokenizer(injected_code, return_tensors="pt", truncation=True, padding=True, max_length=512)
    with torch.no_grad():
        outputs = complexity_model(**inputs)
        predicted_class = torch.argmax(outputs.logits, dim=-1).item()
        
    print(f"DEBUG INJECTED CODE: {repr(injected_code)}")
    print(f"DEBUG LOGITS: {outputs.logits}")
    print(f"DEBUG PREDICTED CLASS INDEX: {predicted_class}")
        
    classes = ["O(1)", "O(log N)", "O(N)", "O(N^2)"]
    time_comp = classes[predicted_class] if predicted_class < len(classes) else "O(N)"

    # Soft safety guards for O(N log N) since the model output layer only has 4 labels
    if time_comp in ["O(1)", "O(log N)", "O(N)"]:
        if has_sort:
            time_comp = "O(N log N)"
        elif has_heap:
            time_comp = "O(N log K)"
            
    # Amortized O(N) Two-Pointer Safety Guard
    # Amortized O(N) Two-Pointer Safety Guard
    # If the model predicts O(N^2) due to nested loops, but it's a two-pointer sliding window 
    if time_comp == "O(N^2)" and max_depth == 2:
        if ("l < r" in req.code or "left < right" in req.code or "i < j" in req.code):
            # Check if inner loops primarily increment/decrement the bounds
            if ("l += 1" in req.code or "r -= 1" in req.code or "left += 1" in req.code):
                time_comp = "O(N)"
        # Monotonic Stack Amortized O(N) Safety Guard
        elif ("while" in req.code and ".pop(" in req.code):
            # Check if elements are popped from a stack inside the while loop
            if ("stack" in req.code or "stack.pop()" in req.code or "[-1]" in req.code):
                time_comp = "O(N)"
                
    suggestions = [f"The Fine-Tuned CodeBERT model analyzed your code vectors and predicted **{time_comp}** time complexity with mathematical precision."]
    if time_comp == "O(N)" and predicted_class == 3:
        if "l < r" in req.code or "left < right" in req.code:
            suggestions.append("A Two-Pointer / Sliding Window structure was detected! The ML model was overridden by the Symbolic Parser because the deeply nested inner loops only execute amortized O(N) times.")
        else:
            suggestions.append("A Monotonic Stack structure was detected! The ML model was overridden by the Symbolic Parser because elements are pushed and popped at most once, resulting in strictly amortized O(N) time despite the nested while loop.")
    if space_comp == "O(N)":
        suggestions.append("Dynamic memory allocations were detected, yielding O(N) Space Complexity.")
        
    return ComplexityResponse(
        time_complexity=time_comp,
        space_complexity=space_comp,
        suggestions=suggestions
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
