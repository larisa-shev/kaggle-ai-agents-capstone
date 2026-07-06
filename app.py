import os
import json
from pydantic import BaseModel, Field
from typing import List
from dotenv import load_dotenv
from google import genai
from google.genai import types
import server  # Directly calling MCP server tools for demonstration purposes

load_dotenv()

# Input validation acts as the first safety boundary.
# Invalid or malformed data is rejected before reaching the LLM.
class ProductInput(BaseModel):
    title: str = Field(..., min_length=2, max_length=100)
    brand: str = Field(...)
    category: str = Field(...)
    attributes: List[str]

# Initialize the Gemini client using the official SDK
client = genai.Client()


def run_onboarding_system(raw_input: dict):
    print("\n=== [STEP 1] Input Validation (Pydantic Guardrail) ===")

    try:
        validated_input = ProductInput(**raw_input)
        print("✓ Input successfully validated.")
    except Exception as e:
        print(f"✗ Input validation failed: {e}")
        return

    # Read the existing catalog through MCP so the model can infer
    # writing style dynamically instead of relying on static examples.
    print("\n=== [STEP 2] Reading Catalog via MCP ===")

    catalog_context = server.read_catalog()
    print("✓ Catalog context successfully loaded via MCP.")

    # Load instructions from Agent Skills
    with open("skills/generate-seo/SKILL.md", "r", encoding="utf-8") as f:
        seo_skill = f.read()

    with open("skills/validate-content/SKILL.md", "r", encoding="utf-8") as f:
        val_skill = f.read()

    # Safety limit to prevent infinite generator-validator loops
    MAX_RETRIES = 3
    retry_count = 0
    is_valid = False
    current_feedback = "Initial generation request."
    final_content = {}

    # Prevent infinite quality-review loops between the generator and validator.
    # Accept the best available version after reaching MAX_RETRIES.
    print("\n=== [STEP 3] Starting Multi-Agent Quality Loop ===")

    while not is_valid and retry_count < MAX_RETRIES:
        print(f"\n--- Validation Attempt #{retry_count + 1} ---")

        # Invoke the SEO Agent with catalog style inference
        gen_prompt = f"""
        You are the SEO Agent executing this skill:
        {seo_skill}

        Context from existing catalog (Infer and match style from here):
        {catalog_context}

        Target Item Input:
        Title: {validated_input.title}
        Brand: {validated_input.brand}
        Category: {validated_input.category}
        Attributes: {validated_input.attributes}

        Critic Feedback to fix: {current_feedback}

        Generate a JSON object containing EXACTLY these fields:
        1. 'seo_description' (rich HTML matching the catalog style)
        2. 'meta_title'
        3. 'tags' (array of strings)

        Return ONLY valid raw JSON. No markdown blocks.
        """

        response = client.models.generate_content(
            model="gemini-flash-latest",
            contents=gen_prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            ),
        )

        final_content = json.loads(response.text)

        # Invoke the Quality Validator Agent
        val_prompt = f"""
        You are the Quality Validator Agent executing this skill:
        {val_skill}

        Verify whether the generated content violates any constraints
        (buzzwords, formatting, length, etc.).

        Content:
        {json.dumps(final_content, ensure_ascii=False)}

        Return ONLY a JSON object:

        {{
          "passed": true/false,
          "feedback": "short reasoning"
        }}
        """

        val_response = client.models.generate_content(
            model="gemini-flash-latest",
            contents=val_prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            ),
        )

        validation_result = json.loads(val_response.text)

        if validation_result.get("passed") is True:
            print("✓ Quality Validator approved the generated content.")
            is_valid = True
        else:
            print(
                f"✗ Quality Validator rejected the content.\n"
                f"Feedback: {validation_result.get('feedback')}"
            )

            current_feedback = validation_result.get("feedback")
            retry_count += 1

    if not is_valid:
        print(
            "\n⚠️ Maximum retry limit reached. "
            "Proceeding with the best available version."
        )

    # Assemble the final product record
    complete_product = {
        "title": validated_input.title,
        "brand": validated_input.brand,
        "category": validated_input.category,
        "attributes": validated_input.attributes,
        **final_content,
    }

    print("\n=== [STEP 4] Saving Product via MCP ===")

    mcp_save_response = server.save_product(
        json.dumps(complete_product, ensure_ascii=False)
    )

    print(mcp_save_response)


if __name__ == "__main__":
    # Example payload for local testing
    new_item_payload = {
        "title": "Ultra Wireless Gaming Mouse G20",
        "brand": "RazerTech",
        "category": "Accessories",
        "attributes": [
            "16000 DPI",
            "Wireless",
            "Ergonomic Lightweight",
        ],
    }

    run_onboarding_system(new_item_payload)