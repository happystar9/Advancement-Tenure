def tenure_reduction_sql(faculty_alias="f"):
    """The tenure reduction (whole years, as text) saved on the faculty record sheet."""
    return f"""(
    SELECT rf.value
    FROM faculty_record_field rf
    WHERE rf.faculty_id = {faculty_alias}.id
      AND rf.field_key = 'tenureReduction'
  ) AS tenure_reduction"""
