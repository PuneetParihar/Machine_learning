import pandas as pd
import uuid
import json
from sentence_transformers import SentenceTransformer

model = SentenceTransformer('all-MiniLM-L6-v2')
df = pd.read_csv("/Users/puneetparihar/Desktop/puneet/GitHub_Pull/Machine_learning/email_reply_agent/Vizuara-Email-Agent-Building-main/vizuara_courses_dummy_dataset_150.csv")
print(df.columns)

df['text_to_embed'] = "Course_name: " + df['Course name'] + " " + "Course Description:" + df['Course description'] + "Who the course is meant for:" + df['Who the course is meant for']

df['embedding'] = df['text_to_embed'].apply(lambda x: model.encode(x))

df = df.rename(columns={'Course name': 'course_name', 'Course link': 'course_link', 'Course description': 'content'})
df['metadata'] = df.apply(lambda x: {'course_name': x['course_name'], 'course_link': x['course_link']}, axis=1)
df['created_at'] = pd.Timestamp.now()
df["id"] = [str(uuid.uuid4()) for _ in range(len(df))]
df['embedding'] = df['embedding'].apply(lambda x: "[" + ",".join(map(str, x)) + "]")
df['metadata'] = df['metadata'].apply(json.dumps)
print(df['embedding'].head())

df = df[['id','course_name','course_link','content','embedding','metadata','created_at']]
df.to_csv("/Users/puneetparihar/Desktop/puneet/GitHub_Pull/Machine_learning/email_reply_agent/Vizuara-Email-Agent-Building-main/vizuara_courses_dummy_dataset_150_with_embeddings.csv", index=False)