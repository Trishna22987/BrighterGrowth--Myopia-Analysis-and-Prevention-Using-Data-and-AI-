# -*- coding: utf-8 -*-

import time
import os
import uuid
import re
import pandas as pd
import numpy as np
import gdown
import faiss
from datetime import datetime
from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.responses import JSONResponse
from sklearn.feature_extraction.text import CountVectorizer
from sentence_transformers import SentenceTransformer
from transformers import AutoTokenizer, AutoModelForCausalLM
from sklearn.metrics.pairwise import cosine_similarity
from openpyxl import load_workbook
from fastapi.middleware.cors import CORSMiddleware

# ----------------------------
# FastAPI App Initialization
# ----------------------------

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----------------------------
# Global Variables
# ----------------------------

output_path = 'bedtime_story_output_tinyllama_new.xlsx'
model = None
tokenizer = None
model_name = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"

# ----------------------------
# Load Metadata & Embeddings at Startup
# ----------------------------

print("\n Step 1: Downloading Metadata")
start_time = time.time()
file_id_metadata = "1KJ75wpTbNovqxmRyk48EzGzYFVaTavYV"
url_metadata = f"https://drive.google.com/uc?id={file_id_metadata}"
gdown.download(url_metadata, 'bedstory_metadata.csv', quiet=False)
documents = pd.read_csv('bedstory_metadata.csv').to_dict(orient='records')
print(f"Metadata downloaded and loaded in {round(time.time() - start_time, 2)}s")

print("\n Step 2: Downloading Embeddings")
start_time = time.time()
file_id_embeddings = "1ZfwHPRk29abDwPar1_19Eu-XmWPYdA1z"
url_embeddings = f"https://drive.google.com/uc?id={file_id_embeddings}"
gdown.download(url_embeddings, 'bedstory_embeddings.npy', quiet=False)
story_embeddings = np.load('bedstory_embeddings.npy')
dimension = story_embeddings.shape[1]
print(f"Embeddings downloaded and loaded (Dimension: {dimension}) in {round(time.time() - start_time, 2)}s")

print("\n Step 3: Initializing FAISS Index")
start_time = time.time()
faiss.normalize_L2(story_embeddings)
index = faiss.IndexFlatIP(dimension)
index.add(story_embeddings)
id_to_story = {i: doc for i, doc in enumerate(documents)}
print(f"FAISS index initialized in {round(time.time() - start_time, 2)}s")

print("\n Step 4: Loading Sentence Embedder")
embedder = SentenceTransformer('all-MiniLM-L6-v2')
print("Embedder loaded successfully")

# ----------------------------
# Lazy Model Loader
# ----------------------------

def get_model():
    global model, tokenizer
    if model is None or tokenizer is None:
        print("Loading TinyLlama model on demand...")
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        model = AutoModelForCausalLM.from_pretrained(model_name).to("cpu")
    return model, tokenizer

# ----------------------------
# Pydantic Request Model
# ----------------------------

class StoryRequest(BaseModel):
    user_prompt: str
    child_age: str
    story_length_type: str  # 'short' or 'medium'

# ----------------------------
# Utility Functions
# ----------------------------

def extract_prompt_keywords(prompt, max_keywords=5):
    vec = CountVectorizer(stop_words='english', max_features=1000)
    X = vec.fit_transform([prompt])
    word_freq = dict(zip(vec.get_feature_names_out(), X.toarray()[0]))
    sorted_keywords = sorted(word_freq.items(), key=lambda item: item[1], reverse=True)
    return [word for word, _ in sorted_keywords[:max_keywords]]

def map_age_to_group(child_age):
    child_age = int(child_age)
    if 5 <= child_age <= 8:
        return '5-8'
    elif 9 <= child_age <= 12:
        return '9-12'
    elif 13 <= child_age <= 15:
        return '13-15'
    else:
        return '16'

def style_by_age_group(age):
    if 5 <= age <= 8:
        return "Use very simple words and lots of repetition. Make the story light, safe, and playful."
    elif 9 <= age <= 12:
        return "Create a magical story with a small adventure or challenge. Keep it vivid and cheerful."
    elif 13 <= age <= 15:
        return "Build an adventurous story involving some problem-solving and emotions."
    else:
        return "Write a mature and emotional bedtime story."

def tokens_by_story_length(length_type):
    return {'short': 200, 'medium': 300}.get(length_type.lower(), 512)

def clean_trailing_incomplete_sentence(text):
    return re.sub(r'([.?!])[^.?!]*$', r'\1', text.strip())

def find_soft_ending(text, end_markers=None, min_length_ratio=0.7):
    if end_markers is None:
        end_markers = ["and he was happy", "they lived happily", "found peace", "was never lonely again"]
    lines = text.strip().splitlines()
    min_index = int(len(lines) * min_length_ratio)
    for i in range(min_index, len(lines)):
        if any(phrase in lines[i].lower() for phrase in end_markers):
            return "\n".join(lines[:i + 1]).strip()
    return text.strip()

def save_to_excel_append(df, output_path):
    if os.path.exists(output_path):
        book = load_workbook(output_path)
        sheet = book.active
        startrow = sheet.max_row
        with pd.ExcelWriter(output_path, engine='openpyxl', mode='a', if_sheet_exists='overlay') as writer:
            df.to_excel(writer, index=False, header=False, startrow=startrow)
    else:
        df.to_excel(output_path, index=False)
    print(f"Results saved to: {output_path}")

# ----------------------------
# Core Story Functions
# ----------------------------

def retrieve_stories(user_input, child_age, top_k=3):
    target_group = map_age_to_group(child_age)
    filtered_indices = [i for i, row in id_to_story.items() if row['target_age_group'] == target_group]

    filtered_embeddings = story_embeddings[filtered_indices]
    temp_index = faiss.IndexFlatIP(filtered_embeddings.shape[1])
    faiss.normalize_L2(filtered_embeddings)
    temp_index.add(filtered_embeddings)

    query_embedding = embedder.encode([user_input])
    faiss.normalize_L2(query_embedding)

    distances, local_indices = temp_index.search(np.array(query_embedding).astype('float32'), top_k)
    global_indices = [filtered_indices[idx] for idx in local_indices[0]]

    results = [id_to_story[i] for i in global_indices]
    return results, distances[0], global_indices

def generate_llama_section(prompt, max_new_tokens=300):
    model, tokenizer = get_model()
    input_ids = tokenizer.encode(prompt, return_tensors="pt", truncation=True).to("cpu")
    output = model.generate(
        input_ids,
        max_new_tokens=max_new_tokens,
        temperature=0.85,
        top_p=0.92,
        top_k=50,
        do_sample=True,
        eos_token_id=tokenizer.eos_token_id
    )
    return tokenizer.decode(output[0], skip_special_tokens=True)

def generate_full_story(prompt, retrieved_text, child_age, story_length_type):
    style_instruction = style_by_age_group(int(child_age))
    max_tokens = tokens_by_story_length(story_length_type)
    full_prompt = (
        f"User Story Title: {prompt}\n"
        f"Source: {retrieved_text}\n\n"
        f"---\n"
        f"Story for Age group: {child_age}\n"
        f"{style_instruction}\n"
        f"---\n"
        f"Once upon a time, "
    )
    story = generate_llama_section(full_prompt, max_new_tokens=max_tokens)
    story = clean_trailing_incomplete_sentence(story)
    story = find_soft_ending(story)
    return story

# ----------------------------
# API Endpoints
# ----------------------------

@app.get("/")
def root():
    return {"status": "ok"}

@app.post("/generate_story")
async def generate_story(request: StoryRequest):
    try:
        user_prompt = request.user_prompt
        child_age = request.child_age
        story_length_type = request.story_length_type.lower()

        if story_length_type not in ['short', 'medium']:
            story_length_type = 'short'

        overall_start = time.time()

        prompt_keywords = extract_prompt_keywords(user_prompt)
        retrieved_chunks, distances, indices = retrieve_stories(user_prompt, child_age, top_k=3)

        matched_keywords = [
            pk for pk in prompt_keywords
            if any(pk in chunk.get('keywords', []) for chunk in retrieved_chunks)
        ]

        retrieved_texts = [chunk['content'] for chunk in retrieved_chunks]
        combined_context = f"The story is about: {user_prompt}. " + " ".join(retrieved_texts)

        story = generate_full_story(user_prompt, combined_context, child_age, story_length_type)

        context_embedding = embedder.encode([combined_context])[0]
        story_embedding = embedder.encode([story])[0]
        similarity = round(cosine_similarity([story_embedding], [context_embedding])[0][0] * 100, 2)

        word_count = len(story.split())
        execution_time = round(time.time() - overall_start, 2)

        result = pd.DataFrame([{
            "Story ID": str(uuid.uuid4()),
            "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "Prompt": user_prompt,
            "Age Group (Years)": child_age,
            "Story Length": story_length_type,
            "Prompt Keywords": prompt_keywords,
            "Matched Keywords": matched_keywords,
            "Keyword Match Used": bool(matched_keywords),
            "Retrieved Chunks": retrieved_texts,
            "Context Used": combined_context,
            "Generated Story": story,
            "Word Count": word_count,
            "Similarity (%)": similarity,
            "FAISS Distances": distances.tolist(),
            "FAISS Indices": indices,
            "Execution Time (s)": execution_time
        }])

        save_to_excel_append(result, output_path)

        return JSONResponse({
            "message": "Story generated successfully!",
            "generated_story": story,
            "word_count": word_count,
            "similarity_with_context": similarity
        })

    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)
