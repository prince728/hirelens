from pydantic import BaseModel, Field


class Contact(BaseModel):
    name:           str | None = None
    email:          str | None = None
    phone:          str | None = None
    location:       str | None = None
    links:          list[str] = Field(
                    default_factory=list,
                    description="GitHub, LinkedIn, LeetCode and portfolio URLs, exactly as written.",
                    )


class Skill(BaseModel):
    name:           str = Field(
                    description="The skill exactly as written in the resume, for example React.js or PostgreSQL."
                    )
    evidence:       str = Field(
                    default="",
                    description=(
                    "One short line copied word for word from the resume that shows this skill. "
                    "Never reword, shorten, or combine lines. "
                    "Prefer a project or job bullet over the skills section. "
                    "If no line mentions the skill, leave this empty."
                    ),
                    )


class Experience(BaseModel):
    company:        str | None = None
    title:          str | None = None
    start_date:     str | None = Field(None, description="YYYY-MM, or YYYY if the month is not given.")
    end_date:       str | None = Field(None, description="YYYY-MM, or 'Present' if ongoing.")
    bullet_points:  list[str] = Field(
                    default_factory=list,
                    description="The bullet points for this entry, one per item, copied as written.",
                    )
    evidence:       str = Field(
                    default="",
                    description=(
                    "The job title or company name for this entry, copied word for word from the resume. "
                    "Never reword. Leave empty if unsure."
                    ),
                    )


class Project(BaseModel):
    name:           str | None = None
    technologies:   list[str] = Field(
                    default_factory=list,
                    description="The tools listed for this project, usually in brackets after the project title.",
                    )
    start_date:     str | None = Field(None, description="YYYY-MM, or YYYY if the month is not given.")
    end_date:       str | None = Field(None, description="YYYY-MM, or 'Present' if ongoing.")
    bullet_points:  list[str] = Field(
                    default_factory=list,
                    description="The bullet points for this project, one per item, copied as written.",
                    )
    evidence:       str = Field(
                    default="",
                    description=(
                    "Only the project name as written, for example Job Tracker. "
                    "Not the whole header line. Leave empty if unsure."
                    ),
                    )


class Education(BaseModel):
    institution:    str | None = None
    degree:         str | None = None
    field_of_study: str | None = None
    start_date:     str | None = Field(None, description="YYYY-MM, or YYYY if the month is not given.")
    end_date:       str | None = Field(
                    None,
                    description="YYYY-MM, YYYY, or 'Present'. An expected graduation date goes here too.",
                    )


class Resume(BaseModel):
    contact:        Contact = Field(default_factory=Contact)
    skills:         list[Skill] = Field(
                    default_factory=list,
                    description="One entry per individual skill, taken from the skills section.",
                    )
    summary:        str | None = Field(
                    None,
                    description="The summary section copied as written, or null if there is none.",
                    )
    experience:     list[Experience] = Field(
                    default_factory=list,
                    description="Paid jobs and internships only.",
                    )
    projects:       list[Project] = Field(
                    default_factory=list,
                    description="Personal, academic and open-source projects.",
                    )   
    education:      list[Education] = Field(default_factory=list)

    def is_empty(self) -> bool:
        """True if nothing useful was extracted.

        A name alone does not count: the model can fill that in from the first line
        and still miss everything else. Used by the parser's retry loop and the evals.
        """
        return not (self.skills or self.projects or self.experience or self.education)