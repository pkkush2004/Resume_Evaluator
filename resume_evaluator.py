import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq
import time

load_dotenv()
my_api_key=os.getenv("GROQ_API_KEY")

if not my_api_key:
  raise ValueError("API key not found")

client=Groq(api_key=my_api_key)
model="openai/gpt-oss-120b"
from pydantic import BaseModel
job_description="""
Description
Are you excited to build the systems that keep Amazon's storefront accurate in real time?

Every time a price, offer, Prime badge or deal changes, Datapath Precompute system makes sure the Amazon customers know that within seconds. Part of the Builder Foundations organization, the core platform behind Amazon's eCommerce business, they are the event-driven computation backbone of Amazon Stores. They power Detail Page offers and prices, Search, Prime eligibility, Deals and cross-region database replication.

As an SDE II on this Tier-1 platform, you will design and deliver components end to end across event queuing, multi-tenant isolation and performance at scale. You will help modernize the platform, including migrating core systems to native AWS services such as Amazon Managed Kafka and building the next-generation runtime. You will reason about blast radius, failure modes and rollback before you write code, and drive operational excellence through better monitoring, automated recovery and root-cause fixes. You will mentor SDE Is and interns through design and code reviews. You will use generative AI tools and agents as a standard part of development and operations, while staying fully accountable for correctness and design judgment.

Key job responsibilities
- Design and deliver components end to end, for example per-tenant backoff, cost-aware admission
- Write and review design docs, and make sound trade-offs between latency, cost and reliability.
- Drive operational excellence: improve alarms, automate recovery, lead incident root-cause analysis and COE action items.
- Mentor SDE Is and interns, and raise the bar on code and design reviews.
- Help define how the team uses AI agents safely in development and operations.
Basic qualifications
3+ years of non-internship professional software development experience
2+ years of non-internship design or architecture (design patterns, reliability and scaling) of new and existing systems experience
1+ years of software development engineer or related occupational experience
1+ years of designing and developing large-scale, multi-tiered, multi-threaded, embedded or distributed software applications, tools, systems, and services using: C#, C++, Java, or Perl experience
1+ years of Object Oriented Design experience
Bachelor's degree or foreign equivalent in Computer Science, Engineering, Mathematics, or a related field
Experience programming with at least one software programming language
"""

class JobD(BaseModel):
  role:str
  required_skill: list[str]
  preferred_skill: list[str]
  minimum_exp: float | None
  education_req: list[str]
  responsbilities: list[str]

jobd_schema=JobD.model_json_schema()

system_prompt=f"""
You are a expert HR assistant.

Your job to analyze job description and extract structred information from them.
Return ONLY valid json matching this schema: {jobd_schema} IMPORTANT:
Do not return the schema itself.
Don't return fields like "properties", "title" or "type".
Fill the schmema with acctual information extracted from the job description.

if minimum expriences is not mentioned, return null.
If information for a list is missing, return empty list.
Do not invent information .
"""
role="user"
user_prompt=f"""
Analyze the following job description : {job_description}
"""
systm_message={
  "role" : "system",
  "content":system_prompt
}

message_user={
  "role":role,
  "content":user_prompt
}
response_format={
  "type" : "json_object"
}

messages=[systm_message,message_user]
response=client.chat.completions.create(model=model,messages=messages , response_format=response_format)
answer=response.choices[0].message.content

raw_json=answer 
# print(raw_json)

import json
job_data=json.loads(raw_json)

job = JobD(**job_data)


# Resume Schema define.
class matchResult(BaseModel):
  score:float
  details: dict

class Experience(BaseModel):
  company: str | None=None
  role: str | None=None
  duration: str | None=None
  description : str | None=None
  skills_used :list[str] =[]

class Resume(BaseModel):
  name: str | None=None
  email: str | None=None
  phone: str | None=None
  total_expre : float | None = None
  skill: list[str] =[]
  experiences: list[Experience]=[]
  education : list[str] =[]
  project : list[str]=[]
  cerification : list[str]=[]

resume_schema =Resume.model_json_schema()


def final_score(job,parsed_resume):
  match_schema=matchResult.model_json_schema()
  prompt=f"""
You are an HR Recruiter. Compare the candidate's resume with the job description.

JOB DESCRIPTION:
{job.model_dump_json(indent=2)}

CANDIDATE RESUME:
{parsed_resume.model_dump_json(indent=2)}

Return ONLY valid JSON in exactly this format:
{{
"score": <number from 0 to 100>,
"details": {{
  "matching_skills": [],
  "missing_skills": [],
  "experience_met": true or false,
  "verdict": "one short sentence"
}}
}}
"""

  message={
    "role" : "user",
    "content" : prompt
  }
  messages=[message]
  response_format={
    "type" : "json_object"
  }
  response=client.chat.completions.create(model=model,messages=messages,response_format=response_format)
  data=json.loads(response.choices[0].message.content)
  return matchResult(**data) 


#  parse resume. 
def parse_resume(resume_text):
  system_prompt= f"""
  You are an expert resume parse+ar.
  Extract information from the resume based on its meaning.
  not only based on exact section headings.
  Different resume may use different headings.

  For example: 
  -Experience
  -Professional Experience
  -Work History
  -Employment
  -Internship

  These may all contains relevant experience.

  Skills may also appear in the skills sections , work experience internship or projects

  Return only valid JSON matching this schema{resume_schema}

  Important rules: 
  1. Don't invent information.
  2. If a value is not available return null.
  3. If a list has no information , return an empty list.
  4. Include internship inside experience.
  %. Extract skills mentioned across the entire resume.

  """
  user_prompt=f"""Parse nthe following resume {resume_text}
     """ 
  systm_message={
     "role" : "system",
      "content": system_prompt
   }  
  message_user={
    "role" : "user",
    "content" : user_prompt
  } 
  messages=[systm_message,message_user]
  response_format={
    "type" : "json_object"
  }
  response=client.chat.completions.create(model=model, messages=messages, response_format=response_format)
  raw_output=response.choices[0].message.content
  data= json.loads(raw_output)
  resume=Resume(**data)
  return resume 
#pdf or doc reader library.

from pypdf import PdfReader
from docx import Document
def read_pdf(file_path):
  reader=PdfReader(file_path)
  text=""
  for page in reader.pages:
    page_text=page.extract_text()
    if page_text:
      text+=page_text + "\n"
  return text

def read_docx(file_path):
  document=Document(file_path)
  text=""
  for paragraph in document.paragraphs:
    if paragraph.text.strip():
      text+= paragraph.text + "\n" 


  for table in document.tables:
    for row in table.rows:
      for cell in row.cells:
        if cell.text.strip():
          text+=cell.text+ "\n"

  return text        

def read_resume(file_path) :
  if file_path.suffix.lower()== ".pdf":
       return read_pdf(file_path)
  elif file_path.suffix.lower()==".docx":
       return read_docx(file_path)
  else:
     return None


resume_folder=Path("resumes")
all_results=[]

for file_path in resume_folder.iterdir():
  if file_path.suffix.lower() not in [".pdf",".docx"]:
    continue
  print("\n Processing:", file_path.name)
  resume_text=read_resume(file_path)
  parsed_resume=parse_resume(resume_text) #1 llm call 
  time.sleep(5)
  result= final_score(job,parsed_resume) #2 LLM call
  time.sleep(5)
  print("Score:", result.score)
  all_results.append({
    "name" : parsed_resume.name,
    "score" : result.score,
    "details" : result.details
  })
all_results.sort(
  key=lambda candidate: candidate["score"],
  reverse=True
)
top_2=all_results[:2]
worst_2=all_results[:-2]

print("Top 2 candidates") 
for candidate in top_2:

  print(
    candidate["name"],
    "-",
    candidate["score"],
    "%"
  )
  print(candidate["details"])

print("LOWEST 2 CANDIDATES")
for candidate in worst_2:

  print(
    candidate["name"],
    "-",
    candidate["score"],
    "%"
  )
  print(candidate["details"])