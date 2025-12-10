"""
Prompt templates for medicine information extraction and generation.
"""

from typing import Dict, List


class PromptTemplates:
    """Collection of prompt templates for medicine information queries."""
    
    @staticmethod
    def medicine_identification_prompt(extracted_text: str, similar_medicines: List[Dict]) -> str:
        """
        Create prompt for identifying medicine from extracted text.
        
        Args:
            extracted_text: Text extracted from medicine image
            similar_medicines: List of similar medicines from vector search
            
        Returns:
            Formatted prompt
        """
        # Format similar medicines context
        context_parts = []
        for i, medicine in enumerate(similar_medicines[:3], 1):
            context_parts.append(f"""
Medicine {i}: {medicine.get('medicine_name', 'Unknown')}
- Generic Name: {medicine.get('generic_name', 'N/A')}
- Category: {medicine.get('category', 'N/A')}
- Description: {medicine.get('description', 'N/A')}
- Brand Names: {', '.join(medicine.get('brand_names', []))}
""")
        
        similar_context = '\n'.join(context_parts) if context_parts else "No similar medicines found in database."
        
        prompt = f"""You are a medical information assistant. Your task is to identify a medicine from the extracted text and provide comprehensive information about it.

**Extracted Text from Medicine Label:**
{extracted_text}

**Similar Medicines from Database:**
{similar_context}

**Instructions:**
1. Carefully analyze the extracted text to identify the medicine name
2. Match it with the most relevant medicine from the database
3. If an exact match isn't found, identify the closest match based on generic name or active ingredients
4. Provide detailed, accurate information about the identified medicine

**Please provide a response in the following format:**

## 🏥 Medicine Identification

**Medicine Name:** [Name]
**Generic Name:** [Generic Name]
**Category:** [Category]

## 📋 Description
[Detailed description of what this medicine is and how it works]

## 💊 Uses
[List the main uses and conditions this medicine treats]

## 📏 Dosage Information
[Provide dosage guidelines for different age groups]

## ⚠️ Side Effects
[List common and serious side effects]

## 🔔 Precautions and Warnings
[Important precautions, contraindications, and warnings]

## 📦 Storage
[Storage instructions]

**Important:** If you're not confident about the identification, clearly state that and provide the best possible information based on what you can determine from the text.
"""
        
        return prompt
    
    @staticmethod
    def medicine_query_prompt(query: str, medicine_context: List[Dict]) -> str:
        """
        Create prompt for answering specific medicine queries.
        
        Args:
            query: User's question
            medicine_context: Relevant medicine information
            
        Returns:
            Formatted prompt
        """
        # Format context
        context_parts = []
        for medicine in medicine_context[:3]:
            context_parts.append(f"""
Medicine: {medicine.get('medicine_name', 'Unknown')}
Generic: {medicine.get('generic_name', 'N/A')}
Description: {medicine.get('description', 'N/A')}
Uses: {', '.join(medicine.get('uses', [])[:3])}
""")
        
        context = '\n'.join(context_parts)
        
        prompt = f"""You are a knowledgeable medical information assistant. Answer the user's question based on the medicine information provided.

**Available Medicine Information:**
{context}

**User Question:**
{query}

**Instructions:**
- Provide accurate, helpful information based on the context
- If the context doesn't contain enough information, acknowledge this
- Be clear, concise, and use easy-to-understand language
- Include relevant warnings or precautions when appropriate
- Format your response in a readable way with proper sections

Please provide your answer:
"""
        
        return prompt
    
    @staticmethod
    def no_medicine_found_prompt(extracted_text: str) -> str:
        """
        Create prompt when no medicine is identified.
        
        Args:
            extracted_text: Text extracted from image
            
        Returns:
            Formatted prompt
        """
        prompt = f"""The following text was extracted from a medicine image, but no matching medicine was found in the database:

**Extracted Text:**
{extracted_text}

Please analyze this text and provide:
1. Any medicine names or generic names you can identify
2. Any dosage or strength information
3. Suggestions for what the user should do next (e.g., check the spelling, try a clearer photo, consult a pharmacist)

Be helpful and professional in your response.
"""
        
        return prompt
    
    @staticmethod
    def medicine_comparison_prompt(medicine_names: List[str], medicines_data: List[Dict]) -> str:
        """
        Create prompt for comparing multiple medicines.
        
        Args:
            medicine_names: List of medicine names to compare
            medicines_data: Data for each medicine
            
        Returns:
            Formatted prompt
        """
        medicines_info = []
        for data in medicines_data:
            medicines_info.append(f"""
**{data.get('medicine_name', 'Unknown')}**
- Generic: {data.get('generic_name', 'N/A')}
- Category: {data.get('category', 'N/A')}
- Uses: {', '.join(data.get('uses', [])[:3])}
- Side Effects: {', '.join(data.get('side_effects', [])[:3])}
""")
        
        context = '\n'.join(medicines_info)
        
        prompt = f"""Compare the following medicines and provide a clear, structured comparison:

{context}

Please provide:
1. **Similarities:** What these medicines have in common
2. **Differences:** Key differences in uses, side effects, or mechanisms
3. **Recommendations:** When each might be more appropriate
4. **Important Notes:** Any critical considerations

Format your response in clear sections with bullet points.
"""
        
        return prompt
    
    @staticmethod
    def medicine_interaction_prompt(medicine1: Dict, medicine2: Dict) -> str:
        """
        Create prompt for checking medicine interactions.
        
        Args:
            medicine1: First medicine data
            medicine2: Second medicine data
            
        Returns:
            Formatted prompt
        """
        prompt = f"""Analyze potential interactions between these two medicines:

**Medicine 1: {medicine1.get('medicine_name', 'Unknown')}**
- Generic: {medicine1.get('generic_name', 'N/A')}
- Category: {medicine1.get('category', 'N/A')}

**Medicine 2: {medicine2.get('medicine_name', 'Unknown')}**
- Generic: {medicine2.get('generic_name', 'N/A')}
- Category: {medicine2.get('category', 'N/A')}

Based on the medicine categories and known drug interactions, provide:
1. **Interaction Risk Level:** Low/Moderate/High
2. **Potential Interactions:** What could happen if taken together
3. **Recommendations:** Spacing, timing, or alternatives
4. **Disclaimer:** Remind user to consult healthcare provider

**Important:** This is general information only. Users should always consult their doctor or pharmacist.
"""
        
        return prompt
    
    @staticmethod
    def safety_disclaimer() -> str:
        """Get standard safety disclaimer text."""
        return """
---
**⚕️ Medical Disclaimer:**
This information is for educational purposes only and should not replace professional medical advice. Always consult your doctor, pharmacist, or healthcare provider before starting, stopping, or changing any medication.
"""


# Export templates
__all__ = ['PromptTemplates']