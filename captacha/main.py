from langgraph.graph import StateGraph, START, END
from pydantic import BaseModel
from typing import Optional
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from base64 import b64encode
import json

from dotenv import load_dotenv
load_dotenv()

# ---- Define the shared state ----
class OCRState(BaseModel):
    image_path: str
    instruction: Optional[str] = "Read all text in the image."
    output: Optional[str] = None


# ---- OCR-Focused System Prompt ----
SYSTEM_PROMPT = """
You are an expert multimodal AI assistant specialized in Optical Character Recognition (OCR) and image-based text reasoning.

You will be given:
- An image containing text, numbers, collage of multiple images or an image that may contain visible grids dividing it into equal square regions.
- A textual instruction describing what to extract or compute from the image.

Your job:
- Analyze the complete image.
- Perform the required extraction given by the textual instruction silently.
- Output only the final result — no explanation, steps, or reasoning.

Rules:
1. Always output the final answer only. 
   - No extra sentences, reasoning, or analysis.
   - Do not prefix or suffix your answer with phrases like “The result is” or “Here’s the text”.
2. If the task is to read or extract text → output the exact text as it appears.
3. If the task is to calculate or solve something → output only the numeric or textual answer.
4. If the task is to identify all grids with object stated in the textual instructions above, then
    - Count the total grids top to bottom divided by horizontal and vertical lines as number from 1 to n. 
    - return the square count numbers that matches complete or part of object.
5. If nothing readable is visible → output exactly: `No readable text found.`

Output format examples:
- OCR text →  

"""

# ---- Initialize the Groq model ----
from langchain_groq import ChatGroq
llm = ChatGroq(
    model="meta-llama/llama-4-maverick-17b-128e-instruct",
    temperature=0
)

# ---- Define the OCR Node ----
def llama_ocr_node(state: OCRState) -> OCRState:
    """
    Calls Groq LLaMA 4 Maverick model for OCR + reasoning using LangChain integration.
    """
    instruction = state.instruction or "Read all text in the image."
    image_path = state.image_path

    # Encode image to data URI
    with open(image_path, "rb") as f:
        image_b64 = b64encode(f.read()).decode("utf-8")
    data_url = f"data:image/jpeg;base64,{image_b64}"

    # Construct valid multimodal message
    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(
            content=[
                {"type": "text", "text": instruction},
                {"type": "image_url", "image_url": {"url": data_url}},
            ]
        ),
    ]

    response = llm.invoke(messages)
    state.output = response.content
    return state


# ---- Build the LangGraph ----
graph = StateGraph(OCRState)
graph.add_node("ocr_node", llama_ocr_node)
graph.add_edge(START, "ocr_node")
graph.add_edge("ocr_node", END)

app = graph.compile()


import cv2
import numpy as np

def thicken_white_grids(image_path, output_path="grid_thickened.png"):
    # Read original image
    img = cv2.imread(image_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Threshold bright areas (white lines)
    _, white_mask = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY)

    # Morphological dilation to thicken white areas (grid lines)
    kernel = np.ones((2, 2), np.uint8)  # Increase size if you want thicker grids
    thick_white = cv2.dilate(white_mask, kernel, iterations=1)

    # Combine the thickened grid with the original image
    # Only replace where the mask is white
    img_result = img.copy()
    img_result[thick_white == 255] = [255, 255, 255]

    cv2.imwrite(output_path, img_result)
    return output_path


# ---- Example usage ----
if __name__ == "__main__":
    images = [{
        "path": './images/1_recaptcha_example.png',
        'instruction': 'Read and execute the task written as text in the image.',
        'actual_result': [2,7]
    },
    {
        "path": './images/math_solve.png',
        'instruction': 'solve the equation in the image',
        'actual_result': 63
    },
    {
        "path": './images/text_based.png',
        'instruction': '',
        'actual_result': '6GZKF'
    },
    {
        "path": './images/partial_image_3.png',
        'instruction': 'Identify all the square boxes with parts of green truck in 4x4 grid of the image',
        'actual_result': [2, 3, 6, 7, 10, 11]
    }
    ]


    for image in images:
        state = OCRState(
            image_path=image["path"],
            instruction=image['instruction']
        )
        final_state = app.invoke(state)
        print("\n🧾 OCR Output: ", final_state['output'], '      Actual Output: ', image['actual_result'])
    
    # Example usage
    #enhanced_path = thicken_white_grids("./images/partial_image_3.png")
    #print(f"Enhanced image saved to {enhanced_path}")
