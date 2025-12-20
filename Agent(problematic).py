import os
import sys
import math
import random
import secret_functions
from dotenv import load_dotenv
from openai import AzureOpenAI

# --- CONFIGURATION ---
load_dotenv()

if not os.getenv("AZURE_OPENAI_KEY"):
    print("Error: AZURE_OPENAI_KEY not found in .env file.")
    sys.exit(1)

client = AzureOpenAI(
    api_version="2024-12-01-preview",
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_key=os.getenv("AZURE_OPENAI_KEY"),
)

def extract_code_from_llm(text):
    """
    Extracts Python code from the LLM response.
    Returns the raw text if no code block is found.
    """
    text = text.strip()
    if "```python" in text:
        return text.split("```python")[1].split("```")[0].strip()
    elif "```" in text:
        return text.split("```")[1].split("```")[0].strip()
    return text

def verify_hypothesis(hypothesis_code, secret_func, is_two_vars):
    """
    Tests the generated code against the secret function using RANDOM inputs.
    Returns: (Success Boolean, Failed Input, Real Output, Error Message)
    """
    local_scope = {}
    
    # 1. Compilation
    try:
        exec(hypothesis_code, {'math': math}, local_scope)
    except Exception as e:
        return False, None, None, f"Syntax Error: {e}"

    # 2. Check Name
    candidate_func = local_scope.get('revealed_function')
    if not candidate_func:
        return False, None, None, "Function 'revealed_function' not found."

    # 3. Random Stress Test
    if is_two_vars:
        test_input = [random.randint(-20, 20), random.randint(-20, 20)]
        if test_input[1] == 0: test_input[1] = 1 
        args = test_input
    else:
        test_input = [random.randint(-20, 20)]
        args = test_input[0]

    # 4. Compare Execution
    try:
        # Run Real
        if is_two_vars: real = secret_func(*args)
        else: real = secret_func(args)
        
        # Run Candidate
        if is_two_vars: candidate = candidate_func(*args)
        else: candidate = candidate_func(args)
        
        # Check Match
        if isinstance(real, (int, float)) and isinstance(candidate, (int, float)):
            match = abs(real - candidate) < 0.001
        else:
            match = (real == candidate)

        if match:
            return True, None, None, "Success"
        else:
            return False, test_input, real, f"Mismatch on input {test_input}: Expected {real}, Got {candidate}"
            
    except Exception as e:
        return False, test_input, None, f"Runtime Error: {e}"

def investigate_function(func_name, func_ref, is_two_vars=False):
    print(f"\n🕵️ --- Investigating: {func_name} ---")
    
    if is_two_vars:
        current_inputs = [[1, 2], [2, 1], [3, 3], [0, 10], [2, 5]]
    else:
        current_inputs = [[0], [1], [3], [-1], [10]]
    
    evidence = []
    failed_attempts_log = []

    for attempt in range(1, 6):
        # A. Gather Evidence
        for inp in current_inputs:
            args = inp if is_two_vars else inp[0]
            try:
                if is_two_vars: res = func_ref(*args)
                else: res = func_ref(args)
                
                in_str = f"({args[0]}, {args[1]})" if is_two_vars else f"{args}"
                evidence.append(f"Input: {in_str} -> Output: {res}")
                print(f"   [Data] Input: {in_str} -> Output: {res}")
            except Exception as e:
                print(f"   [Error] {e}")

        evidence = list(dict.fromkeys(evidence))
        current_inputs = [] 

        # B. Construct Prompt
        history_str = "\n".join(evidence)
        failures_str = "\n\n".join(failed_attempts_log)
        
        prompt = (
            f"Write the Python function `def revealed_function(...)` that matches this data:\n"
            f"{history_str}\n\n"
            f"--- PREVIOUS INCORRECT SOLUTIONS (DO NOT REPEAT) ---\n"
            f"{failures_str}\n\n"
            f"IMPORTANT: Name the function 'revealed_function'. Return ONLY valid Python code."
        )

        # [DEBUG] Print Prompt
        print(f"\n--- [DEBUG] Prompt sent to LLM ---\n{prompt}\n----------------------------------")

        # C. Call LLM
        try:
            response = client.chat.completions.create(
                model="gpt-5-mini",
                messages=[
                    {"role": "system", "content": "You output only Python code."},
                    {"role": "user", "content": prompt}
                ],
                max_completion_tokens=400
            )
            raw_response = response.choices[0].message.content
            # [DEBUG] Print Response
            print(f"\n--- [DEBUG] Response from LLM ---\n{raw_response}\n---------------------------------")
            
            candidate_code = extract_code_from_llm(raw_response)
        except Exception as e:
            print(f"   ❌ API Error: {e}")
            break

        # D. Verify
        print(f"   [Attempt {attempt}] Verifying...", end="")
        success, failed_input, real_val, msg = verify_hypothesis(candidate_code, func_ref, is_two_vars)

        if success:
            print(" ✅ MATCH!")
            print(f"   💡 Final Code:\n{candidate_code}")
            return
        else:
            print(f" ❌ Failed: {msg}")
            
            # LOGGING: We save the RAW response (text) so the LLM sees exactly what it wrote wrong.
            failed_attempts_log.append(f"### FAILED ATTEMPT #{attempt} ###\n{raw_response}\nError: {msg}")
            
            if failed_input:
                current_inputs.append(failed_input)

    print("   🛑 Max attempts reached.")

def run_assignment():
    print("🤖 Agent Online. Strategy: Strategic Initial Inputs + Adversarial Verification.\n")

    # Single Variable Analysis
    investigate_function("Function 1 (Easy)", secret_functions.func_1)
    investigate_function("Function 2 (Medium)", secret_functions.func_2)
    investigate_function("Function 3 (Hard)", secret_functions.func_3)

    # Two Variable Analysis
    try:
        investigate_function("Function 4 (Easy)", secret_functions.func_4, is_two_vars=True)
        investigate_function("Function 5 (Medium)", secret_functions.func_5, is_two_vars=True)
        investigate_function("Function 6 (Hard)", secret_functions.func_6, is_two_vars=True)
    except AttributeError:
        print("\n⚠️ Two-variable functions not found in secret_functions.py")

if __name__ == "__main__":
    run_assignment()