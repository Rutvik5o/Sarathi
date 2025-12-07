import json
import os
import re
from crewai import Agent, Task, Crew
from langchain_google_genai import ChatGoogleGenerativeAI
from crewai import Agent, Task, Crew, LLM
# 1. SETUP API KEY
# (Make sure to replace this with your actual key or use os.environ in settings.py)
os.environ["GEMINI_API_KEY"] = "AIzaSyApDo4yWxUt6IVq81Ci_19N3JIYjyl5iC4"


def generate_marketing_content(image_path, description):
    try:
        # 1. Setup LLM
        my_llm = LLM(
            model="gemini-2.0-flash",
            api_key=os.environ["GEMINI_API_KEY"],
            temperature=0.7
        )

        # 2. Define Agents
        product_agent = Agent(
            role="Product Analyst",
            goal="Analyze product image and description to extract selling points.",
            backstory="Expert in analyzing handmade SHG products.",
            llm=my_llm,
            allow_delegation=False
        )

        marketing_agent = Agent(
            role="Marketing Copywriter",
            goal="Create engaging social media content.",
            backstory="Digital marketing expert for e-commerce.",
            llm=my_llm,
            allow_delegation=False
        )

        # 3. Define Tasks
        analysis_task = Task(
            description="""
            Analyze the product described here: "{image_description}"
            (Image path for reference: {image_reference})

            Identify:
            1. The Product Name
            2. The Main Material
            3. Three Key Benefits for the customer.
            """,
            agent=product_agent,
            expected_output="A summary of the product features."
        )

        content_task = Task(
            description="""
            Using the product analysis, write marketing copy.
            Return ONLY a JSON object with exactly these keys:
            {
                "whatsapp": "Short broadcast message (max 2 sentences, no hashtags)",
                "instagram": "Catchy caption with 5-10 hashtags",
                "facebook": "Engaging post for community groups",
                "email_subject": "Catchy Email Subject",
                "email_body": "Short persuasive email body"
            }
            Do NOT return markdown formatting like ```json. Return only the raw JSON string.
            """,
            agent=marketing_agent,
            expected_output="Valid JSON string containing marketing copies.",
            context=[analysis_task]
        )

        # 4. Create Crew & Run
        crew = Crew(
            agents=[product_agent, marketing_agent],
            tasks=[analysis_task, content_task],
            verbose=True
        )

        inputs = {
            "image_reference": image_path,
            "image_description": description
        }

        result = crew.kickoff(inputs=inputs)
        raw_output = str(result)

        # --- FIX: CLEAN THE OUTPUT ---
        # 1. Remove markdown code blocks (```json ... ```)
        clean_output = raw_output.replace("```json", "").replace("```", "").strip()

        # 2. Use Regex to find the first '{' and the last '}'
        # This ignores any "I will create..." text at the start or end.
        json_match = re.search(r'\{.*\}', clean_output, re.DOTALL)

        if json_match:
            final_json = json_match.group(0)
            return final_json
        else:
            # Fallback if AI really messed up
            return raw_output

    except Exception as e:
        print(f"AI Pipeline Error: {e}")
        return json.dumps({
            "whatsapp": "Error generating content.",
            "instagram": f"Error: {str(e)}",
            "facebook": "Error",
            "email_subject": "Error",
            "email_body": "Please check server logs."
        })