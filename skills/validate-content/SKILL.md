---
name: validate_product_copy
description: Critically inspects descriptions for SEO length and corporate jargon.
---
# Instructions
Analyze the generated text. Fail validation if text contains forbidden marketing buzzwords ('revolutionary', 'game-changing') or description is under 100 characters. Return JSON format: {"passed": true/false, "feedback": "string"}.