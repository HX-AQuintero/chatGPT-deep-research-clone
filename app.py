import streamlit as st
import os
import json
from openai import OpenAI
from dotenv import load_dotenv, find_dotenv

# Load environment variables
load_dotenv(find_dotenv(), override=True)

# Define the model inputs (exact same as original)
MODEL = 'gpt-4.1'
MODEL_MINI = 'gpt-4.1-mini'
TOOLS = [{ "type": "web_search" }]

# Developer message definition (exact same as original)
developer_message = """
You are an expert Deep Researcher.
You provide complete and in depth research to the user.
"""

def main():
    st.set_page_config(
        page_title="Deep Research Clone",
        page_icon="🔍",
        layout="wide"
    )
    
    st.title("🔍 Deep Research Clone")
    st.markdown("**An AI-powered research assistant that provides comprehensive, in-depth research on any topic.**")
    
    # Initialize OpenAI client (will be set in API key step)
    client = None
    
    # Initialize session state
    if 'step' not in st.session_state:
        st.session_state.step = 'api_key'
    
    # Main flow following the original program structure
    if st.session_state.step == 'api_key':
        show_api_key_step()
    elif st.session_state.step == 'topic':
        show_topic_step()
    elif st.session_state.step == 'questions':
        show_questions_step()
    elif st.session_state.step == 'research':
        show_research_step()
    elif st.session_state.step == 'report':
        show_report_step()

def show_api_key_step():
    """Step 0: API Key Input"""
    st.header("🔑 Step 1: OpenAI API Key")
    st.markdown("**Please enter your OpenAI API key to start:**")
    
    # Check if API key is already in session state
    api_key = st.session_state.get('api_key', '')
    
    # Allow users to input their own API key
    api_key = st.text_input(
        "OpenAI API Key:",
        value=api_key,
        type="password",
        placeholder="sk-...",
        help="Enter your OpenAI API key. You can get one from https://platform.openai.com/api-keys"
    )
    
    if not api_key:
        st.info("🔑 **How to get your API key:**")
        st.markdown("""
        1. Go to [OpenAI Platform](https://platform.openai.com/api-keys)
        2. Sign in or create an account
        3. Click "Create new secret key"
        4. Copy the key and paste it above
        """)
        st.stop()
    
    # Validate API key format
    if not api_key.startswith('sk-'):
        st.error("❌ Invalid API key format. Please enter a valid OpenAI API key that starts with 'sk-'")
        st.stop()
    
    # Store API key in session state and create client
    st.session_state.api_key = api_key
    st.session_state.client = OpenAI(api_key=api_key)
    
    if st.button("Continue to Research Topic →"):
        st.session_state.step = 'topic'
        st.rerun()

def show_topic_step():
    """Step 2: Request the topic of research (exact same as original)"""
    st.header("Step 2: Research Topic")
    st.markdown("**Please enter the research topic:**")
    
    topic = st.text_input(
        "Research Topic:",
        placeholder="e.g., Climate change impacts on agriculture",
        key="topic_input"
    )
    
    if st.button("Start Research", disabled=not topic):
        if topic:
            st.session_state.topic = topic
            st.session_state.step = 'questions'
            st.rerun()

def show_questions_step():
    """Step 3: LLM asks questions (exact same as original)"""
    st.header("Step 3: Clarifying Questions")
    st.markdown(f"**Research Topic:** {st.session_state.topic}")
    
    # Get client from session state
    client = st.session_state.client
    
    # Define the prompt to clarify (exact same as original)
    prompt_to_clarify = f"""
    Ask 5 numbered clarifying questions to the user about the topic: {st.session_state.topic}.
    The goal of the questions is to understand the intended purpose of the research.
    Reply only with the questions
    """
    
    if 'questions' not in st.session_state:
        with st.spinner("Generating clarifying questions..."):
            # Get the OpenAI API to ask 5 clarifying questions (exact same as original)
            clarify = client.responses.create(
                model=MODEL_MINI,
                input=prompt_to_clarify,
                instructions=developer_message
            )
            
            # Get the questions (exact same as original)
            questions_text = clarify.output[0].content[0].text
            questions = [q.strip() for q in questions_text.split('\n') if q.strip()]
            st.session_state.questions = questions
            st.session_state.clarify_id = clarify.id
    
    # Display questions and collect answers
    st.markdown("**Please answer these questions:**")
    answers = []
    
    for i, question in enumerate(st.session_state.questions):
        st.markdown(f"**Question: {question}**")
        answer = st.text_area(
            f"Your Answer:",
            value="",
            placeholder="Type your answer here...",
            key=f"answer_{i}",
            label_visibility="collapsed"
        )
        answers.append(answer)
        st.markdown("---")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        if st.button("← Back to Topic"):
            st.session_state.step = 'topic'
            st.rerun()
    
    with col2:
        all_answered = all(answer.strip() for answer in answers)
        if st.button("Continue to Research →", disabled=not all_answered):
            st.session_state.answers = answers
            st.session_state.step = 'research'
            st.rerun()

def show_research_step():
    """Step 4: Web searches and research (exact same as original)"""
    st.header("Step 4: Research Execution")
    
    # Get client from session state
    client = st.session_state.client
    
    if 'goal' not in st.session_state:
        with st.spinner("Generating research plan..."):
            # Write the prompt_goals prompt (exact same as original)
            prompt_goals = f"""
            Using the user answers {st.session_state.answers} to the questions {st.session_state.questions}, write a goal sentence and 5 web search queries for the research about {st.session_state.topic}
            Output: A json list of the goal and the 5 web queries that will reach it.
            Format: {{"goal": "...", "queries": ["q1", ...]}}
            """
            
            # Use the responses API (exact same as original)
            goal_and_queries = client.responses.create(
                model=MODEL,
                input=prompt_goals,
                previous_response_id=st.session_state.clarify_id,
                instructions=developer_message
            )
            
            # Formatting and loading as JSON (exact same as original)
            plan = json.loads(goal_and_queries.output[0].content[0].text)
            
            # Store the goal and queries (exact same as original)
            st.session_state.goal = plan["goal"]
            st.session_state.queries = plan["queries"]
            st.session_state.goal_and_queries_id = goal_and_queries.id
    
    st.markdown(f"**Research Goal:** {st.session_state.goal}")
    
    # Show research queries
    with st.expander("Research Queries", expanded=False):
        for i, query in enumerate(st.session_state.queries):
            st.write(f"{i+1}. {query}")
    
    # Build the function for the web searches (exact same as original)
    def run_search(q):
        web_search = client.responses.create(
            model=MODEL,
            input=f"search: {q}",
            instructions=developer_message,
            tools=TOOLS
        )
        return {
            "query": q,
            "resp_id": web_search.output[1].id,
            "research_output": web_search.output[1].content[0].text,
            "raw_data": web_search.output[1].content[0].text,  # Preserve raw data
            "search_timestamp": str(web_search.created_at) if hasattr(web_search, 'created_at') else None
        }
    
    # Create a function that evaluates the outcome (exact same as original)
    def evaluate(collected):
        review = client.responses.create(
            model=MODEL,
            input=[
                {"role": "developer", "content": f"Research goal: {st.session_state.goal}"},
                {"role": "assistant", "content": json.dumps(collected)},
                {"role": "user", "content": "Does this information will fully satisfy the goal? Answer Yes or No only."}
            ],
            instructions=developer_message
        )
        return "yes" in review.output[0].content[0].text.lower()
    
    # Conduct research (exact same logic as original)
    if 'collected' not in st.session_state:
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        with st.spinner("Conducting research..."):
            collected = []
            queries = st.session_state.queries
            iteration = 0
            max_iterations = 3  # Prevent infinite loops
            
            while iteration < max_iterations:
                # Run searches for current queries
                for i, query in enumerate(queries):
                    current_total = len(collected) + i + 1
                    max_total = len(queries) * (iteration + 1)
                    progress = min(current_total / max_total, 1.0)  # Ensure progress doesn't exceed 1.0
                    progress_bar.progress(progress)
                    status_text.text(f"Searching: {query[:50]}... ({current_total}/{max_total})")
                    
                    search_result = run_search(query)
                    collected.append(search_result)
                
                # Check if we have enough information
                if evaluate(collected):
                    break
                
                # If no: perform 5 more questions (exact same as original)
                try:
                    more_searches = client.responses.create(
                        model=MODEL,
                        input=[
                            {"role": "assistant", "content": f"Current data: {json.dumps(collected)}"},
                            {"role": "user", "content": f"This has not met the goal: {st.session_state.goal}. Write 5 other web searches to achieve the goal"}
                        ],
                        instructions=developer_message,
                        previous_response_id=st.session_state.goal_and_queries_id
                    )
                    queries = json.loads(more_searches.output[0].content[0].text)
                    iteration += 1
                except (json.JSONDecodeError, KeyError):
                    break
            
            st.session_state.collected = collected
    
    # Show research results
    st.subheader("Research Results")
    for i, data in enumerate(st.session_state.collected):
        with st.expander(f"Search {i+1}: {data['query']}", expanded=False):
            st.markdown(data['research_output'])
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        if st.button("← Back to Questions"):
            st.session_state.step = 'questions'
            st.rerun()
    
    with col2:
        if st.button("Generate Report →"):
            st.session_state.step = 'report'
            st.rerun()

def show_report_step():
    """Step 5: Write the final report (exact same as original)"""
    st.header("Step 5: Final Report")
    
    # Get client from session state
    client = st.session_state.client
    
    if 'final_report' not in st.session_state:
        with st.spinner("Generating comprehensive report..."):
            # Enhanced prompt for a more detailed and enriched report
            enhanced_prompt = f"""
            Write a comprehensive, detailed, and enriched research report about: {st.session_state.goal}
            
            Requirements:
            1. **Structure**: Include Executive Summary, Introduction, Main Findings, Analysis, Conclusions, and Recommendations
            2. **Depth**: Provide thorough analysis with multiple perspectives and viewpoints
            3. **Code Blocks**: If any code examples, technical implementations, or algorithms are mentioned, include them in proper code blocks with syntax highlighting
            4. **Images**: If any diagrams, charts, or visual elements are referenced, describe them in detail and suggest where they should be placed
            5. **Citations**: Use inline citations [n] and append a comprehensive reference list
            6. **Enrichment**: Add relevant examples, case studies, best practices, and practical applications
            7. **Completeness**: Ensure no important information is lost - be exhaustive in coverage
            8. **Professional Format**: Use proper markdown formatting with headers, lists, tables, and emphasis
            9. **Actionable Insights**: Provide concrete recommendations and next steps
            10. **Technical Details**: Include specific technical details, methodologies, and implementation guidance where relevant
            
            Make this report as comprehensive, detailed, and valuable as possible. Preserve all technical information, code examples, and visual elements in a well-structured format.
            """
            
            # Use the responses API with enhanced prompt
            report = client.responses.create(
                model=MODEL,
                input=[
                    {
                        "role": "developer", 
                        "content": enhanced_prompt
                    },
                    {"role": "assistant", "content": json.dumps(st.session_state.collected)}
                ],
                instructions=developer_message
            )
            
            # Second pass: Enrich the report with additional analysis and insights
            enrichment_prompt = f"""
            Take this research report and enhance it further:
            
            {report.output[0].content[0].text}
            
            Additional enhancements needed:
            1. **Add Implementation Examples**: Include practical code examples, step-by-step guides, or implementation details
            2. **Visual Elements**: Describe any charts, diagrams, or visual representations that would enhance understanding
            3. **Case Studies**: Add relevant real-world examples or case studies
            4. **Technical Deep Dive**: Expand on technical concepts with detailed explanations
            5. **Best Practices**: Include industry best practices and recommendations
            6. **Future Trends**: Add insights about future developments and trends
            7. **Risk Analysis**: Include potential challenges, limitations, and mitigation strategies
            8. **Resource Links**: Add links to additional resources, tools, and references
            9. **Action Plan**: Create a detailed action plan or roadmap for implementation
            10. **Metrics & KPIs**: Include relevant metrics, measurements, and success indicators
            
            Make the report even more comprehensive and actionable. Preserve all existing content while adding substantial value.
            """
            
            # Second pass to enrich the report
            enriched_report = client.responses.create(
                model=MODEL,
                input=[
                    {
                        "role": "developer", 
                        "content": enrichment_prompt
                    }
                ],
                instructions=developer_message
            )
            
            st.session_state.final_report = enriched_report.output[0].content[0].text
    
    st.markdown("### Research Report")
    st.markdown(st.session_state.final_report)
    
    # Format selection
    st.markdown("---")
    st.markdown("### 📄 Download Options")
    
    # Create columns for format selection
    col1, col2, col3, col4 = st.columns([1, 1, 1, 1])
    
    with col1:
        if st.button("← Back to Research"):
            st.session_state.step = 'research'
            st.rerun()
    
    with col2:
        if st.button("Start New Research"):
            # Clear all session state except API key
            api_key = st.session_state.get('api_key', '')
            client = st.session_state.get('client', None)
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.session_state.api_key = api_key
            st.session_state.client = client
            st.session_state.step = 'api_key'
            st.rerun()
    
    # Download options
    with col3:
        # Download as Markdown
        st.download_button(
            label="📝 Download as Markdown",
            data=st.session_state.final_report,
            file_name=f"research_report_{st.session_state.topic.replace(' ', '_')}.md",
            mime="text/markdown",
            help="Download as Markdown file (.md)"
        )
    
    with col4:
        # Download as TXT
        st.download_button(
            label="📄 Download as TXT",
            data=st.session_state.final_report,
            file_name=f"research_report_{st.session_state.topic.replace(' ', '_')}.txt",
            mime="text/plain",
            help="Download as plain text file (.txt)"
        )
    
    # PDF download option (requires additional processing)
    st.markdown("---")
    st.markdown("### 🎨 Advanced Download Options")
    
    # Add PDF conversion option
    if st.button("📊 Download as PDF", help="Convert report to PDF format"):
        try:
            # Import required libraries for PDF conversion
            import io
            from reportlab.lib.pagesizes import letter
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import inch
            from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
            
            # Create PDF buffer
            buffer = io.BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=letter)
            story = []
            
            # Get styles
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=16,
                spaceAfter=30,
                alignment=TA_CENTER
            )
            heading_style = ParagraphStyle(
                'CustomHeading',
                parent=styles['Heading2'],
                fontSize=14,
                spaceAfter=12,
                spaceBefore=12
            )
            normal_style = ParagraphStyle(
                'CustomNormal',
                parent=styles['Normal'],
                fontSize=11,
                spaceAfter=6,
                alignment=TA_JUSTIFY
            )
            
            # Add title
            story.append(Paragraph(f"Research Report: {st.session_state.topic}", title_style))
            story.append(Spacer(1, 20))
            
            # Add goal
            story.append(Paragraph("Research Goal:", heading_style))
            story.append(Paragraph(st.session_state.goal, normal_style))
            story.append(Spacer(1, 20))
            
            # Process the report content
            lines = st.session_state.final_report.split('\n')
            for line in lines:
                line = line.strip()
                if not line:
                    story.append(Spacer(1, 6))
                    continue
                
                # Handle different markdown elements
                if line.startswith('# '):
                    # Main heading
                    story.append(Paragraph(line[2:], title_style))
                elif line.startswith('## '):
                    # Sub heading
                    story.append(Paragraph(line[3:], heading_style))
                elif line.startswith('### '):
                    # Sub sub heading
                    story.append(Paragraph(line[4:], heading_style))
                elif line.startswith('**') and line.endswith('**'):
                    # Bold text
                    bold_style = ParagraphStyle(
                        'Bold',
                        parent=normal_style,
                        fontName='Helvetica-Bold'
                    )
                    story.append(Paragraph(line[2:-2], bold_style))
                elif line.startswith('```'):
                    # Code block - skip the opening and closing markers
                    continue
                elif line.startswith('`') and line.endswith('`'):
                    # Inline code
                    code_style = ParagraphStyle(
                        'Code',
                        parent=normal_style,
                        fontName='Courier',
                        fontSize=10,
                        leftIndent=20
                    )
                    story.append(Paragraph(line[1:-1], code_style))
                else:
                    # Regular text
                    story.append(Paragraph(line, normal_style))
            
            # Build PDF
            doc.build(story)
            buffer.seek(0)
            
            # Download PDF
            st.download_button(
                label="✅ PDF Ready - Click to Download",
                data=buffer.getvalue(),
                file_name=f"research_report_{st.session_state.topic.replace(' ', '_')}.pdf",
                mime="application/pdf"
            )
            
        except ImportError:
            st.error("❌ PDF conversion requires additional libraries. Please install: `pip install reportlab`")
            st.info("For now, you can download as Markdown or TXT format.")
        except Exception as e:
            st.error(f"❌ Error generating PDF: {str(e)}")
            st.info("Please try downloading as Markdown or TXT format instead.")

if __name__ == "__main__":
    main()
