import asyncio
from connection import config
from agents import Agent, RunContextWrapper, Runner, function_tool
from pydantic import BaseModel
import rich

# 1. BANK ACCOUNT CONTEXT
class BankAccount(BaseModel):
    account_number: str
    customer_name: str
    account_balance: float
    account_type: str

bank_account = BankAccount(
    account_number="ACC-789456",
    customer_name="Fatima Khan",
    account_balance=75500.50,
    account_type="savings"
)

# 2. STUDENT PROFILE CONTEXT
class StudentProfile(BaseModel):
    student_id: str
    student_name: str
    current_semester: int
    total_courses: int

student = StudentProfile(
    student_id="STU-456",
    student_name="Hassan Ahmed",
    current_semester=4,
    total_courses=5
)

# 3. LIBRARY BOOK CONTEXT
class LibraryBook(BaseModel):
    book_id: str
    book_title: str
    author_name: str
    is_available: bool

library_book = LibraryBook(
    book_id="BOOK-123",
    book_title="Python Programming",
    author_name="John Smith",
    is_available=True
)

# Bank Account Tools
@function_tool
def get_account_balance(wrapper: RunContextWrapper[BankAccount]):
    return f"Account balance for {wrapper.context.customer_name}: ${wrapper.context.account_balance}"

@function_tool
def get_account_details(wrapper: RunContextWrapper[BankAccount]):
    account = wrapper.context
    return f"Account Number: {account.account_number}, Type: {account.account_type}, Balance: ${account.account_balance}"

# Student Profile Tools
@function_tool
def get_student_info(wrapper: RunContextWrapper[StudentProfile]):
    student = wrapper.context
    return f"Student ID: {student.student_id}, Name: {student.student_name}, Semester: {student.current_semester}, Courses: {student.total_courses}"

@function_tool
def get_student_semester(wrapper: RunContextWrapper[StudentProfile]):
    return f"Student {wrapper.context.student_name} is in semester {wrapper.context.current_semester}"

# Library Book Tools
@function_tool
def get_book_info(wrapper: RunContextWrapper[LibraryBook]):
    book = wrapper.context
    availability = "available" if book.is_available else "not available"
    return f"Book: {book.book_title} by {book.author_name} (ID: {book.book_id}) is {availability}"

@function_tool
def check_book_availability(wrapper: RunContextWrapper[LibraryBook]):
    availability = "available" if wrapper.context.is_available else "not available"
    return f"The book '{wrapper.context.book_title}' is {availability} for borrowing."

# Create Agents
bank_agent = Agent(
    name="BankAgent",
    instructions="You are a banking assistant. Always use the provided tools to get account information.",
    tools=[get_account_balance, get_account_details]
)

student_agent = Agent(
    name="StudentAgent",
    instructions="You are a student information assistant. Always use the provided tools to get student details.",
    tools=[get_student_info, get_student_semester]
)

library_agent = Agent(
    name="LibraryAgent",
    instructions="You are a library assistant. Always use the provided tools to get book information.",
    tools=[get_book_info, check_book_availability]
)

async def main():
    # Run bank agent
    rich.print("[bold blue]Bank Agent:[/bold blue]")
    bank_result = await Runner.run(
        bank_agent, 
        "What is my account balance and account details?",
        run_config=config,
        context=bank_account
    )
    rich.print(bank_result.final_output)
    print()
    
    # Run student agent
    rich.print("[bold green]Student Agent:[/bold green]")
    student_result = await Runner.run(
        student_agent, 
        "What semester am I in and what is my student information?",
        run_config=config,
        context=student
    )
    rich.print(student_result.final_output)
    print()
    
    # Run library agent
    rich.print("[bold purple]Library Agent:[/bold purple]")
    library_result = await Runner.run(
        library_agent, 
        "Is the Python Programming book available? Tell me about this book.",
        run_config=config,
        context=library_book
    )
    rich.print(library_result.final_output)

if __name__ == "__main__":
    asyncio.run(main())