# LLM Agent Programming Challenge: The Function Detective

## Overview

This project implements an intelligent AI Agent capable of reverse-engineering "Black Box" Python functions. Using Azure OpenAI's gpt-5-mini, the agent systematically probes unknown functions with inputs, analyzes the outputs, and deduces the underlying mathematical logic without ever seeing the source code.

## Features

* **Zero-Knowledge Deduction:** The agent relies strictly on Input-Output pairs. It never accesses the function's internal logic or name.
* **Adversarial Verification:** The agent "trusts but verifies." It generates random stress tests to validate the LLM's hypothesis before accepting it.
* **Iterative Evidence Gathering:** If a hypothesis fails verification, the agent identifies the specific input that caused the failure (the counter-example) and adds it to the dataset. This forces the model to refine its logic based on accumulating hard evidence.
* **Cost-Efficient Strategy:** Optimized to minimize token usage but do not reiterate too many times. Otherwise you finish credit like me!

## Installation & Setup

### 1. Prerequisites

* Python 3.8+ (see `requirements.txt`)
* An Azure OpenAI API Key

### 2. Install Dependencies

You can use a virtual environment:

**Create virtual environment**
```bash
python -m venv .venv

```

**Activate it**

```bash
source .venv/bin/activate  # Linux/Mac
.venv\Scripts\activate     # Windows

```

**Install requirements**

```bash
pip install -r requirements.txt

```

## Security Configuration

**Crucial:** Never commit your API keys. This project uses a `.env` file hide for security. Create your own and saved the info as shown below.
Create a file named `.env` in (use gitignore to hide) the root directory and add your credentials:

```env
AZURE_OPENAI_ENDPOINT="secret_point"
AZURE_OPENAI_KEY="your_secret_key_here"

```

# 🏃‍♂️ How to Run

Ensure your virtual environment is active and run the agent:

```bash
python agent.py

```

The agent will iterate through the 6 secret functions defined in `secret_functions.py`, printing its reasoning and the final deduced code to the console.

## The Strategy (Assessment Approach)

To ensure high confidence while minimizing API calls, I implemented a "Mathematic" workflow rather than a random guesser.

### 1. Strategic Input Selection (The "Fingerprint" Method)

Instead of random numbers, the agent starts with specific inputs designed to reveal mathematical properties immediately:

* **0:** Checks for additive offsets and intercepts.
* **1:** Checks for multiplicative identity.
* **-1:** Checks for Parity (Even vs. Odd functions).
* **10:** Checks for growth rates (Linear vs. Exponential).
* **(a,b) vs (b, a):** For two variables, this immediately checks for Symmetry/Commutativity.

These initial hints help the LLM to have a smaller number of possibilities to consider, since the output of this input it's showing already a lot. This can be either done in one first step (which is the case here), or you can choose to let them be given in several steps. It will make the process a bit longer and the challenge more difficult.

### 2. Adversarial Verification Loop

The Agent does not trust the LLM. The function is tested every time.

* **Hypothesis:** The LLM proposes Python code based on current data.
* **Stress Test:** The Agent generates a random number (unseen by the LLM) and runs both the Secret Function and the LLM's Code.
* **Comparison & Refinement:**
* **Match:** The code is accepted as the solution. 
* **Mismatch:** The specific input that caused the failure is identified as a "counter-example".
* **Refinement(currently not coded):** This counter-example is added to the historical evidence. The agent loops back and re-prompts the LLM with this expanded dataset, ensuring the new hypothesis accounts for the edge case that broke the previous logic. This was meanth to be since the LLM is recalled everytime. !! This is how it is supposed to work but some issue were encountered and credit on key were finished not being able to test again. Agentic(problematic).py, try to solve it, but it's not being validated. Agent.py works, but relies only on input, can't read previous functions used, even though it tries. !!



## File Structure

* `agent.py`: The main logic containing the feedback loop and verification system. There you can also run the code and see the results. 
* `agentic(problematic` as mentioned, try to solve the hint issue but not validated.
* `secret_functions.py`: The "Black Box" containing the 6 target functions (Linear, Quadratic, Trigonometric, etc.).
* `requirements.txt`: Project dependencies.
* `.env`: API credentials (excluded from version control)

```

```
