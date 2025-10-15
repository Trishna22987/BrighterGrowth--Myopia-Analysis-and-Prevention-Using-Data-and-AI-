**BrighterGrowth — Myopia Analysis & Prevention Using Data and AI | (Feb-Jun 2025)**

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
