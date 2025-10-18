import streamlit as st
import google.generativeai as genai
from dotenv import load_dotenv
import os
import PyPDF2 as pdf
import pandas as pd  # <-- ADD THIS LINE
# --- Load API Key and Configure AI ---
load_dotenv()  # This loads all variables from your .env file
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))


st.set_page_config(
    page_title="Culture-Fit AI Recruiter",  
    page_icon="🤖",                       
    layout="wide"
)                          
# ... (st.set_page_config block) ...

# --- 2. Function to Extract PDF Text ---
def extract_text_from_pdf(uploaded_file):
    """Takes an uploaded PDF file and returns its text content as a string."""
    try:
        # PyPDF2 needs a file-like object, which Streamlit provides
        reader = pdf.PdfReader(uploaded_file)
        text = ""
        for page in reader.pages:
            text += page.extract_text()
        return text
    except Exception as e:
        st.error(f"Error reading {uploaded_file.name}: {e}")
        return None
# ... (your new extract_text_from_pdf function) ...

# --- 3. Function to Get AI Response ---
def get_gemini_response(prompt):
    """Sends a prompt to the Gemini-Pro model and returns the text response."""
    try:
        model = genai.GenerativeModel('gemini-1.5-flash-latest')
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        st.error(f"AI Error: {e}")
        return f"Error: Could not get response from AI. {e}"

# ... (your get_gemini_response function) ...

# --- 4. Define AI Prompts ---
SKILLS_PROMPT = """
You are an expert IT recruiter. Analyze the resume against the job description.
Score the resume from 1-100 on how well the candidate's skills and experience match.
Provide a short, one-sentence justification for your score.

**Job Description:**
{jd}

**Resume:**
{resume_text}

**Output Format (Strictly follow this):**
Score: [score]
Justification: [justification]
"""

CULTURE_PROMPT = """
You are an organizational psychologist. Analyze the language and tone of the Job Description to infer its 'implied cultural values.'
Then, analyze the language and tone of the resume to infer the candidate's 'implied work style.'
Based on this linguistic analysis, give a 'Culture Match Score' from 1-100.
Provide a short, one-sentence justification for the match or mismatch.

**Job Description:**
{jd}

**Resume:**
{resume_text}

**Output Format (Strictly follow this):**
Score: [score]
Justification: [justification]
"""

# --- 5. Main Title and Description ---
st.title("🤖 Culture-Fit AI Recruiter")
# ... (rest of your existing code, just re-number the sections)

# ... (rest of your existing code)
# --- 2. Main Title and Description ---
# st.title() creates a large main heading.
# st.write() adds regular text.
st.write("This tool analyzes resumes not just for skills, but for cultural fit.")

# --- 3. Input for Job Description ---
# st.text_area() creates a large, multi-line text box.
# 'height=200' gives the user enough space to see a full JD.
# Whatever the user types is stored in the 'jd_text' variable.
jd_text = st.text_area("1. Paste the Job Description Here:", height=200)

# --- 4. Input for Resumes ---
# st.file_uploader() creates a "drag and drop" or "browse" widget.
# 'type="pdf"' restricts uploads to only PDF files.
# 'accept_multiple_files=True' is CRITICAL: it lets the user upload 10 resumes at once.
# The list of all uploaded files is stored in the 'uploaded_files' variable.
uploaded_files = st.file_uploader(
    "2. Upload Candidate Resumes (PDFs only):",
    type="pdf",
    accept_multiple_files=True
)

# --- 5. The "Go" Button ---
# st.button() creates a clickable button.
# The 'if' block means: "Only run the code inside this block WHEN the user clicks the button."
# --- 5. The "Go" Button ---
if st.button("Analyze Candidates"):
    
    # --- 6. Validation Check ---
    if jd_text and uploaded_files:
        
        # Show a loading spinner while processing
        with st.spinner("Analyzing resumes... This may take a moment..."):
            
            # 7. Initialize a list to store results
            results = []
            
            # 8. Loop through each uploaded file
            for file in uploaded_files:
                st.write(f"--- Analyzing {file.name} ---")
                
                # 9. Read text from the PDF
                resume_text = extract_text_from_pdf(file)
                
                if resume_text:
                    # 10. --- SKILLS ANALYSIS ---
                    # Fill in the prompt placeholders
                    skill_prompt_filled = SKILLS_PROMPT.format(jd=jd_text, resume_text=resume_text)
                    # Call the AI
                    skill_response = get_gemini_response(skill_prompt_filled)
                    
                    # Parse the AI's response (this is a simple, fast way)
                    try:
                        skill_score = skill_response.split("Score:")[1].split("\n")[0].strip()
                        skill_just = skill_response.split("Justification:")[1].strip()
                    except Exception as e:
                        st.error(f"Error parsing skills for {file.name}. Response: {skill_response}")
                        skill_score = "N/A"
                        skill_just = "Error parsing response"

                    # 11. --- CULTURE ANALYSIS ---
                    culture_prompt_filled = CULTURE_PROMPT.format(jd=jd_text, resume_text=resume_text)
                    culture_response = get_gemini_response(culture_prompt_filled)
                    
                    # Parse the AI's response
                    try:
                        culture_score = culture_response.split("Score:")[1].split("\n")[0].strip()
                        culture_just = culture_response.split("Justification:")[1].strip()
                    except Exception as e:
                        st.error(f"Error parsing culture for {file.name}. Response: {culture_response}")
                        culture_score = "N/A"
                        culture_just = "Error parsing response"

                    # 12. Store the results for this candidate
                    results.append({
                        "Candidate": file.name,
                        "Skills Match": skill_score,
                        "Culture Match": culture_score,
                        "AI Insight": f"Skills: {skill_just} | Culture: {culture_just}"
                    })

        # 13. --- Display Results ---
        st.success("Analysis Complete!")
        st.subheader("Analysis Results")
        
        # Convert the list of dictionaries into a DataFrame for a nice table
        import pandas as pd
        results_df = pd.DataFrame(results)
        
        # Display the table
        st.dataframe(results_df, height=300, use_container_width=True)

    else:
        # If one of the boxes is empty, show a warning.
        st.warning("Please provide a Job Description and at least one resume.")