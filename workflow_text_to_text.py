from groq import Groq
import streamlit as st

def generate_story_from_text(prompt):
    """
    Generate a story from text prompt using Groq API
    """
    try:
        client = Groq(api_key=st.secrets["GROQ_API_KEY"])
        
        # Enhanced prompt for better story generation
        enhanced_prompt = f"""
        Create an engaging story based on the following prompt. 
        The story should have clear scenes, emotional depth, and vivid descriptions.
        Make sure to separate different scenes with line breaks.
        
        Prompt: {prompt}
        """
        
        response = client.chat.completions.create(
            model="mixtral-8x7b-32768",
            messages=[
                {"role": "system", "content": "You are a master storyteller who creates vivid, engaging narratives with clear scene breaks and emotional resonance."},
                {"role": "user", "content": enhanced_prompt}
            ],
            temperature=0.8,
            max_tokens=2000
        )
        
        return response.choices[0].message.content.strip()
    except Exception as e:
        st.error(f"Error in story generation: {str(e)}")
        return "Error generating story. Please try again."