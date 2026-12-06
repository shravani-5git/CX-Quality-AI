# CX Quality AI — Customer Support Conversation Evaluator

An AI-powered application that evaluates customer support conversations using Google Gemini and provides actionable feedback to improve customer experience and agent performance.

## Features

- **Multi-dimensional Evaluation:** Evaluates conversations across five parameters:
  - Empathy
  - Professionalism
  - Communication Clarity
  - Issue Resolution
  - Active Listening
- **Performance Scoring:** Generates individual scores and an overall score out of 100.
- **AI-Powered Feedback:** Provides explanations, evidence, and improvement suggestions for each parameter.
- **Improved Response Generation:** Suggests a more effective customer support response.
- **Visual Analytics:** Displays evaluation results using an interactive radar chart.
- **PDF Reports:** Generates downloadable evaluation reports.

## Tech Stack

- Python
- Streamlit
- Google Gemini API
- Pydantic
- Plotly
- Pandas
- ReportLab

## Project Structure

```text
CX-Quality-AI/
├── app.py
├── support_evaluator.py
├── pdf_report.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Run Locally

1. Clone the repository:

   ```bash
   git clone https://github.com/YOUR-USERNAME/CX-Quality-AI.git
   cd CX-Quality-AI
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv venv
   ```

   Windows PowerShell:

   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Create a `.env` file in the project directory and add your Gemini API key:

   ```text
   GEMINI_API_KEY=your_api_key_here
   ```

5. Run the application:

   ```bash
   streamlit run app.py
   ```

## Security

Keep your API key private. Never commit your `.env` file or expose API keys in source code.

## Future Improvements

- Conversation history and evaluation tracking
- Comparative analysis across multiple support conversations
- Additional evaluation metrics and reporting options