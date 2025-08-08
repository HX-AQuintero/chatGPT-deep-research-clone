"""Core Deep Research functionality."""

import json
from openai import OpenAI
from .config import MODEL, MODEL_MINI, TOOLS, DEVELOPER_MESSAGE


class DeepResearcher:
    """Main class for conducting deep research using OpenAI's API."""
    
    def __init__(self):
        """Initialize the DeepResearcher with OpenAI client."""
        self.client = OpenAI()
    
    def generate_clarifying_questions(self, topic):
        """Generate 5 clarifying questions about the research topic.
        
        Args:
            topic (str): The research topic
            
        Returns:
            list: List of clarifying questions
        """
        prompt_to_clarify = f"""
        Ask 5 numbered clarifying questions to the user about the topic: {topic}.
        The goal of the questions is to understand the intended purpose of the research.
        Reply only with the questions
        """
        
        clarify_response = self.client.responses.create(
            model=MODEL_MINI,
            input=prompt_to_clarify,
            instructions=DEVELOPER_MESSAGE
        )
        
        questions_text = clarify_response.output[0].content[0].text
        questions = [q.strip() for q in questions_text.split('\n') if q.strip()]
        
        return questions
    
    def generate_research_plan(self, topic, questions, answers):
        """Generate research goal and queries based on user answers.
        
        Args:
            topic (str): The research topic
            questions (list): List of clarifying questions
            answers (list): List of user answers
            
        Returns:
            tuple: (goal, queries) where goal is string and queries is list
        """
        prompt_goals = f"""
        Using the user answers {answers} to the questions {questions}, write a goal sentence and 5 web search queries for the research about {topic}
        Output: A json list of the goal and the 5 web queries that will reach it.
        Format: {{"goal": "...", "queries": ["q1", ...]}}
        """
        
        goal_and_queries_response = self.client.responses.create(
            model=MODEL,
            input=prompt_goals,
            instructions=DEVELOPER_MESSAGE
        )
        
        plan = json.loads(goal_and_queries_response.output[0].content[0].text)
        
        return plan["goal"], plan["queries"]
    
    def run_search(self, query):
        """Execute a single web search query.
        
        Args:
            query (str): The search query
            
        Returns:
            dict: Search result with query, response_id, and research_output
        """
        web_search = self.client.responses.create(
            model=MODEL,
            input=f"search: {query}",
            instructions=DEVELOPER_MESSAGE,
            tools=TOOLS
        )
        
        return {
            "query": query,
            "resp_id": web_search.output[1].id,
            "research_output": web_search.output[1].content[0].text
        }
    
    def evaluate_research_completeness(self, goal, collected_data):
        """Evaluate if collected research data satisfies the research goal.
        
        Args:
            goal (str): The research goal
            collected_data (list): List of collected research data
            
        Returns:
            bool: True if research is complete, False otherwise
        """
        review = self.client.responses.create(
            model=MODEL,
            input=[
                {"role": "developer", "content": f"Research goal: {goal}"},
                {"role": "assistant", "content": json.dumps(collected_data)},
                {"role": "user", "content": "Does this information will fully satisfy the goal? Answer Yes or No only."}
            ],
            instructions=DEVELOPER_MESSAGE
        )
        
        return "yes" in review.output[0].content[0].text.lower()
    
    def generate_additional_queries(self, goal, collected_data, previous_response_id=None):
        """Generate additional search queries if research is incomplete.
        
        Args:
            goal (str): The research goal
            collected_data (list): Current collected research data
            previous_response_id (str): Previous response ID for context
            
        Returns:
            list: List of additional search queries
        """
        more_searches = self.client.responses.create(
            model=MODEL,
            input=[
                {"role": "assistant", "content": f"Current data: {json.dumps(collected_data)}"},
                {"role": "user", "content": f"This has not met the goal: {goal}. Write 5 other web searches to achieve the goal"}
            ],
            instructions=DEVELOPER_MESSAGE,
            previous_response_id=previous_response_id
        )
        
        return json.loads(more_searches.output[0].content[0].text)
    
    def conduct_research(self, goal, initial_queries, progress_callback=None):
        """Conduct comprehensive research until the goal is satisfied.
        
        Args:
            goal (str): The research goal
            initial_queries (list): Initial search queries
            progress_callback (callable): Optional callback for progress updates
            
        Returns:
            list: Complete collected research data
        """
        collected = []
        queries = initial_queries
        iteration = 0
        max_iterations = 3  # Prevent infinite loops
        
        while iteration < max_iterations:
            # Run searches for current queries
            for i, query in enumerate(queries):
                if progress_callback:
                    progress_callback(
                        len(collected) + i + 1,
                        len(queries) * (iteration + 1),
                        f"Searching: {query[:50]}..."
                    )
                
                search_result = self.run_search(query)
                collected.append(search_result)
            
            # Check if we have enough information
            if self.evaluate_research_completeness(goal, collected):
                break
            
            # Generate additional queries if needed
            try:
                queries = self.generate_additional_queries(goal, collected)
                iteration += 1
            except (json.JSONDecodeError, KeyError):
                # If we can't generate more queries, stop the loop
                break
        
        return collected
    
    def generate_final_report(self, goal, collected_data):
        """Generate the final comprehensive research report.
        
        Args:
            goal (str): The research goal
            collected_data (list): All collected research data
            
        Returns:
            str: The final research report in markdown format
        """
        report_response = self.client.responses.create(
            model=MODEL,
            input=[
                {
                    "role": "developer", 
                    "content": (
                        f"Write a complete and detailed report about research goal: {goal}. "
                        "Cite Sources inline using [n] and append a reference "
                        "list mapping [n] to url"
                    )
                },
                {"role": "assistant", "content": json.dumps(collected_data)}
            ],
            instructions=DEVELOPER_MESSAGE
        )
        
        return report_response.output[0].content[0].text
