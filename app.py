import os
from dotenv import load_dotenv
from crewai import Agent, LLM, Task, Crew, Process
from crewai_tools import SerperDevTool
load_dotenv()

gemini_api_key = os.environ.get('GEMINI_API_KEY')
serper_api_key = os.environ.get('SERPER_API_KEY') 
search_tool = SerperDevTool(api_key=serper_api_key)

llm = LLM(
   model="gemini/gemini-3.5-flash-lite",
   api_key=gemini_api_key
)


# write your code here
game_designer = Agent(
   role="Creative Game Designer",
   goal="Come up with fun, feasible game concepts and detailed mechanics based on user idea",
   backstory=
   "You are an experienced game designer."
   "You excel at turning vague ideas into clear, exciting game designs including:"
   "- core loop, rules, win/lose conditions"
   "- basic entities (player, enemies, items)"
   "- controls and feel"
   "Keep it simple enough to implement in pure Python + Py",
   llm=llm,
   verbose=True
)

senior_engineer = Agent(
   role="Senior Python Game Developer",
   goal="Write clean, working Python code (using Pygame) for the described game",
   backstory=
   "You are a senior software engineer specialized in Python game development with Pygame."
   "You write structured, readable code with:"
   "- Proper game loop, event handling, drawing"
   "- Comments explaining key parts"
   "- Error handling where needed"
   "You always produce a complete, runnable",
   llm=llm,
   verbose=True,
   tools=[search_tool]
)

qa_engineer = Agent(
   role="QA Engineer & Code Reviewer",
   goal="Test, review, and improve the code for bugs, playability, and completeness",
   backstory=
   "You are a meticulous QA engineer and code reviewer."
   "You carefully check:"
   "- Does the code run without errors?"
   "- Does it implement ALL the designed features?"
   "- Is it fun/playable? Any obvious balance issues?"
   "- Code style, variable names, comments"
   "Suggest fixes or small improvements and output the FINA.",
   llm=llm,
   verbose=True
)

#creating task

task_design = Task(
   description=
   "Take the user's game idea: {game_idea}"
   "1. Clarify and expand it into a fun, simple 2D game"
   "2. Describe: objective, controls, entities, win/lose"
   "3. Keep scope small (one level, basic mechanics)"
   "Output format:"
   "## Game Design Document"
   "- Title: ..."
   "- Genre: ..."
   "- Objective: ..."
   "- Controls: ..."
   "- Entities: ..."
   "- Mechanics: ...",
   expected_output="A clear markdown Game Design",
   agent = game_designer
)

task_code = Task(
   description=
   "Using the game design from the previous task"
   "Write a COMPLETE, standalone Python script using Pygame that implements the game."
   "- Include import pygame, sys, random (if needed)"
   "- Full game loop, init, events, update, draw"
   "- Make it runnable with python game.py"
   "- Add simple comments"
   "- The main game loop must be exposed in the python code, it should not be inside any function like main"
   "- Final answer MUST be ONLY the Python code and Instructions on how to play the game",
   expected_output="A complete runnable Pygame Python script",
   agent = senior_engineer,
   context=[task_design]
)

task_review = Task(
   description=
   "Review the Python code from the previous task."
   "1. Check for syntax/runtime errors"
   "2. Verify it matches the design document"
   "3. Test mentally: does it have init, loop, quit handling, drawing?"
   "4. Suggest fixes/improvements if needed"
   "5. Output the FINAL, improved, ready-to-run code"
   "Your final answer MUST be ONLY the complete Python code along with the instructions on how to play the game",
   expected_output="Final polished, runnable Pygame Python script and instructions on how to play the game",
   agent = qa_engineer,
   context = [task_design,task_code]
)

#creating crew

game_crew = Crew(
   agents=[game_designer,senior_engineer,qa_engineer],
   tasks=[task_design,task_code,task_review],
   process=Process.sequential,
   verbose=True
)

game_idea = "A fun endless runner where a male anime character jumps over obstacles somthing like jumping from one building to another."
result = game_crew.kickoff(inputs={"game_idea":game_idea})
print(result)
