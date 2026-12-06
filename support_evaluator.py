
import os
import json
from urllib import response
from urllib import response
from pydantic import BaseModel, Field

from dotenv import load_dotenv
from google import genai

# Load environment variables
load_dotenv()


class EvaluationCriteria(BaseModel):
    score: int = Field(ge=0, le=10)
    evidence: str
    explanation: str
    suggestion: str


class EvaluationResult(BaseModel):
    empathy: EvaluationCriteria
    professionalism: EvaluationCriteria
    communication_clarity: EvaluationCriteria
    issue_resolution: EvaluationCriteria
    active_listening: EvaluationCriteria

    overall_feedback: str
    weaknesses: list[str]
    improved_response: str

class SupportEvaluator:

    def __init__(self):
        """Initialize Gemini API connection."""

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            try:
                import streamlit as st
                api_key = st.secrets.get("GEMINI_API_KEY")
            except Exception:
                api_key = None

        if not api_key:
            raise ValueError("Gemini API key not found. Configure GEMINI_API_KEY.")
        
        self.client = genai.Client(api_key=api_key)

        # We'll verify the model name with the available API models.
        self.model = "gemini-3.5-flash-lite"

    def test_connection(self):
        """Test whether Gemini is responding."""

        response = self.client.models.generate_content(
            model=self.model,
            contents="Reply with exactly: CX Quality AI connection successful!"
        )

        return response.text

    
    def evaluate_conversation(self, conversation):

        
        prompt = f"""
        You are an experienced Customer Support Quality Assurance (QA) evaluator.

        Your task is to evaluate the performance of a customer support agent
        based ONLY on the conversation provided.

        IMPORTANT EVALUATION RULES:
        - Evaluate ONLY the customer support agent, never the customer.
        - Identify which messages belong to the customer and which belong to the agent.
        - Do not reward an agent merely for being polite if they fail to address
        the customer's actual problem.
        - Judge the agent using evidence from the conversation only.
        - Do not assume that an issue was resolved unless the conversation supports it.
        - Never assume the agent has access to customer accounts, billing systems,
        payment records, internal tools, or other company resources unless explicitly
        established in the conversation.
        - Never assume the agent has authority to issue refunds, replace products,
        activate accounts, create tickets, escalate cases, or contact other teams.
        - Never invent company policies, procedures, contact details, URLs, refund
        timelines, or service commitments.        
        - If the conversation is not clearly a customer-support interaction,
        explain the lack of relevant evidence and avoid making unsupported claims.

        CUSTOMER SUPPORT CONVERSATION:
        {conversation}

        Evaluate the agent on these five parameters:

        1. Empathy:
        Did the agent acknowledge the customer's emotions, frustration,
        inconvenience, or concerns?

        2. Professionalism:
        Was the agent polite, respectful, patient, and professional
        throughout the interaction?

        3. Communication Clarity:
        Did the agent communicate clearly, use understandable language,
        and explain the next steps properly?

        4. Issue Resolution:
        Did the agent understand the problem, provide relevant troubleshooting
        or a suitable solution, and explain what should happen next?
        Do not assume the issue was resolved without evidence.

        5. Active Listening:
        Did the agent understand the customer's actual concern, consider
        the information already provided, and avoid repetitive or generic replies?

        SCORING GUIDELINES:

        Give each parameter an integer score between 0 and 10.

        Use these score ranges consistently:

        - 0–2: Very poor. The agent completely failed or showed seriously
        inappropriate behaviour in this area.
        - 3–4: Poor. Major gaps are present and the agent's response was inadequate.
        - 5–6: Average. Some requirements were met, but noticeable improvements
        are needed.
        - 7–8: Good. The agent performed well, with only minor gaps.
        - 9–10: Excellent. The agent demonstrated consistently strong performance
        with clear supporting evidence.

        Additional scoring rules:
        - Be fair, objective, and consistent.
        - Do not automatically assign high scores.
        - A polite response does not mean the issue was resolved.
        - A generic response should not receive a high active-listening score.
        - A solution that does not address the customer's actual problem
        should receive a low issue-resolution score.
        - Base every score on the available conversation.
        - If evidence is insufficient, clearly mention that in the explanation
        and do not assume positive performance.
        - Give partial credit when the agent demonstrates some positive behaviour,
        even if the behaviour is incomplete.
        - Do not assign zero simply because the agent did not fully resolve an issue.
        - Distinguish between acknowledging a concern, understanding it, and
        actually resolving it.
        - For active listening, recognise relevant questions and accurate
        acknowledgements, even when the overall interaction is inadequate.

        EVIDENCE REQUIREMENTS:
        For each parameter:
        - Provide an exact quotation from the agent's message when available.
        - Do not create or modify quotations.
        - If no relevant quotation exists, write:
        "No clear supporting evidence found in the conversation."

        For each parameter, provide:
        - score: Integer from 0 to 10.
        - evidence: Exact quotation from the agent, if available.
        - explanation: Why the agent received this score.
        - suggestion: A specific and actionable way to improve.

        ALSO PROVIDE:

        - overall_feedback: A concise summary of the agent's performance,
        including strengths and weaknesses.

        - weaknesses: A list of the main areas requiring improvement.
        Include only weaknesses supported by the conversation.

        - improved_response: Write a better version of the agent's response.

        STRICT RULES FOR IMPROVED RESPONSE:
        - Do not invent capabilities, system access, permissions, or authority.
        - Do not promise refunds, replacements, account activation, ticket creation,
        escalation, callbacks, or follow-ups unless explicitly supported.
        - Do not invent refund timelines, processing periods, policies, or links.
        - Do not claim that the agent has checked or verified information
        that was not checked in the original conversation.
        - Preserve any limitations explicitly stated by the original agent.
        - Improve the agent's empathy, clarity, listening, and professionalism
        without changing the facts.
        - If the agent cannot directly resolve the issue, acknowledge the limitation
        and suggest a reasonable next step supported by the conversation.
        - If no verified next step is available, ask the customer for relevant
        information or explain that the appropriate support channel needs to
        be confirmed.
        - Never create false expectations for the customer.
        - Do not introduce additional process conditions or assumptions,
        even if they sound like standard industry practices.
        - Preserve the exact level of certainty and information available
        in the original conversation.
        - Do not assume that a suggested website page contains specific
        information unless the conversation explicitly confirms it.
        - When details are unknown, clearly communicate that they need
        to be verified rather than presenting them as facts.

        OUTPUT REQUIREMENTS:
        - Return valid JSON only.
        - Do not include Markdown, code fences, or additional text.
        - Use exactly these keys:
        empathy, professionalism, communication_clarity, issue_resolution,
        active_listening, overall_feedback, weaknesses, improved_response.
        - Each evaluation parameter must contain:
        score, evidence, explanation, suggestion.
        """


        # Generate structured output using the Pydantic schema
        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config={
                "response_mime_type": "application/json",
                "response_schema": EvaluationResult
            }
        )

        # Get Gemini's parsed response
        result = response.parsed
        

        # Fallback: parse the raw JSON if needed
        if result is None:
            if not response.text:
                raise ValueError("Gemini returned an empty response.")

            result = json.loads(response.text)

        # Handle a Pydantic model returned directly
        if isinstance(result, EvaluationResult):
            return result

        # Handle a list containing a single response object
        if isinstance(result, list):
            if len(result) == 1 and isinstance(result[0], dict):
                result = result[0]
            else:
                raise ValueError(
                    "Gemini returned an unexpected list structure."
                )

        # Ensure the response is a dictionary
        if not isinstance(result, dict):
            raise ValueError(
                f"Expected a JSON object, received {type(result).__name__}."
            )

        # Handle nested evaluation parameters
        if "parameters" in result:
            parameters = result.pop("parameters")

            if not isinstance(parameters, dict):
                raise ValueError(
                    "The parameters field must contain a JSON object."
                )

            result = {**parameters, **result}

        # Validate using Pydantic
        validated_result = EvaluationResult.model_validate(result)

        return validated_result

        

        

    def calculate_overall_score(self, result):

        scores = [
            result.empathy.score,
            result.professionalism.score,
            result.communication_clarity.score,
            result.issue_resolution.score,
            result.active_listening.score
        ]

        overall_score = (sum(scores) / len(scores)) * 10

        return round(overall_score, 2)

if __name__ == "__main__":

    evaluator = SupportEvaluator()

    sample_conversation = """
    Customer: My internet has stopped working since yesterday.
    I contacted support twice, but nobody has helped me.
    This is very frustrating!

    Agent: Please restart your router.
    If it still doesn't work, contact us again.
    """

    result = evaluator.evaluate_conversation(sample_conversation)
    print("Evaluation result:", result)
    overall_score = evaluator.calculate_overall_score(result)

    print("\nCUSTOMER SUPPORT EVALUATION")
    print("---------------------------")

    print("\nOverall Score:", overall_score, "/100")

    print("\nDetailed Evaluation:")
    print(result.model_dump_json(indent=4))


