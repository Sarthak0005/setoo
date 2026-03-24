# rag/sql_agent/sql_generator.py

from ..llm import generate_answer


def generate_sql(query):
    
    prompt = f"""
You are a PostgreSQL expert.

Convert the user question into a VALID SQL query.

DATABASE SCHEMA:

Table: knowledge_interview_question
Columns:
- question_text (text)
- question_type (text)
- difficulty (text)

Table: knowledge_game_archetype
Columns:
- name (text)
- description (text)
- traits (jsonb array)
- skills (jsonb array)

Table: knowledge_stat_system
Columns:
- name (text)
- description (text)
- stats (jsonb object)
- min_value (int)
- max_value (int)

IMPORTANT RULES:
- Only SELECT queries allowed
- Always use LIMIT 3
- Use exact table names
- DO NOT use JSON operators (->, ->>)
- Return JSON fields directly (do not extract elements)
- Output ONLY SQL (no explanation)

STRING MATCHING RULES:
- Always use ILIKE for text filtering
- Use % for partial match
- Never use = for text columns



----------------------------------
EXAMPLES:



User Question:
Show warrior archetype

SQL:
SELECT name, description, traits
FROM knowledge_game_archetype
WHERE name ILIKE '%warrior%';

----------------------------------

User Question:
Give gameplay interview questions

SQL:
SELECT question_text
FROM knowledge_interview_question
WHERE question_type ILIKE 'gameplay';


----------------------------------

User Question:
Give hard interview questions

SQL:
SELECT question_text
FROM knowledge_interview_question
WHERE difficulty = 'hard';

----------------------------------

User Question:
List character archetypes

SQL:
SELECT name, description, traits
FROM knowledge_game_archetype;

----------------------------------

User Question:
Show stat systems

SQL:
SELECT name, description, min_value, max_value
FROM knowledge_stat_system;

----------------------------------

User Question:
Give hard gameplay interview questions

SQL:
SELECT question_text
FROM knowledge_interview_question
WHERE difficulty = 'hard'
AND question_type = 'gameplay'
LIMIT 3;

----------------------------------

Now generate SQL for:

User Question:
{query}

SQL:
    """
    sql = generate_answer(prompt)
    return sql.strip()

    # sql = generate_answer(prompt)

    # return sql.strip()