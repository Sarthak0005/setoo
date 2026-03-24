from .llm import generate_answer


def evaluator_agent(query, sql_output, vector_output):

    prompt = f"""
You are an intelligent AI evaluator.

Your task is to select the best answer or combine answers from two agents:
1. Structured Data Agent (SQL)
2. Contextual Agent (Vector / RAG)

----------------------------------------
INPUT:

User Question:
{query}

Structured Data Answer:
{sql_output['content']}

Contextual Answer:
{vector_output['content']}

----------------------------------------
DECISION RULES:
1. If Structured Data contains valid results (not empty, not "No data"):
   → ALWAYS prefer Structured Data for:
      - lists
      - interview questions
      - categories
      - factual queries

2. DO NOT replace structured answers with generated ones.

3. If Structured Data is empty:
   → use Contextual Answer

4. Only combine if:
   - Structured = facts
   - Context = explanation

5. NEVER generate new content if structured data exists.

6. If the question asks for:
   - lists
   - facts
   - categories
   → Prefer Structured Data

7. If the question asks for:
   - explanation
   - reasoning
   - concepts
   → Prefer Contextual Answer

8. If BOTH contain useful information:
   → Combine them:
      - Start with structured facts
      - Then add explanation

9. If one answer is irrelevant, empty, or vague:
   → Ignore it completely

10. Always:
    - Keep answer clear and well-structured
    - Avoid repetition
   - Do NOT mention "SQL agent" or "vector agent"

11. If structured data has fewer items:
   → return ONLY what is available
   → DO NOT invent new items

----------------------------------------
EXAMPLES:

Example 1:
User Question:
Give gameplay interview questions

Structured Data:
- What is game balancing?
- Explain combat system design

Contextual:
Game design involves mechanics, dynamics...

Final Answer:
Here are some gameplay interview questions:
- What is game balancing?
- Explain combat system design

----------------------------------------

Example 2:
User Question:
Explain MDA framework

Structured Data:
No data found

Contextual:
MDA stands for Mechanics, Dynamics, and Aesthetics...

Final Answer:
The MDA framework stands for Mechanics, Dynamics, and Aesthetics. It is used to understand how game systems create player experiences.

----------------------------------------

Example 3:
User Question:
Explain warrior archetype with traits

Structured Data:
Warrior | strong, durable

Contextual:
Warriors are frontline fighters focusing on strength and defense...

Final Answer:
The Warrior archetype is characterized by strength and durability.

They are typically frontline fighters who rely on physical power and defensive abilities to survive combat.

----------------------------------------

Example 4:
User Question:
Give stat systems

Structured Data:
Basic RPG Stats | 0-100
Advanced Combat Stats | 0-200

Contextual:
Stat systems define player attributes...

Final Answer:
Common stat systems include:
- Basic RPG Stats (range: 0–100)
- Advanced Combat Stats (range: 0–200)

Stat systems define player attributes and influence gameplay mechanics such as damage, speed, and progression.

----------------------------------------

Now generate the BEST possible final answer.

Final Answer:
"""

    final_answer = generate_answer(prompt)

    return final_answer