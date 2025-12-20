import os
import sys
import math
import random
import secret_functions
from dotenv import load_dotenv
from openai import AzureOpenAI

# --- CONFIGURATION ---
load_dotenv()

# Safety Check for API Key
if not os.getenv("AZURE_OPENAI_KEY"):
    print("Error: AZURE_OPENAI_KEY not found in .env file.")
    sys.exit(1)

client = AzureOpenAI(
    api_version="2024-12-01-preview",
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_key=os.getenv("AZURE_OPENAI_KEY"),
)

def extract_code_from_llm(response_text):
    """
    Parses the LLM response to extract executable Python code,
    removing any Markdown formatting.
    """
    code = response_text.strip()
    if "```python" in code:
        code = code.split("```python")[1].split("```")[0]
    elif "```" in code:
        code = code.split("```")[1].split("```")[0]
    return code.strip()

def verify_hypothesis(hypothesis_code, secret_func, is_two_vars):
    """
    Verifies the LLM's hypothesis by testing it against a RANDOM input 
    that was not part of the training data (Adversarial Testing).
    """
    local_scope = {}
    
    # 1. Compile the LLM's code
    try:
        # Pass 'math' to the scope so the LLM can use math functions
        exec(hypothesis_code, {'math': math}, local_scope)
        candidate_func = local_scope.get('revealed_function')
        if not candidate_func:
            return False, None, None # Error: Function name incorrect
    except Exception as e:
        return False, None, None # Error: Syntax error in generated code

    # 2. Generate Stress Test Input (Randomized)
    if is_two_vars:
        test_input = [random.randint(-20, 20), random.randint(-20, 20)]
        # Avoid division by zero in random tests
        if test_input[1] == 0: test_input[1] = 1 
        
        real_result = secret_func(*test_input)
        try:
            candidate_result = candidate_func(*test_input)
        except:
            return False, test_input, real_result # Candidate code crashed
    else:
        test_input = [random.randint(-20, 20)]
        real_result = secret_func(test_input[0])
        try:
            candidate_result = candidate_func(test_input[0])
        except:
             return False, test_input, real_result

    # 3. Compare Results (with tolerance for floating point math)
    try:
        if isinstance(real_result, (int, float)) and isinstance(candidate_result, (int, float)):
            if abs(real_result - candidate_result) < 0.001:
                return True, None, None # Success
        elif real_result == candidate_result:
            return True, None, None # Success (non-numeric exact match)

        return False, test_input, real_result # Mismatch
    except Exception:
        return False, test_input, real_result

def investigate_function(func_name, func_ref, is_two_vars=False):
    """
    Main Logic Loop:
    1. Tests the function with strategic inputs (Symmetry, Identity, Growth).
    2. Asks the LLM for a hypothesis.
    3. Verifies the hypothesis with random inputs.
    4. Iterates if the verification fails.
    """
    print(f"\n🕵️ --- Investigating: {func_name} ---")
    
    # STRATEGIC INITIAL INPUTS
    # Designed to reveal mathematical properties (Linearity, Parity, Symmetry)
    if is_two_vars:
        current_inputs = [
            [1, 2], [2, 1],  # Check Commutativity/Symmetry
            [3, 3],          # Check Equality behavior
            [0, 10],         # Check Zero handling
            [2, 5]           # Check Growth
        ]
    else:
        current_inputs = [
            [0],             # Intercept check
            [1],             # Identity check
            [3],             # Sequence check (helps with factorials/polynomials)
            [-1],            # Parity check (Even vs Odd)
            [10]             # Growth check (Linear vs Exponential)
        ]
    
    evidence = []
    failed_attempts_log = []

    # Dynamic Loop (Max 5 attempts to respect budget)
    for attempt in range(1, 20):
        
       
        for inp in current_inputs:
            args = inp if is_two_vars else inp[0]
            try:
                if is_two_vars: res = func_ref(*args)
                else: res = func_ref(args)
                
                input_str = f"({args[0]}, {args[1]})" if is_two_vars else f"{args}"
                evidence_line = f"Input: {input_str} -> Output: {res}"
                
                if evidence_line not in evidence:
                    evidence.append(evidence_line)
                    print(f"   [Data] Tested {input_str} -> Result: {res}")
            except Exception as e:
                print(f"   [Error] Testing {args}: {e}")

        current_inputs = [] # Reset inputs for next loop

        # B. Construct Prompt
        history_text = chr(10).join(evidence)
        failures_text = chr(10).join(failed_attempts_log)
        
        prompt = (
            f"You are a Python reverse-engineering expert.\n\n"
            f"DATA HISTORY (Input -> Output):\n{history_text}\n\n"
            f"PREVIOUS FAILED ATTEMPTS (Do not repeat these):\n{failures_text}\n\n" # it doesn't work properly
            f"TASK: Write the Python function `def revealed_function(...)` that matches the data.\n"
            f"REQUIREMENTS:\n"
            f"1. Name the function 'revealed_function'.\n"
            f"2. Handle the math correctly (linear, quadratic, trigonometry, etc.).\n"
            f"3. Return ONLY valid Python code."
        )

        # C. Call LLM
        try:
            response = client.chat.completions.create(
                model="gpt-5-mini",
                messages=[
                    {"role": "system", "content": "Output only executable Python code. No markdown."},
                    {"role": "user", "content": prompt}
                ],
                max_completion_tokens=400
            )
            candidate_code = extract_code_from_llm(response.choices[0].message.content)
        except Exception as e:
            print(f"   ❌ API Error: {e}")
            break

        # D. Verify
        print(f"   [Attempt {attempt}] Verifying hypothesis...", end="")
        is_correct, failed_input, real_output = verify_hypothesis(candidate_code, func_ref, is_two_vars)

        if is_correct:
            print(" ✅ MATCH CONFIRMED!")
            print(f"   💡 Revealed Code:\n{candidate_code}")
            return
        else:
            print(" ❌ Mismatch.")
            if failed_input:
                # Add the failing case to the inputs for the next iteration
                print(f"      -> Failed on {failed_input}. Real result: {real_output}")
                current_inputs.append(failed_input)
                failed_attempts_log.append(f"Attempt {attempt} Code was incorrect.")
            else:
                print("      -> Syntax error or invalid function structure.")

    print("   🛑 Max attempts reached. Function not found.")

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