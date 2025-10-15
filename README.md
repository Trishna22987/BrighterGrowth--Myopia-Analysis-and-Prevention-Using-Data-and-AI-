<img width="133" height="131" alt="image" src="https://github.com/user-attachments/assets/d9bc1da8-9794-4eb9-83e2-9bb949c1bf36" />
<H1>BrighterGrowth — Myopia Analysis & Prevention Using Data and AI | (Feb-Jun 2025)</H1>

BrighterGrowth is our capstone project from the Master of Data Science at Monash University, developed over three major iterations across Semester 1 (2025).
The project brings together machine learning, health analytics, and generative AI to support early detection and prevention of childhood myopia (short-sightedness) through data-driven insights and storytelling.

🧩 **Project Overview**

BrighterGrowth focuses on helping parents, clinicians, and educators understand how sleep, outdoor activity, nutrition, and screen habits influence children’s eye health.
It combines two complementary systems that aid the prevention of myopia at early age in children:
major factors include Sleep and Nutrition which can majorly impact/shape the eye-health in chidlren at early growth age. 

🔁 **Iterations**
Iteration	Focus	Key Achievements
**Iteration 1	Foundation & Data Curation**

  - AIM: Gather the intel on the status of eye-health in kids, and possible factors that can directly influnce it.
  - Defined project scope, collected and cleaned open health datasets (FSANZ, ABS, Google Maps Reviews) and uploaded the same to cloud database (SupaBase).
  - Built initial visualizations and schema using power BI, python and SQL.
  - Research, analysis and final datasets helped to undertstand the supporting factors, which can be addressed to improve the eye-health in kids.
  
**Iteration 2	RAG-Based Bedtime Story Generator**

  - A Retrieval-Augmented Generation (RAG) system that uses FAISS embeddings and a lightweight language model(LLM) to craft real-time child-friendly bedtime stories, taking the prompt from user at real-time.
  - Each story integrates real-world health knowledge to subtly encourage better lifestyle choices supporting eye health and overall wellbeing.
  - Built with FastAPI, FAISS, NumPy, and SentenceTransformers for efficient retrieval and generation.

**Iteration 3 Nutrition Recommendation Engine**

   A machine-learning recommendation system built using XGBoost(as this model showed the maximum efficiency), pandas, and scikit-learn, trained on open FSANZ and ABS opensource nutrition survey datasets.
  evaluates the quality of nutrition child intakes currently and Suggests balanced meal and liquid combinations optimized for nutrient targets in children aged 3 – 15 years.
  Designed to complement the story generator by promoting real-world actions for healthier growth.

  - refined the open source nutrition data focusing only on eye health specific nutrition requirements and uploaded it to cloud database (Supabase). 
  - Model Development	Implemented XGBoost and tested FAISS-based retrieval for nutrition qualtity assessment and recommend the quality meal to caretakers.
  - Improved F1 score and RMSE through scaling and feature tuning.
  - Integration & Deployment	Unified both systems into a single branded project — BrighterGrowth. Built Dockerized API for the story generator using FastAPI and prepared project documentation, evaluation metrics, and Power BI dashboards.

Both RAG Bedtime Story Generator and Nutrition Recommendation Engine are made using python and its tools/libraries, thus to aid the developers both the models have been further converted into FastAPI and throughly tested usign Postman. 
This helped to ensure the developers workload was reduced and more time efficiently  the project was deployed.


**🧠 Technologies & Tools**

Languages & Frameworks
Python • FastAPI • R • SQL • Docker • FAISS • XGBoost • scikit-learn • pandas • NumPy

Data & Analytics
Power BI • Google Maps API • Open Data (ABS, FSANZ, data.gov) • Feature Engineering • Streaming Data (Spark + Kafka Prototype Exploration)

Modeling & Evaluation
Gradient Boosted Machines • CRF • Embedding Reduction • Macro F1 • RMSE Optimization

Versioning & Deployment
GitHub • Docker • DigitalOcean • SupaBase • FAISS Indexing • CI Workflows

🚀 Future Directions

🩺 Health AI Expansion: Extend predictive models to cover broader paediatric health markers beyond myopia.

🧾 Cloud Integration: Deploy fully on Azure Data Platform (Synapse + Data Factory) for scalable ETL and dashboards.

🎨 Interactive Stories: Integrate text-to-speech and illustration generation for immersive story experiences.

📊 Public Dashboard: Publish anonymised trend analytics via Power BI or Streamlit for parent and clinic access.

👩‍💻 Author

Trishna Chakraborty, Muhammad Omer Khan, Yujie Hu, jenxian Wang, Tingkai Yang

Master of Data Science ( Monash University | 2023 – 2025 )

**Rag Interafce**
<img width="1238" height="878" alt="image" src="https://github.com/user-attachments/assets/c99d6fcf-93c3-490e-a4e2-1b9041a20105" />


**Nutrition Recommender Interface**
<img width="1479" height="841" alt="image" src="https://github.com/user-attachments/assets/80c7beac-7b80-4c74-bffe-0acb56e40cee" />

**Data Results**
<img width="790" height="673" alt="image" src="https://github.com/user-attachments/assets/b7beec15-2728-467b-b1ef-65631f6dc29b" />
<img width="991" height="519" alt="image" src="https://github.com/user-attachments/assets/cc2b3f05-aff3-4926-8a00-67ac09b8e755" />
<img width="446" height="369" alt="image" src="https://github.com/user-attachments/assets/f358393b-1739-46b5-811a-c8b97052909b" />
<img width="1262" height="697" alt="image" src="https://github.com/user-attachments/assets/6f69e1b6-c966-4325-a353-410e8a0e534a" />
<img width="690" height="645" alt="image" src="https://github.com/user-attachments/assets/fbfa4104-b868-4ee6-99f8-9dfc4cb13969" />




