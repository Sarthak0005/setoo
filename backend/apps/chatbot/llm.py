

# # from langchain_huggingface import HuggingFaceEndpoint
# # from langchain_community.llms import HuggingFaceHub
# # import os
# # from dotenv import load_dotenv

# # load_dotenv()

# # llm = HuggingFaceHub(
# #     repo_id="mistralai/Mistral-7B-Instruct-v0.2",
# #     huggingfacehub_api_token=os.getenv("HF_TOKENIZER_KEY"),
# #     model_kwargs={"temperature": 0.7, "max_new_tokens": 300}
# # )

# # def generate_answer(prompt):
# #     return llm.invoke(prompt)

# from langchain_huggingface import HuggingFaceEndpoint
# import os
# from dotenv import load_dotenv

# load_dotenv()

# llm = HuggingFaceEndpoint(
#     repo_id="HuggingFaceH4/zephyr-7b-beta",
#     huggingfacehub_api_token=os.getenv("HF_TOKENIZER_KEY"),
#     temperature=0.7,
#     max_new_tokens=300,
#     task="conversational",
# )

# def generate_answer(prompt):
#     return llm.invoke(prompt)

# from langchain_huggingface import HuggingFaceEndpoint
# import os
# from dotenv import load_dotenv

# load_dotenv()

# repo_id = "mistralai/Mistral-7B-Instruct-v0.2"
# llm = HuggingFaceEndpoint(repo_id=repo_id, huggingfacehub_api_token=os.getenv("HUGGINGFACEHUB_API_TOKEN"), temperature=0.7, max_new_tokens=280)

# def generate_answer(prompt):
#     return llm.invoke(prompt)

from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint
from langchain_core.prompts import ChatPromptTemplate
import os
from dotenv import load_dotenv

load_dotenv()

# ✅ Use a more stable model
llm = HuggingFaceEndpoint(
    repo_id="mistralai/Mistral-7B-Instruct-v0.2",   # ⚠️ better than mistral here
    huggingfacehub_api_token=os.getenv("HUGGINGFACEHUB_API_TOKEN"),
    max_new_tokens=300,
    temperature=0.3
)

chat_model = ChatHuggingFace(llm=llm)

# ✅ Chat-style prompt
# prompt = ChatPromptTemplate.from_messages([
#     ("system", "You are a helpful AI assistant."),
#     ("human", "{question}")
# ])

# chain = prompt | chat_model


def generate_answer(prompt):
    response = chat_model.invoke(prompt)
    print("Response:", response)
    return response.content