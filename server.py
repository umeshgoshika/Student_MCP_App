
from mcp.server import MCPServer

# Create MCP Server
mcp = MCPServer("Student Management Server")

# Sample student data
students = [
    {"id": 1, "name": "Umesh", "marks": 85},
    {"id": 2, "name": "Rahul", "marks": 90},
    {"id": 3, "name": "Priya", "marks": 95}
]


# Tool 1: Get total student count
@mcp.tool()
def get_student_count() -> int:
    """Return the total number of students."""
    return len(students)


# Tool 2: Get student details
@mcp.tool()
def get_student_details(student_id: int) -> dict:
    """Get student details using student ID."""

    for student in students:
        if student["id"] == student_id:
            return student

    return {"error": "Student not found"}


# Tool 3: Calculate average marks
@mcp.tool()
def calculate_average() -> float:
    """Calculate the average marks of all students."""

    total = sum(student["marks"] for student in students)

    return total / len(students)


# Student details searches by name.
@mcp.tool()
def get_student_by_name(name: str) -> dict:
    """Find student details using their name."""

    for student in students:

        if student["name"].lower() == name.lower():
            return student

    return {"error": "Student not found"}


# Add a student
@mcp.tool()
def add_student(name: str, marks: int) -> dict:
    """Add a new student with name and marks."""

    new_id = max(
        (student["id"] for student in students),
        default=0
    ) + 1

    new_student = {
        "id": new_id,
        "name": name,
        "marks": marks
    }

    students.append(new_student)

    return {
        "message": "Student added successfully",
        "student": new_student
    }



# getting all the students
@mcp.tool()
def get_all_students() -> list:
    """Return details of all registered students."""

    if not students:
        return []

    return students



# updating the existing student
@mcp.tool()
def update_student_marks(student_id: int, new_marks: int) -> dict:
    """Update the marks of an existing student using student ID."""

    for student in students:

        if student["id"] == student_id:

            old_marks = student["marks"]

            student["marks"] = new_marks

            return {
                "message": "Student marks updated successfully",
                "student": student,
                "old_marks": old_marks,
                "new_marks": new_marks
            }

    return {
        "error": "Student not found"
    }


# deleting the student
@mcp.tool()
def delete_student(student_id: int) -> dict:
    """Delete a student using their unique student ID."""

    for student in students:

        if student["id"] == student_id:

            deleted_student = students.pop(students.index(student))

            return {
                "message": "Student deleted successfully",

            }

    return {
        "error": "Student not found"
    }



if __name__ == "__main__":
    mcp.run(transport="streamable-http")