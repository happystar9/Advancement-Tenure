INSTRUCTOR = "Instructor"
ASSISTANT_PROFESSOR = "Assistant Professor"
ASSOCIATE_PROFESSOR = "Associate Professor"
PROFESSOR = "Professor"

# The ranks an admin can pick, lowest first.
RANKS = (INSTRUCTOR, ASSISTANT_PROFESSOR, ASSOCIATE_PROFESSOR, PROFESSOR)

NEXT_RANK = {
    INSTRUCTOR: ASSISTANT_PROFESSOR,
    ASSISTANT_PROFESSOR: ASSOCIATE_PROFESSOR,
    ASSOCIATE_PROFESSOR: PROFESSOR,
}


def clean_rank(value):
    return str(value or "").strip()
