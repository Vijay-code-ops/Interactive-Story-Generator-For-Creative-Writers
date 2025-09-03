import streamlit as st
from gtts import gTTS
import os
import base64
from pathlib import Path
from groq import Groq
import io
from PIL import Image
import requests
from workflow_text_to_text import generate_story_from_text

# Session state initialization
if 'story_generated' not in st.session_state:
    st.session_state.story_generated = False
if 'scene_data' not in st.session_state:
    st.session_state.scene_data = []
if 'current_story' not in st.session_state:
    st.session_state.current_story = None

STATIC_DIR = Path("static")
CHARACTERS_DIR = STATIC_DIR / "characters"
BACKGROUNDS_DIR = STATIC_DIR / "backgrounds"

for dir_path in [STATIC_DIR, CHARACTERS_DIR, BACKGROUNDS_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)

def generate_manga_scene(scene_text):
    """
    Generate a manga-style scene with dialogue based on the scene text
    using a text-to-image API (placeholder for actual implementation)
    """
    try:
        # Extract dialogue from scene
        dialogue = extract_dialogue(scene_text)
        
        # Determine scene setting and mood
        scene_type = detect_scene_type(scene_text)
        mood = detect_scene_mood(scene_text)
        
        # In a real implementation, you would call an image generation API here
        # This is a placeholder - you would replace this with actual API call
        # to an image generation service that supports manga-style images
        
        # Example API call (commented out as it's hypothetical):
        """
        response = requests.post(
            "https://api.imagegeneration.com/generate",
            json={
                "prompt": f"manga-style illustration of {scene_type} scene with {mood} mood. {dialogue}",
                "style": "manga",
                "width": 768,
                "height": 512
            },
            headers={"Authorization": f"Bearer {st.secrets['IMAGE_API_KEY']}"}
        )
        
        image_bytes = response.content
        """
        
        # For now, we'll use a placeholder approach
        # In the real implementation, you would use the image from the API
        manga_style_image = generate_placeholder_manga_image(scene_type, mood, dialogue)
        
        return manga_style_image
    except Exception as e:
        st.error(f"Error generating manga scene: {str(e)}")
        return None

def extract_dialogue(scene_text):
    """
    Extract potential dialogue from scene text
    """
    dialogue = ""
    lines = scene_text.split('.')
    for line in lines:
        if '"' in line or "'" in line:
            dialogue += line + "."
    
    if not dialogue:
        # If no quoted text found, look for verbs related to speaking
        speaking_verbs = ["said", "asked", "replied", "shouted", "whispered", "exclaimed"]
        for line in lines:
            if any(verb in line.lower() for verb in speaking_verbs):
                dialogue += line + "."
    
    return dialogue or "No explicit dialogue found."

def detect_scene_type(text):
    scene_types = {
        'forest': ['forest', 'woods', 'trees', 'jungle'],
        'city': ['city', 'street', 'building', 'urban', 'downtown'],
        'indoor': ['room', 'house', 'inside', 'indoor', 'bedroom', 'kitchen'],
        'beach': ['beach', 'ocean', 'sea', 'shore', 'coast'],
        'mountain': ['mountain', 'hill', 'peak', 'cliff', 'highland'],
        'night': ['night', 'dark', 'moon', 'stars', 'evening'],
        'castle': ['castle', 'palace', 'fortress', 'kingdom', 'throne'],
        'school': ['school', 'classroom', 'campus', 'university'],
        'cafe': ['cafe', 'restaurant', 'diner', 'coffee shop'],
        'park': ['park', 'playground', 'garden', 'meadow']
    }
    text = text.lower()
    for scene, keywords in scene_types.items():
        if any(keyword in text for keyword in keywords):
            return scene
    return 'default'

def detect_scene_mood(text):
    moods = {
        'tense': ['anxious', 'nervous', 'tense', 'worried', 'stress'],
        'romantic': ['love', 'romantic', 'passion', 'tender', 'embrace'],
        'mysterious': ['mystery', 'enigma', 'strange', 'curious', 'unknown'],
        'cheerful': ['happy', 'joy', 'laugh', 'cheerful', 'bright'],
        'sad': ['sad', 'grief', 'sorrow', 'tears', 'weep'],
        'action': ['fight', 'rush', 'race', 'battle', 'chase']
    }
    text = text.lower()
    for mood, keywords in moods.items():
        if any(keyword in text for keyword in keywords):
            return mood
    return 'neutral'

def generate_placeholder_manga_image(scene_type, mood, dialogue):
    """
    For prototype purposes, this creates a manga-style placeholder
    In production, this would be replaced with a real image generation API call
    """
    try:
        # Create base scene image
        base_image_path = BACKGROUNDS_DIR / f"{scene_type}.jpg"
        if not base_image_path.exists():
            base_image_path = BACKGROUNDS_DIR / "default.png"
        
        # Open background image
        base_image = Image.open(base_image_path).convert("RGBA")
        
        # Create a new image with manga-style dialogue boxes
        width, height = base_image.size
        
        # Create manga panel with dialogue
        from PIL import ImageDraw, ImageFont
        
        # Create a layered image
        final_image = Image.new("RGBA", (width, height), (255, 255, 255, 0))
        final_image.paste(base_image, (0, 0))
        
        # Add manga-style elements
        draw = ImageDraw.Draw(final_image)
        
        # Add speech bubbles and dialogue
        # This is a simplified approach - in production you'd want more sophisticated drawing
        speech_lines = dialogue.split(".")[:2]  # Limit to 2 dialogue lines
        
        # Try to load a manga-style font, fallback to default
        try:
            font = ImageFont.truetype("Arial.ttf", 20)
        except:
            font = ImageFont.load_default()
        
        # Draw speech bubbles with dialogue
        y_offset = 50
        for i, line in enumerate(speech_lines):
            if line.strip():
                # Determine bubble position based on whether it's first or second line
                if i % 2 == 0:  # Left side character
                    bubble_x = width // 4
                else:  # Right side character
                    bubble_x = width * 3 // 4
                
                # Draw simplified speech bubble
                text_width = len(line) * 10  # Approximate width
                bubble_width = min(text_width + 40, width - 60)
                
                # Draw bubble
                draw.rectangle(
                    [(bubble_x - bubble_width//2, y_offset), 
                     (bubble_x + bubble_width//2, y_offset + 80)], 
                    fill=(255, 255, 255, 230), 
                    outline=(0, 0, 0)
                )
                
                # Draw text
                draw.multiline_text(
                    (bubble_x, y_offset + 20), 
                    line.strip(), 
                    font=font, 
                    fill=(0, 0, 0), 
                    align="center"
                )
                
                # Add pointer to bubble
                if i % 2 == 0:  # Left side
                    draw.polygon(
                        [(bubble_x - 15, y_offset + 70), 
                         (bubble_x - 30, y_offset + 90), 
                         (bubble_x - 5, y_offset + 80)], 
                        fill=(255, 255, 255, 230), 
                        outline=(0, 0, 0)
                    )
                else:  # Right side
                    draw.polygon(
                        [(bubble_x + 15, y_offset + 70), 
                         (bubble_x + 30, y_offset + 90), 
                         (bubble_x + 5, y_offset + 80)], 
                        fill=(255, 255, 255, 230), 
                        outline=(0, 0, 0)
                    )
                
                y_offset += 100
        
        # Convert to bytes
        img_byte_arr = io.BytesIO()
        final_image.save(img_byte_arr, format='PNG')
        
        return base64.b64encode(img_byte_arr.getvalue()).decode()
    except Exception as e:
        st.error(f"Error creating manga image: {str(e)}")
        return None

def split_into_scenes(story):
    """
    Split the story into scenes based on paragraphs or dialogue changes
    """
    # Split by paragraphs
    paragraphs = [para.strip() for para in story.split('\n') if para.strip()]
    
    # Further split long paragraphs that contain multiple dialogues
    scenes = []
    for para in paragraphs:
        if len(para) > 500 and ('"' in para or "'" in para):
            # Split long dialogue-heavy paragraphs
            dialogue_parts = []
            current_part = ""
            
            # Split by sentence
            sentences = para.split('.')
            for sentence in sentences:
                current_part += sentence + "."
                # If we have a complete dialogue or the part is getting long
                if ('"' in current_part and current_part.count('"') % 2 == 0) or len(current_part) > 250:
                    dialogue_parts.append(current_part.strip())
                    current_part = ""
            
            # Add any remaining text
            if current_part.strip():
                dialogue_parts.append(current_part.strip())
            
            scenes.extend(dialogue_parts)
        else:
            scenes.append(para)
    
    return scenes

def display_story_scenes(story):
    if story != st.session_state.current_story:
        st.session_state.current_story = story
        scenes = split_into_scenes(story)
        st.session_state.scene_data = []
        
        for scene in scenes:
            manga_image = generate_manga_scene(scene)
            st.session_state.scene_data.append({
                'text': scene,
                'manga_image': manga_image
            })

    story_tab, manga_tab, audio_tab = st.tabs(["📚 Story", "🎭 Manga View", "🎵 Audio"])
    
    with manga_tab:
        st.markdown("""
        <style>
        .manga-container {
            position: relative;
            margin: 30px 0;
            background-color: #f5f5f5;
            border-radius: 15px;
            overflow: hidden;
            box-shadow: 0 10px 20px rgba(0,0,0,0.2);
        }
        .manga-scene {
            position: relative;
            min-height: 500px;
            display: flex;
            flex-direction: column;
            padding: 20px;
        }
        .manga-panel {
            position: relative;
            overflow: hidden;
            border: 3px solid #333;
            background-color: white;
            margin-bottom: 20px;
        }
        .manga-text {
            padding: 15px;
            font-size: 1.1em;
            line-height: 1.6;
            font-family: 'Comic Sans MS', cursive, sans-serif;
            color: #333;
        }
        .manga-title {
            font-size: 1.5em;
            font-weight: bold;
            text-align: center;
            margin-bottom: 15px;
            font-family: 'Impact', fantasy;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        </style>
        """, unsafe_allow_html=True)
        
        st.markdown("## 🎭 MANGA STORY")
        for i, scene_data in enumerate(st.session_state.scene_data, 1):
            manga_html = f"""
            <div class="manga-container">
                <div class="manga-scene">
                    <div class="manga-title">SCENE {i}</div>
                    <div class="manga-panel">
                        <img src="data:image/png;base64,{scene_data['manga_image']}" 
                             style="width: 100%; object-fit: contain;">
                    </div>
                    <div class="manga-text">{scene_data['text']}</div>
                </div>
            </div>
            """
            st.markdown(manga_html, unsafe_allow_html=True)

    with story_tab:
        st.markdown("### Your Story")
        st.download_button('Download story as text file', story, 'story.txt')
        st.markdown("\n".join(["##### " + line for line in story.split('\n')]))

    with audio_tab:
        st.markdown("### Audio Narration")
        if os.path.exists("story.mp3"):
            st.audio("story.mp3")
            with open("story.mp3", "rb") as f:
                st.download_button('Download audio', f.read(), 'story.mp3')

def main():
    st.set_page_config(page_title="AI Story Generator", layout="wide", page_icon="📖")
    
    st.title("PlotTwistify: Where Stories Take a Turn")
    st.subheader("Stories by vijay and nivethitha 📚")

    # Check for API key
    if "GROQ_API_KEY" not in st.secrets:
        st.error("Please set up your Groq API key in the secrets.")
        st.stop()

    genres = {
        "Horror 👻": "Horror",
        "Action 🏃‍♂️": "Action",
        "Romance ❤️": "Romance",
        "Comedy 😄": "Comedy",
        "Historical ⌛": "Historical",
        "Science Fiction 🚀": "Science Fiction",
        "Manga/Anime 🎭": "Manga"  # Added new genre for manga-style stories
    }

    st.sidebar.markdown("### Select Story Genre")
    story_theme = st.sidebar.radio("Genre", list(genres.keys()))
    selected_theme = genres[story_theme]

    theme_prompts = {
        "Horror": "Write a horror story with dialogue between characters using:",
        "Action": "Write a story with lots of action and character dialogue using: ",
        "Romance": "Write a romantic story with conversation between characters using: ",
        "Comedy": "Write a funny story with humorous dialogue using: ",
        "Historical": "Write a story based on a historical event with character conversations using: ",
        "Science Fiction": "Write a science fiction story with dialogue between characters using: ",
        "Manga": "Write a manga-style story with clear dialogue between characters using: "
    }

    input_type = st.radio("Input type", ("Text ✏️", "Image 📷"))

    if input_type == "Text ✏️":
        st.markdown("### Enter your story prompt:")
        input_text = st.text_area("Enter text here", height=100)
        
        if st.button("Generate Story"):
            with st.spinner("Creating your manga-style story..."):
                theme_based_input = theme_prompts[selected_theme] + input_text
                story = generate_story_from_text(theme_based_input)
                generate_audio_from_story(story)
                display_story_scenes(story)
    else:
        st.markdown("### Upload your inspiration image:")
        uploaded_file = st.file_uploader("Choose an image...", type=["jpg", "png"])

        if uploaded_file:
            st.image(uploaded_file, caption="Uploaded Image", width=500)
            
            if st.button("Generate Story"):
                with st.spinner("Creating your manga-style story..."):
                    file_bytes = uploaded_file.read()
                    caption = generate_image_caption(file_bytes)
                    theme_based_input = theme_prompts[selected_theme] + caption
                    story = generate_story_from_text(theme_based_input)
                    generate_audio_from_story(story)
                    display_story_scenes(story)

def generate_image_caption(image_bytes):
    """
    Generate a caption for the uploaded image using Groq API
    """
    try:
        client = Groq(api_key=st.secrets["GROQ_API_KEY"])
        
        # Convert bytes to image
        image = Image.open(io.BytesIO(image_bytes))
        
        # Convert image to base64
        buffered = io.BytesIO()
        image.save(buffered, format="JPEG")
        img_base64 = base64.b64encode(buffered.getvalue()).decode()
        
        # Enhanced prompt for better image description
        prompt = f"""
        Analyze this image and provide a detailed, manga-style story description.
        Focus on:
        - Main characters and their appearances
        - Setting and atmosphere
        - Potential dialogue between characters
        - Action or emotions being displayed
        - Time of day and weather (if applicable)
        
        Provide a rich, narrative description in 2-3 sentences that could serve as a manga story prompt.
        
        [Image: {img_base64}]
        """
        
        response = client.chat.completions.create(
            model="mixtral-8x7b-32768",
            messages=[
                {"role": "system", "content": "You are an expert at describing images in a narrative, manga-style with emphasis on character dialogue."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=200
        )
        
        return response.choices[0].message.content.strip()
    except Exception as e:
        st.error(f"Error generating image caption: {str(e)}")
        return "A mysterious manga scene unfolds before us."

def generate_audio_from_story(text):
    try:
        speech = gTTS(text=text, lang='en', slow=False)
        speech.save("story.mp3")
        return "story.mp3"
    except Exception as e:
        st.error(f"Error generating audio: {str(e)}")
        return None

if __name__ == "__main__":
    main()