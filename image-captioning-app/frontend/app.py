"""
Streamlit Web UI for Image Captioning Application
Provides user interface for uploading images and generating captions
"""

# Import Streamlit: framework for building web apps without JavaScript
import streamlit as st
# Import requests: HTTP client library for making API requests
import requests
# Import PIL.Image: image handling and display
from PIL import Image
# Import io: BytesIO for in-memory file operations
import io

# ==================== CONFIGURATION ====================

# Backend API base URL
# Points to FastAPI server (default: localhost:8000)
# Frontend (Streamlit) runs on port 8501, backend on 8000
API_URL = "http://localhost:8000"

# Configure Streamlit page settings
# page_title: shown in browser tab
# page_icon: emoji shown next to title in browser tab
# layout="wide": use full page width (not narrow center column)
st.set_page_config(page_title="Image Captioning", page_icon="🖼️", layout="wide")

# ==================== HEADER ====================

# Display main title with emoji
st.title("🖼️ Image Captioning AI")
# Display subtitle explaining functionality
st.markdown("Transform images into intelligent descriptions using Vision Transformer + GPT-2")

# ==================== SIDEBAR ====================

# Create sidebar section: appears as collapsible panel on left
with st.sidebar:
    # Sidebar header: describes this panel
    st.header("⚙️ Settings")
    
    # Create adjustable slider: Caption length control
    # st.slider arguments: (label, min, max, default_value, step)
    # User can adjust: 10-200 tokens (words), default 50
    # More tokens = longer captions, fewer tokens = shorter summaries
    max_length = st.slider("Max Caption Length", 10, 200, 50, 10)
    
    # Create adjustable slider: Temperature (randomness) control
    # User can adjust: 0.1-2.0 range, default 0.7
    # Left side (0.1) = deterministic/consistent responses
    # Right side (2.0) = very creative/diverse responses
    # Default 0.7 = balanced between both
    temperature = st.slider("Temperature", 0.1, 2.0, 0.7, 0.1)
    
    # Create adjustable slider: Top-P (nucleus sampling) control
    # User can adjust: 0.1-1.0 range, default 0.9
    # Lower values = only consider most likely tokens (deterministic)
    # Higher values = consider more diverse tokens (creative)
    top_p = st.slider("Top P", 0.1, 1.0, 0.9, 0.05)
    
    # Create adjustable slider: Number of captions to generate
    # User can adjust: 1-5 captions, default 1
    # More captions = more diverse options but slower
    # One caption = fastest
    num_captions = st.slider("Number of Captions", 1, 5, 1)
    
    # Create text input: Optional custom prompt
    # st.text_input creates single-line text field
    # prompt variable receives user input (empty string if not typed)
    # placeholder shows hint text (disappears when user starts typing)
    prompt = st.text_input(
        "Custom Prompt (Optional)",
        placeholder="e.g. 'Describe what the person is wearing:'"
    )

# ==================== MAIN CONTENT ====================

# Create two tabs: Single Image tab and Batch Upload tab
# st.tabs() returns list of tab objects that can be used with "with" statement
tab1, tab2 = st.tabs(["📸 Single Image", "🎞️ Batch Upload"])

# ============ TAB 1: SINGLE IMAGE ============

# with tab1: all code inside is displayed in this tab
with tab1:
    # Create two columns: left for upload, right for results
    # st.columns(n) creates n equal-width columns
    col1, col2 = st.columns(2)
    
    # Left column: image upload interface
    with col1:
        # Column subheading
        st.subheader("Upload Image")
        # File uploader widget
        # type list specifies allowed file extensions
        # key="single": identifies this uploader (important if multiple uploaders exist)
        # returns UploadedFile object or None if no file selected
        uploaded_file = st.file_uploader(
            "Choose image",
            type=["jpg", "jpeg", "png", "gif", "webp"],
            key="single"
        )
        
        # Check if user has uploaded a file
        if uploaded_file:
            # Open uploaded file as PIL Image
            image = Image.open(uploaded_file)
            # Display image in Streamlit window
            # caption: text shown below image
            # use_column_width=True: scale image to fit column width
            st.image(image, caption="Your image", use_column_width=True)
            # Extract image bytes for sending to API
            image_bytes = uploaded_file.getvalue()
    
    # Right column: generate captions and show results
    with col2:
        # Only show results section if file was uploaded
        if uploaded_file:
            # Column subheader
            st.subheader("Results")
            
            # Create button: Generate captions
            # key="gen_single": identifies button (important if multiple buttons exist)
            # Returns True when clicked, False otherwise
            if st.button("🚀 Generate Captions", key="gen_single"):
                # Use try-except to show errors to user gracefully
                try:
                    # Prepare file data for multipart form upload
                    # files dict format: {"param_name": (filename, file_object)}
                    files = {"file": ("image.jpg", io.BytesIO(image_bytes))}
                    
                    # Prepare URL parameters (sent in query string)
                    params = {
                        # max_length: from sidebar slider (10-200)
                        "max_length": max_length,
                        # temperature: from sidebar slider (0.1-2.0)
                        "temperature": temperature,
                        # top_p: from sidebar slider (0.1-1.0)
                        "top_p": top_p,
                        # num_captions: from sidebar slider (1-5)
                        "num_captions": num_captions,
                        # prompt: from sidebar text input (reserved for future use)
                        "prompt": prompt
                    }
                    
                    # Show loading spinner while waiting for API response
                    # st.spinner displays animated spinner with message
                    with st.spinner("🔄 Generating..."):
                        # Send POST request to backend API
                        # files parameter: multipart form data with image
                        # params parameter: URL query parameters
                        # response object contains status code and response data
                        response = requests.post(f"{API_URL}/caption", files=files, params=params)
                    
                    # Check if request was successful (HTTP 200 OK)
                    if response.status_code == 200:
                        # Parse JSON response from API
                        data = response.json()
                        
                        # Display success message (green box)
                        st.success("✅ Captions generated!")
                        
                        # Loop through each generated caption
                        # enumerate: provides (index, value) pairs
                        # start=1: numbering starts at 1, not 0
                        for i, caption in enumerate(data["captions"], 1):
                            # Display caption in info box (blue box)
                            # f"Caption {i}:" = "Caption 1:", "Caption 2:", etc.
                            st.info(f"**Caption {i}:** {caption}")
                        
                        # Display metadata in two columns
                        col_a, col_b = st.columns(2)
                        # Left column: processing time
                        # st.metric displays number with label
                        # :.0f formatting = show as integer (no decimal places)
                        col_a.metric("Time", f"{data['processing_time_ms']:.0f}ms")
                        # Right column: original image dimensions
                        # data['image_size'] is tuple (width, height)
                        col_b.metric("Image Size", f"{data['image_size'][0]}×{data['image_size'][1]}")
                    # If request failed (not 200 status code)
                    else:
                        # Extract error message from API response
                        # response.json()['detail'] contains error explanation
                        st.error(f"❌ Error: {response.json()['detail']}")
                
                # Catch any Python exceptions (network errors, file errors, etc.)
                except Exception as e:
                    # Display error message (red box)
                    st.error(f"❌ Error: {str(e)}")
        # If no file uploaded, show hint
        else:
            st.info("👈 Upload an image to get started")


# ============ TAB 2: BATCH UPLOAD ============

# with tab2: all code inside is displayed in this tab
with tab2:
    # Tab subheading
    st.subheader("Upload Multiple Images")
    
    # File uploader for batch processing
    # type list: allowed file extensions
    # accept_multiple_files=True: allow selecting multiple files at once
    # key="batch": identifies this uploader
    uploaded_files = st.file_uploader(
        "Choose images",
        type=["jpg", "jpeg", "png", "gif", "webp"],
        accept_multiple_files=True,
        key="batch"
    )
    
    # Check if user uploaded any files
    if uploaded_files:
        # Display count of uploaded files
        # f-string: {variable_name} inserts value into string
        st.info(f"📁 {len(uploaded_files)} files selected")
        
        # Create collapsible checkbox for preview
        # st.checkbox returns True if checked, False if unchecked
        if st.checkbox("Show previews"):
            # Create 3 columns for preview grid layout
            # min(3, len(uploaded_files)): use 3 columns or fewer if less files
            cols = st.columns(min(3, len(uploaded_files)))
            
            # Loop through each uploaded file
            for idx, file in enumerate(uploaded_files):
                # Calculate which column to use
                # idx % 3: cycles through 0, 1, 2, 0, 1, 2, ... (wraps to next row)
                with cols[idx % 3]:
                    # Open file as PIL Image
                    image = Image.open(file)
                    # Display image preview
                    # file.name: original filename
                    st.image(image, caption=file.name, use_column_width=True)
        
        # Create button to generate captions for all files
        # key="gen_batch": identifies button
        if st.button("🚀 Generate All Captions", key="gen_batch"):
            # Create progress bar (shows 0-100% during processing)
            # st.progress returns progress bar object
            progress_bar = st.progress(0)
            # Initialize empty list for results
            results_list = []
            
            # Loop through each uploaded file
            for idx, file in enumerate(uploaded_files):
                # Use try-except to handle errors per file (doesn't stop other files)
                try:
                    # Calculate and update progress bar
                    # (idx + 1) / len(uploaded_files) = fraction complete (0.0 to 1.0)
                    progress = (idx + 1) / len(uploaded_files)
                    # Update progress bar display
                    progress_bar.progress(progress)
                    
                    # Get image bytes from uploaded file
                    image_bytes = file.getvalue()
                    # Prepare multipart form data with image
                    files = {"file": ("image.jpg", io.BytesIO(image_bytes))}
                    # Prepare URL parameters (all from sidebar settings)
                    params = {
                        # max_length: max tokens in caption
                        "max_length": max_length,
                        # temperature: randomness control
                        "temperature": temperature,
                        # top_p: sampling control
                        "top_p": top_p,
                        # num_captions: 1 per image in batch mode (faster)
                        "num_captions": 1,
                        # prompt: optional custom prompt
                        "prompt": prompt
                    }
                    
                    # Send API request to generate caption
                    response = requests.post(f"{API_URL}/caption", files=files, params=params)
                    
                    # Check if request was successful
                    if response.status_code == 200:
                        # Parse JSON response
                        data = response.json()
                        # Add to results list (first caption of the array)
                        results_list.append({
                            # filename: for identification in results
                            "filename": file.name,
                            # caption: generated description (take first one)
                            "caption": data["captions"][0],
                            # success flag: mark as successful
                            "success": True
                        })
                    # If request failed
                    else:
                        # Add error to results
                        results_list.append({
                            # filename: for identification
                            "filename": file.name,
                            # error: error message from API
                            "error": response.json()["detail"],
                            # success flag: mark as failed
                            "success": False
                        })
                
                # Catch any exception for this file
                except Exception as e:
                    # Add exception to results
                    results_list.append({
                        # filename: for identification
                        "filename": file.name,
                        # error: exception message
                        "error": str(e),
                        # success flag: mark as failed
                        "success": False
                    })
            
            # Display results section separator
            st.divider()
            # Results heading
            st.subheader("📊 Results")
            
            # Calculate how many files succeeded
            # sum(1 for r in results_list if r["success"]): count successful results
            successful = sum(1 for r in results_list if r["success"])
            # Display success metrics
            # f-string formats as "X/Y"
            st.metric("Successful", f"{successful}/{len(uploaded_files)}")
            
            # Loop through each result and display outcome
            for result in results_list:
                # Check if this result was successful
                if result["success"]:
                    # Display successful result in green box
                    st.success(f"✅ {result['filename']}: {result['caption']}")
                else:
                    # Display failed result in red box
                    st.error(f"❌ {result['filename']}: {result['error']}")

# ==================== FOOTER ====================

# Display horizontal line separator
st.divider()
# Footer text with attribution
st.markdown("🤖 Powered by Vision Transformer + GPT-2 | Streamlit + FastAPI")
st.markdown("🤖 Powered by CLIP + GPT-2 | Streamlit + FastAPI")

